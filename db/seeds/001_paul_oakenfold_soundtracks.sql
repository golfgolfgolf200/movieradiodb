BEGIN;

-- 1. Films (only insert if title not already present)
INSERT INTO games (slug, title, release_year, developer, publisher, platforms, era, summary)
SELECT
  'the-bourne-identity-2002',
  'The Bourne Identity',
  2002,
  'Doug Liman',
  'Universal Pictures',
  ARRAY['Theatrical', 'Blu-ray', '4K UHD', 'Digital'],
  '2000s',
  'Espionage action thriller directed by Doug Liman featuring John Powell''s score alongside Paul Oakenfold''s Ready Steady Go during the iconic Mini Cooper chase through Paris.'
WHERE NOT EXISTS (
  SELECT 1 FROM games WHERE LOWER(title) = 'the bourne identity' OR slug = 'the-bourne-identity-2002'
);

INSERT INTO games (slug, title, release_year, developer, publisher, platforms, era, summary)
SELECT
  'collateral-2004',
  'Collateral',
  2004,
  'Michael Mann',
  'DreamWorks Pictures',
  ARRAY['Theatrical', 'Blu-ray', '4K UHD', 'Digital'],
  '2000s',
  'Neo-noir thriller directed by Michael Mann featuring Paul Oakenfold''s Ready Steady Go (Korean Style) during Vincent''s Los Angeles nightclub shootout.'
WHERE NOT EXISTS (
  SELECT 1 FROM games WHERE LOWER(title) = 'collateral' OR slug = 'collateral-2004'
);

-- 2. Soundtrack Collections
INSERT INTO audio_collections (game_id, slug, title, collection_type, genre_tags, lore_description)
SELECT g.id, 'the-bourne-identity-original-soundtrack', 'The Bourne Identity — Original Motion Picture Soundtrack', 'ost',
       ARRAY['electronic', 'breakbeat', 'action-thriller', 'score'],
       'Official motion picture soundtrack and licensed chase music from Doug Liman''s The Bourne Identity (2002).'
FROM games g
WHERE (LOWER(g.title) = 'the bourne identity' OR g.slug = 'the-bourne-identity-2002')
  AND NOT EXISTS (
    SELECT 1 FROM audio_collections ac WHERE ac.game_id = g.id AND ac.slug = 'the-bourne-identity-original-soundtrack'
  );

INSERT INTO audio_collections (game_id, slug, title, collection_type, genre_tags, lore_description)
SELECT g.id, 'collateral-original-soundtrack', 'Collateral — Original Motion Picture Soundtrack', 'ost',
       ARRAY['electronic', 'big-beat', 'neo-noir', 'club'],
       'Official motion picture soundtrack from Michael Mann''s Collateral (2004), highlighted by Paul Oakenfold''s Fever nightclub cue.'
FROM games g
WHERE (LOWER(g.title) = 'collateral' OR g.slug = 'collateral-2004')
  AND NOT EXISTS (
    SELECT 1 FROM audio_collections ac WHERE ac.game_id = g.id AND ac.slug = 'collateral-original-soundtrack'
  );

-- 3. Artist & Track
INSERT INTO entities (slug, name, entity_type, bio)
SELECT 'paul-oakenfold', 'Paul Oakenfold', 'artist',
       'Grammy-nominated British electronic DJ and producer whose Bunkka track Ready Steady Go anchors iconic 2000s action cinema scenes.'
WHERE NOT EXISTS (
  SELECT 1 FROM entities WHERE LOWER(name) = 'paul oakenfold' OR slug = 'paul-oakenfold'
);

INSERT INTO tracks (slug, title, primary_artist_id, release_year, duration_ms)
SELECT 'ready-steady-go-paul-oakenfold', 'Ready Steady Go', e.id, 2002, 253000
FROM entities e
WHERE (LOWER(e.name) = 'paul oakenfold' OR e.slug = 'paul-oakenfold')
  AND NOT EXISTS (
    SELECT 1 FROM tracks WHERE slug = 'ready-steady-go-paul-oakenfold'
  )
LIMIT 1;

-- 4. Link Track to Both Film Soundtracks with Scene Cues
INSERT INTO collection_tracks (collection_id, track_id, track_order, in_game_context)
SELECT ac.id, t.id, 1, 'Plays during Jason Bourne and Marie''s red Mini Cooper chase through Paris.'
FROM audio_collections ac
JOIN games g ON g.id = ac.game_id
CROSS JOIN tracks t
WHERE (LOWER(g.title) = 'the bourne identity' OR g.slug = 'the-bourne-identity-2002')
  AND t.slug = 'ready-steady-go-paul-oakenfold'
  AND NOT EXISTS (
    SELECT 1 FROM collection_tracks ct WHERE ct.collection_id = ac.id AND ct.track_id = t.id
  );

INSERT INTO collection_tracks (collection_id, track_id, track_order, in_game_context)
SELECT ac.id, t.id, 1, 'Plays inside Club Fever during Vincent''s crowded Los Angeles nightclub sequence.'
FROM audio_collections ac
JOIN games g ON g.id = ac.game_id
CROSS JOIN tracks t
WHERE (LOWER(g.title) = 'collateral' OR g.slug = 'collateral-2004')
  AND t.slug = 'ready-steady-go-paul-oakenfold'
  AND NOT EXISTS (
    SELECT 1 FROM collection_tracks ct WHERE ct.collection_id = ac.id AND ct.track_id = t.id
  );

COMMIT;
