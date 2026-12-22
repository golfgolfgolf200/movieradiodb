import os
import re
import time
import unicodedata
import requests
import psycopg2
from dotenv import load_dotenv

load_dotenv("/opt/movieradiodb/.env")
load_dotenv()

DATABASE_URL = os.environ["DATABASE_URL"]
CONTACT_EMAIL = os.environ.get("CONTACT_EMAIL", "admin@movieradiodb.com")
MB_HEADERS = {
    "User-Agent": f"MovieRadioDB/1.0.0 ( {CONTACT_EMAIL} )",
    "Accept": "application/json",
}


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode("ascii").lower()
    s = re.sub(r"\([^)]*\)|\[[^\]]*\]", " ", s)
    s = re.sub(r"[^a-z0-9\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def tokens_overlap(a: str, b: str) -> bool:
    ta, tb = set(norm(a).split()), set(norm(b).split())
    if not ta or not tb:
        return False
    return len(ta & tb) >= max(1, min(len(ta), len(tb)) // 2)


def lookup_deezer(title: str, artist: str):
    try:
        q = f'artist:"{artist}" track:"{title}"'
        r = requests.get("https://api.deezer.com/search", params={"q": q, "limit": 3}, timeout=8)
        items = r.json().get("data", []) if r.ok else []
        if not items:
            r2 = requests.get("https://api.deezer.com/search", params={"q": f"{artist} {title}", "limit": 3}, timeout=8)
            items = r2.json().get("data", []) if r2.ok else []
        for it in items:
            if tokens_overlap(title, it.get("title", "")) and tokens_overlap(artist, it.get("artist", {}).get("name", "")):
                track_id = it.get("id")
                isrc = it.get("isrc")
                dur_ms = int(it["duration"]) * 1000 if it.get("duration") else None
                rel_year = None
                if not isrc and track_id:
                    td = requests.get(f"https://api.deezer.com/track/{track_id}", timeout=8)
                    if td.ok:
                        tjson = td.json()
                        isrc = tjson.get("isrc") or isrc
                        if tjson.get("release_date"):
                            rel_year = int(tjson["release_date"][:4])
                return {"isrc": isrc, "duration_ms": dur_ms, "release_year": rel_year}
    except Exception:
        pass
    return {}


def lookup_itunes(title: str, artist: str):
    try:
        r = requests.get(
            "https://itunes.apple.com/search",
            params={"term": f"{artist} {title}", "media": "music", "entity": "song", "limit": 3},
            timeout=8,
        )
        if not r.ok:
            return {}
        for it in r.json().get("results", []):
            if tokens_overlap(title, it.get("trackName", "")) and tokens_overlap(artist, it.get("artistName", "")):
                return {
                    "apple_music_track_id": str(it["trackId"]) if it.get("trackId") else None,
                    "duration_ms": int(it["trackTimeMillis"]) if it.get("trackTimeMillis") else None,
                    "release_year": int(it["releaseDate"][:4]) if it.get("releaseDate") else None,
                }
    except Exception:
        pass
    return {}


def lookup_musicbrainz(title: str, artist: str):
    try:
        q = f'recording:"{title}" AND artist:"{artist}"'
        r = requests.get(
            "https://musicbrainz.org/ws/2/recording",
            params={"query": q, "fmt": "json", "limit": 3},
            headers=MB_HEADERS,
            timeout=10,
        )
        time.sleep(1.1)
        if not r.ok:
            return {}
        for rec in r.json().get("recordings", []):
            if rec.get("score", 0) >= 80 and tokens_overlap(title, rec.get("title", "")):
                isrcs = rec.get("isrcs") or []
                rel_date = rec.get("first-release-date") or ""
                return {
                    "musicbrainz_recording_id": rec.get("id"),
                    "isrc": isrcs[0] if isrcs else None,
                    "duration_ms": int(rec["length"]) if rec.get("length") else None,
                    "release_year": int(rel_date[:4]) if len(rel_date) >= 4 and rel_date[:4].isdigit() else None,
                }
    except Exception:
        pass
    return {}


def run():
    conn = psycopg2.connect(DATABASE_URL)
    with conn.cursor() as cur:
        cur.execute("""
            SELECT t.id, t.title, COALESCE(e.name, ''), t.isrc, t.apple_music_track_id, t.duration_ms, t.release_year, t.musicbrainz_recording_id
            FROM tracks t
            LEFT JOIN entities e ON e.id = t.primary_artist_id
            WHERE t.isrc IS NULL
               OR t.apple_music_track_id IS NULL
               OR t.duration_ms IS NULL
               OR t.release_year IS NULL
            ORDER BY t.id;
        """)
        rows = cur.fetchall()

    total = len(rows)
    print(f"Starting ISRC & metadata enrichment for {total} tracks...", flush=True)
    updated_count = 0
    new_isrcs = 0

    for idx, (tid, title, artist, isrc, apple_id, dur_ms, rel_year, mb_id) in enumerate(rows, 1):
        # Clean primary artist name if comma-separated features exist
        clean_artist = artist.split(",")[0].split("&")[0].strip() or artist

        if not isrc or not dur_ms or not rel_year:
            dz = lookup_deezer(title, clean_artist)
            if dz.get("isrc") and not isrc:
                isrc = dz["isrc"]
                new_isrcs += 1
            if dz.get("duration_ms") and not dur_ms:
                dur_ms = dz["duration_ms"]
            if dz.get("release_year") and not rel_year:
                rel_year = dz["release_year"]
            time.sleep(0.12)

        if not apple_id or not dur_ms or not rel_year:
            it = lookup_itunes(title, clean_artist)
            if it.get("apple_music_track_id") and not apple_id:
                apple_id = it["apple_music_track_id"]
            if it.get("duration_ms") and not dur_ms:
                dur_ms = it["duration_ms"]
            if it.get("release_year") and not rel_year:
                rel_year = it["release_year"]
            time.sleep(0.15)

        if not isrc:
            mb = lookup_musicbrainz(title, clean_artist)
            if mb.get("isrc") and not isrc:
                isrc = mb["isrc"]
                new_isrcs += 1
            if mb.get("musicbrainz_recording_id") and not mb_id:
                mb_id = mb["musicbrainz_recording_id"]
            if mb.get("duration_ms") and not dur_ms:
                dur_ms = mb["duration_ms"]
            if mb.get("release_year") and not rel_year:
                rel_year = mb["release_year"]

        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE tracks
                SET isrc = COALESCE(%s, isrc),
                    apple_music_track_id = COALESCE(%s, apple_music_track_id),
                    duration_ms = COALESCE(%s, duration_ms),
                    release_year = COALESCE(%s, release_year),
                    musicbrainz_recording_id = COALESCE(%s, musicbrainz_recording_id),
                    updated_at = NOW()
                WHERE id = %s;
                """,
                (isrc, apple_id, dur_ms, rel_year, mb_id, tid),
            )
            if cur.rowcount:
                updated_count += 1

        if idx % 50 == 0 or idx == total:
            conn.commit()
            print(f"[{idx}/{total}] updated={updated_count} new_isrcs={new_isrcs}", flush=True)

    with conn.cursor() as cur:
        cur.execute("""
            SELECT
              COUNT(*) AS total_tracks,
              COUNT(isrc) AS has_isrc,
              COUNT(apple_music_track_id) AS has_apple_id,
              COUNT(duration_ms) AS has_duration,
              COUNT(release_year) AS has_year,
              COUNT(musicbrainz_recording_id) AS has_mb_id
            FROM tracks;
        """)
        print("FINAL ENRICHMENT COVERAGE:", cur.fetchone(), flush=True)
    conn.close()


if __name__ == "__main__":
    run()
