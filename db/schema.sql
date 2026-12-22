-- ============================================================================
-- GameRadioDB Universal Schema (Metadata-Only Architecture)
-- Supports: In-Game Radio Stations, Original Soundtracks (OST), Chiptunes, SFX
-- ============================================================================

CREATE TABLE franchises (
    id SERIAL PRIMARY KEY,
    slug VARCHAR(120) UNIQUE NOT NULL CHECK (slug ~ '^[a-z0-9-]+$'),
    name VARCHAR(200) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE games (
    id SERIAL PRIMARY KEY,
    franchise_id INTEGER REFERENCES franchises(id) ON DELETE SET NULL,
    slug VARCHAR(150) UNIQUE NOT NULL CHECK (slug ~ '^[a-z0-9-]+$'),
    title VARCHAR(250) NOT NULL,
    release_year INTEGER NOT NULL CHECK (release_year BETWEEN 1950 AND 2100),
    developer VARCHAR(200),
    publisher VARCHAR(200),
    platforms TEXT[],
    era VARCHAR(50),
    musicbrainz_release_group_id UUID,
    igdb_id INTEGER,
    summary TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Represents an In-Game Radio Station, an Official Soundtrack Disc, or SFX Archive
CREATE TABLE audio_collections (
    id SERIAL PRIMARY KEY,
    game_id INTEGER NOT NULL REFERENCES games(id) ON DELETE CASCADE,
    slug VARCHAR(180) NOT NULL CHECK (slug ~ '^[a-z0-9-]+$'),
    title VARCHAR(250) NOT NULL,
    collection_type VARCHAR(30) NOT NULL CHECK (
        collection_type IN ('radio_station', 'ost', 'chiptune', 'sfx_archive', 'score')
    ),
    frequency_mhz VARCHAR(30),
    genre_tags TEXT[],
    in_universe_location VARCHAR(200),
    lore_description TEXT,
    spotify_playlist_id VARCHAR(100),
    apple_music_playlist_id VARCHAR(100),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (game_id, slug)
);

-- Real-world composers, licensed artists, voice actors, and fictional DJs
CREATE TABLE entities (
    id SERIAL PRIMARY KEY,
    slug VARCHAR(180) UNIQUE NOT NULL CHECK (slug ~ '^[a-z0-9-]+$'),
    name VARCHAR(250) NOT NULL,
    entity_type VARCHAR(30) NOT NULL CHECK (
        entity_type IN ('artist', 'composer', 'fictional_dj', 'voice_actor', 'sound_designer')
    ),
    musicbrainz_artist_id UUID,
    spotify_artist_id VARCHAR(100),
    apple_music_artist_id VARCHAR(100),
    bio TEXT,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Links fictional DJs and real voice actors to specific radio stations
CREATE TABLE collection_hosts (
    collection_id INTEGER NOT NULL REFERENCES audio_collections(id) ON DELETE CASCADE,
    dj_entity_id INTEGER NOT NULL REFERENCES entities(id) ON DELETE CASCADE,
    voiced_by_entity_id INTEGER REFERENCES entities(id) ON DELETE SET NULL,
    role_notes VARCHAR(250),
    PRIMARY KEY (collection_id, dj_entity_id)
);

-- Master Track & Sound Metadata Table (Zero Audio Files Hosted)
CREATE TABLE tracks (
    id SERIAL PRIMARY KEY,
    slug VARCHAR(220) UNIQUE NOT NULL CHECK (slug ~ '^[a-z0-9-]+$'),
    title VARCHAR(300) NOT NULL,
    primary_artist_id INTEGER REFERENCES entities(id) ON DELETE SET NULL,
    release_year INTEGER CHECK (release_year IS NULL OR release_year BETWEEN 1900 AND 2100),
    duration_ms INTEGER CHECK (duration_ms IS NULL OR duration_ms >= 0),
    isrc VARCHAR(15),
    musicbrainz_recording_id UUID,
    spotify_track_id VARCHAR(100),
    apple_music_track_id VARCHAR(100),
    discogs_master_id INTEGER,
    sound_chip VARCHAR(80),
    bpm NUMERIC(5,2),
    musical_key VARCHAR(15),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Junction table placing tracks into Radio Stations or OSTs
CREATE TABLE collection_tracks (
    id SERIAL PRIMARY KEY,
    collection_id INTEGER NOT NULL REFERENCES audio_collections(id) ON DELETE CASCADE,
    track_id INTEGER NOT NULL REFERENCES tracks(id) ON DELETE CASCADE,
    track_order INTEGER NOT NULL DEFAULT 0,
    in_game_context TEXT,
    is_exclusive_to_version VARCHAR(100),
    UNIQUE (collection_id, track_id, track_order)
);

-- Monetization: Vinyl, CD, Sheet Music, and Merch Affiliate Links
CREATE TABLE physical_releases (
    id SERIAL PRIMARY KEY,
    game_id INTEGER REFERENCES games(id) ON DELETE CASCADE,
    collection_id INTEGER REFERENCES audio_collections(id) ON DELETE SET NULL,
    format VARCHAR(40) NOT NULL CHECK (format IN ('Vinyl LP', 'CD Box Set', 'Cassette', 'Sheet Music')),
    label VARCHAR(150),
    catalog_number VARCHAR(80),
    release_year INTEGER,
    amazon_asin VARCHAR(20),
    discogs_release_id INTEGER,
    affiliate_url TEXT NOT NULL CHECK (affiliate_url ~ '^https://')
);

CREATE INDEX idx_tracks_isrc ON tracks(isrc);
CREATE INDEX idx_tracks_spotify ON tracks(spotify_track_id);
CREATE INDEX idx_collection_tracks_col ON collection_tracks(collection_id);
CREATE INDEX idx_games_slug ON games(slug);
CREATE INDEX idx_collections_slug ON audio_collections(slug);

CREATE TABLE IF NOT EXISTS affiliate_clicks (
    id SERIAL PRIMARY KEY,
    partner VARCHAR(30) NOT NULL CHECK (partner IN ('amazon', 'ebay', 'apple_music')),
    source_path VARCHAR(255) NOT NULL,
    link_label VARCHAR(120),
    destination_url TEXT,
    clicked_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_affiliate_clicks_partner_date ON affiliate_clicks(partner, clicked_at DESC);
