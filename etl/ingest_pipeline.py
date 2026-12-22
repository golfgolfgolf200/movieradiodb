import unicodedata
import os
import time
import logging
import re
from urllib.parse import urlparse
from typing import Optional, Dict, Any
import requests
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger("GameRadioDB-Ingest")

DATABASE_URL = os.environ["DATABASE_URL"]
SPOTIFY_CLIENT_ID = os.environ["SPOTIFY_CLIENT_ID"]
SPOTIFY_CLIENT_SECRET = os.environ["SPOTIFY_CLIENT_SECRET"]
DISCOGS_TOKEN = os.environ.get("DISCOGS_TOKEN", "")
CONTACT_EMAIL = os.environ["CONTACT_EMAIL"]

ALLOWED_UPSTREAM_HOSTS = frozenset({
    "accounts.spotify.com",
    "api.spotify.com",
    "musicbrainz.org",
    "api.discogs.com",
})

MB_HEADERS = {
    "User-Agent": f"GameRadioDB/1.0.0 ( {CONTACT_EMAIL} )",
    "Accept": "application/json"
}


def verified_get(url: str, **kwargs) -> requests.Response:
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in ALLOWED_UPSTREAM_HOSTS:
        raise ValueError(f"Blocked unapproved outbound host: {parsed.hostname}")
    kwargs.setdefault("timeout", 15)
    kwargs["allow_redirects"] = False
    return requests.get(url, **kwargs)


def sanitize_text(value: str, max_len: int = 250) -> str:
    cleaned = re.sub(r"[\x00-\x1f\x7f]", "", value).strip()
    return cleaned[:max_len]


def slugify(text: str) -> str:
    text = unicodedata.normalize("NFKD", sanitize_text(text, 200)).encode("ascii", "ignore").decode("ascii").lower()
    text = re.sub(r"[^a-z0-9\s-]", "", text)
    slug = re.sub(r"[\s_-]+", "-", text).strip("-")
    return slug or "untitled"


class SpotifyClient:
    def __init__(self, client_id: str, client_secret: str):
        self.client_id = client_id
        self.client_secret = client_secret
        self.token: Optional[str] = None
        self.expires_at: float = 0.0

    def _authenticate(self) -> None:
        if self.token and time.monotonic() < self.expires_at - 60:
            return
        resp = requests.post(
            "https://accounts.spotify.com/api/token",
            data={"grant_type": "client_credentials"},
            auth=(self.client_id, self.client_secret),
            timeout=15,
            allow_redirects=False
        )
        resp.raise_for_status()
        payload = resp.json()
        self.token = payload["access_token"]
        self.expires_at = time.monotonic() + float(payload["expires_in"])

    def resolve_track(self, title: str, artist: str, isrc: Optional[str] = None) -> Dict[str, Any]:
        self._authenticate()
        headers = {"Authorization": f"Bearer {self.token}"}

        if isrc and re.fullmatch(r"[A-Z0-9]{12}", isrc.upper()):
            r = verified_get(
                "https://api.spotify.com/v1/search",
                params={"q": f"isrc:{isrc.upper()}", "type": "track", "limit": 1},
                headers=headers
            )
            if r.status_code == 200:
                items = r.json().get("tracks", {}).get("items", [])
                if items:
                    return self._parse_spotify_item(items[0])

        safe_title = sanitize_text(title, 150).replace('"', "")
        safe_artist = sanitize_text(artist, 150).replace('"', "")
        query = f'track:"{safe_title}" artist:"{safe_artist}"'
        r = verified_get(
            "https://api.spotify.com/v1/search",
            params={"q": query, "type": "track", "limit": 1},
            headers=headers
        )
        if r.status_code != 200:
            return {}
        items = r.json().get("tracks", {}).get("items", [])
        if not items:
            return {}
        return self._parse_spotify_item(items[0])

    @staticmethod
    def _parse_spotify_item(item: Dict[str, Any]) -> Dict[str, Any]:
        release_date = item.get("album", {}).get("release_date", "")
        year = int(release_date[:4]) if len(release_date) >= 4 and release_date[:4].isdigit() else None
        return {
            "spotify_track_id": item["id"],
            "spotify_artist_id": item["artists"][0]["id"] if item.get("artists") else None,
            "isrc": item.get("external_ids", {}).get("isrc"),
            "duration_ms": item.get("duration_ms"),
            "release_year": year
        }


def lookup_musicbrainz(title: str, artist: str) -> Dict[str, Optional[str]]:
    """Enforces MusicBrainz 1 req/sec rate limit strictly."""
    time.sleep(1.1)
    safe_title = sanitize_text(title, 150).replace('"', "")
    safe_artist = sanitize_text(artist, 150).replace('"', "")
    query = f'recording:"{safe_title}" AND artist:"{safe_artist}"'
    resp = verified_get(
        "https://musicbrainz.org/ws/2/recording/",
        params={"query": query, "fmt": "json", "limit": 1},
        headers=MB_HEADERS
    )
    if resp.status_code != 200:
        logger.warning("MusicBrainz returned %s for %s - %s", resp.status_code, safe_artist, safe_title)
        return {}
    recordings = resp.json().get("recordings", [])
    if not recordings:
        return {}
    rec = recordings[0]
    isrcs = rec.get("isrcs", [])
    artist_credit = rec.get("artist-credit", [])
    mb_artist_id = artist_credit[0]["artist"]["id"] if artist_credit else None
    return {
        "musicbrainz_recording_id": rec.get("id"),
        "musicbrainz_artist_id": mb_artist_id,
        "isrc": isrcs[0] if isrcs else None
    }


def lookup_discogs_master(title: str, artist: str) -> Optional[int]:
    if not DISCOGS_TOKEN:
        return None
    time.sleep(1.05)
    resp = verified_get(
        "https://api.discogs.com/database/search",
        params={
            "track": sanitize_text(title, 150),
            "artist": sanitize_text(artist, 150),
            "type": "master",
            "per_page": 1
        },
        headers={
            "Authorization": f"Discogs token={DISCOGS_TOKEN}",
            "User-Agent": f"GameRadioDB/1.0.0 +{CONTACT_EMAIL}"
        }
    )
    if resp.status_code == 200:
        results = resp.json().get("results", [])
        if results:
            return results[0].get("master_id")
    return None


def upsert_track_to_collection(
    conn,
    spotify: SpotifyClient,
    collection_id: int,
    track_order: int,
    title: str,
    artist_name: str,
    in_game_context: Optional[str] = None,
    sound_chip: Optional[str] = None
) -> None:
    clean_title = sanitize_text(title, 280)
    clean_artist = sanitize_text(artist_name, 220)
    mb_data = lookup_musicbrainz(clean_title, clean_artist)
    sp_data = spotify.resolve_track(clean_title, clean_artist, isrc=mb_data.get("isrc"))
    discogs_id = lookup_discogs_master(clean_title, clean_artist)

    final_isrc = sp_data.get("isrc") or mb_data.get("isrc")
    artist_slug = slugify(clean_artist)
    track_slug = slugify(f"{clean_artist}-{clean_title}")

    with conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute(
            """
            INSERT INTO entities (slug, name, entity_type, musicbrainz_artist_id, spotify_artist_id)
            VALUES (%s, %s, 'artist', %s, %s)
            ON CONFLICT (slug) DO UPDATE SET
                musicbrainz_artist_id = COALESCE(EXCLUDED.musicbrainz_artist_id, entities.musicbrainz_artist_id),
                spotify_artist_id = COALESCE(EXCLUDED.spotify_artist_id, entities.spotify_artist_id),
                updated_at = CURRENT_TIMESTAMP
            RETURNING id;
            """,
            (artist_slug, clean_artist, mb_data.get("musicbrainz_artist_id"), sp_data.get("spotify_artist_id"))
        )
        artist_id = cur.fetchone()["id"]

        cur.execute(
            """
            INSERT INTO tracks (
                slug, title, primary_artist_id, release_year, duration_ms,
                isrc, musicbrainz_recording_id, spotify_track_id, discogs_master_id, sound_chip
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (slug) DO UPDATE SET
                isrc = COALESCE(EXCLUDED.isrc, tracks.isrc),
                spotify_track_id = COALESCE(EXCLUDED.spotify_track_id, tracks.spotify_track_id),
                musicbrainz_recording_id = COALESCE(EXCLUDED.musicbrainz_recording_id, tracks.musicbrainz_recording_id),
                discogs_master_id = COALESCE(EXCLUDED.discogs_master_id, tracks.discogs_master_id),
                updated_at = CURRENT_TIMESTAMP
            RETURNING id;
            """,
            (
                track_slug, clean_title, artist_id, sp_data.get("release_year"), sp_data.get("duration_ms"),
                final_isrc, mb_data.get("musicbrainz_recording_id"), sp_data.get("spotify_track_id"),
                discogs_id, sanitize_text(sound_chip, 80) if sound_chip else None
            )
        )
        track_id = cur.fetchone()["id"]

        cur.execute(
            """
            INSERT INTO collection_tracks (collection_id, track_id, track_order, in_game_context)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (collection_id, track_id, track_order) DO UPDATE SET
                in_game_context = COALESCE(EXCLUDED.in_game_context, collection_tracks.in_game_context);
            """,
            (
                collection_id,
                track_id,
                int(track_order),
                sanitize_text(in_game_context, 500) if in_game_context else None
            )
        )
    conn.commit()
    logger.info("Indexed [%s] %s - %s (Spotify: %s)", track_order, clean_artist, clean_title, sp_data.get("spotify_track_id"))
