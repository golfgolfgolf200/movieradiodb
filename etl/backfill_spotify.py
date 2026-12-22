import os
import sys
import time
import requests
import psycopg2
from dotenv import load_dotenv

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
load_dotenv("/opt/gameradiodb/.env")
load_dotenv()

from ingest_pipeline import (
    DATABASE_URL,
    SPOTIFY_CLIENT_ID,
    SPOTIFY_CLIENT_SECRET,
    SpotifyClient,
    logger,
)


def check_spotify_ready(spotify: SpotifyClient) -> bool:
    spotify._authenticate()
    r = requests.get(
        "https://api.spotify.com/v1/search",
        params={"q": "Free Bird Lynyrd Skynyrd", "type": "track", "limit": 1},
        headers={"Authorization": f"Bearer {spotify.token}"},
        timeout=15,
    )
    if r.status_code != 200:
        logger.error("Spotify API not ready yet (HTTP %s): %s", r.status_code, r.text[:160])
        return False
    return True


def run_spotify_backfill(batch_size: int = 300):
    spotify = SpotifyClient(SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET)
    if not check_spotify_ready(spotify):
        sys.exit(1)

    conn = psycopg2.connect(DATABASE_URL)
    total_matched = 0
    total_missed = 0

    while True:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT t.id, t.title, COALESCE(e.name, '') AS artist_name, t.duration_ms, t.isrc
                FROM tracks t
                LEFT JOIN entities e ON e.id = t.primary_artist_id
                WHERE t.spotify_track_id IS NULL
                ORDER BY t.id DESC
                LIMIT %s;
                """,
                (batch_size,),
            )
            pending = cur.fetchall()

        if not pending:
            break

        logger.info("Processing batch of %d tracks missing spotify_track_id...", len(pending))
        batch_matched = 0

        for track_id, title, artist_name, existing_dur, existing_isrc in pending:
            try:
                meta = spotify.resolve_track(title, artist_name, isrc=existing_isrc)
                sp_id = meta.get("spotify_track_id")
                if sp_id:
                    new_dur = existing_dur or meta.get("duration_ms")
                    new_isrc = existing_isrc or meta.get("isrc")
                    with conn.cursor() as cur:
                        cur.execute(
                            """
                            UPDATE tracks
                            SET spotify_track_id = %s,
                                duration_ms = COALESCE(duration_ms, %s),
                                isrc = COALESCE(isrc, %s),
                                updated_at = CURRENT_TIMESTAMP
                            WHERE id = %s;
                            """,
                            (sp_id, new_dur, new_isrc, track_id),
                        )
                    conn.commit()
                    total_matched += 1
                    batch_matched += 1
                    logger.info("[MATCH] %s - %s -> %s", artist_name or "OST", title, sp_id)
                else:
                    total_missed += 1
            except Exception as exc:
                conn.rollback()
                total_missed += 1
                logger.warning("[SKIP] %s - %s: %s", artist_name, title, exc)

            time.sleep(0.12)

        if batch_matched == 0:
            break

    conn.close()
    logger.info("Spotify backfill complete: %d matched, %d unmatched.", total_matched, total_missed)


if __name__ == "__main__":
    run_spotify_backfill()
