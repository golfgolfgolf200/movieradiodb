import os
import psycopg2
from dotenv import load_dotenv
from ingest_pipeline import SpotifyClient, upsert_track_to_collection

load_dotenv()

DATABASE_URL = os.environ["DATABASE_URL"]
SPOTIFY_CLIENT_ID = os.environ["SPOTIFY_CLIENT_ID"]
SPOTIFY_CLIENT_SECRET = os.environ["SPOTIFY_CLIENT_SECRET"]

SAMPLE_SEED = {
    "franchise": ("grand-theft-auto", "Grand Theft Auto"),
    "game": {
        "slug": "grand-theft-auto-vice-city",
        "title": "Grand Theft Auto: Vice City",
        "release_year": 2002,
        "developer": "Rockstar North",
        "publisher": "Rockstar Games",
        "platforms": ["PS2", "PC", "Xbox", "iOS", "Android"],
        "era": "3D Era",
        "summary": "Set in 1986 Vice City, featuring nine iconic licensed and talk radio stations."
    },
    "station": {
        "slug": "flash-fm-vice-city",
        "title": "Flash FM",
        "collection_type": "radio_station",
        "frequency_mhz": "98.3 FM",
        "genre_tags": ["80s Pop", "New Wave", "Synth-pop"],
        "in_universe_location": "Vice City",
        "lore_description": "Vice City's premier 1980s pop and new wave station, hosted by DJ Toni."
    },
    "dj": ("toni-vice-city", "Toni", "maria-chambers", "Maria Chambers"),
    "tracks": [
        (1, "Out of Touch", "Daryl Hall & John Oates", "Iconic Flash FM rotation staple"),
        (2, "Dance Hall Days", "Wang Chung", None),
        (3, "Billie Jean", "Michael Jackson", "First song heard when entering a vehicle in the opening mission"),
        (4, "Self Control", "Laura Branigan", None),
        (5, "Call Me", "Go West", None),
        (6, "Owner of a Lonely Heart", "Yes", None),
        (7, "Video Killed the Radio Star", "The Buggles", None),
    ]
}


def run_seed() -> None:
    conn = psycopg2.connect(DATABASE_URL)
    spotify = SpotifyClient(SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET)

    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO franchises (slug, name)
            VALUES (%s, %s)
            ON CONFLICT (slug) DO UPDATE SET name = EXCLUDED.name
            RETURNING id;
            """,
            SAMPLE_SEED["franchise"]
        )
        franchise_id = cur.fetchone()[0]

        g = SAMPLE_SEED["game"]
        cur.execute(
            """
            INSERT INTO games (franchise_id, slug, title, release_year, developer, publisher, platforms, era, summary)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (slug) DO UPDATE SET title = EXCLUDED.title, updated_at = CURRENT_TIMESTAMP
            RETURNING id;
            """,
            (
                franchise_id, g["slug"], g["title"], g["release_year"], g["developer"],
                g["publisher"], g["platforms"], g["era"], g["summary"]
            )
        )
        game_id = cur.fetchone()[0]

        s = SAMPLE_SEED["station"]
        cur.execute(
            """
            INSERT INTO audio_collections (
                game_id, slug, title, collection_type, frequency_mhz,
                genre_tags, in_universe_location, lore_description
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (game_id, slug) DO UPDATE SET title = EXCLUDED.title, updated_at = CURRENT_TIMESTAMP
            RETURNING id;
            """,
            (
                game_id, s["slug"], s["title"], s["collection_type"], s["frequency_mhz"],
                s["genre_tags"], s["in_universe_location"], s["lore_description"]
            )
        )
        collection_id = cur.fetchone()[0]

        dj_slug, dj_name, va_slug, va_name = SAMPLE_SEED["dj"]
        cur.execute(
            """
            INSERT INTO entities (slug, name, entity_type)
            VALUES (%s, %s, 'fictional_dj')
            ON CONFLICT (slug) DO UPDATE SET name = EXCLUDED.name
            RETURNING id;
            """,
            (dj_slug, dj_name)
        )
        dj_id = cur.fetchone()[0]

        cur.execute(
            """
            INSERT INTO entities (slug, name, entity_type)
            VALUES (%s, %s, 'voice_actor')
            ON CONFLICT (slug) DO UPDATE SET name = EXCLUDED.name
            RETURNING id;
            """,
            (va_slug, va_name)
        )
        va_id = cur.fetchone()[0]

        cur.execute(
            """
            INSERT INTO collection_hosts (collection_id, dj_entity_id, voiced_by_entity_id, role_notes)
            VALUES (%s, %s, %s, 'Host')
            ON CONFLICT (collection_id, dj_entity_id) DO NOTHING;
            """,
            (collection_id, dj_id, va_id)
        )
    conn.commit()

    for order, title, artist, context in SAMPLE_SEED["tracks"]:
        upsert_track_to_collection(conn, spotify, collection_id, order, title, artist, in_game_context=context)

    conn.close()
    print("Seed completed successfully.")


if __name__ == "__main__":
    run_seed()
