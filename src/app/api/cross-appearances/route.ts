import { NextRequest, NextResponse } from "next/server";
import { pool } from "@/lib/db";

export const dynamic = "force-dynamic";

function norm(str: string): string {
  return str.toLowerCase().replace(/\([^)]*\)/g, " ").replace(/[^a-z0-9]+/g, " ").trim();
}

export async function GET(req: NextRequest) {
  const { searchParams } = new URL(req.url);
  const type = searchParams.get("type") || "song";
  const slug = (searchParams.get("slug") || "").trim();
  const title = (searchParams.get("title") || "").trim();
  const artist = (searchParams.get("artist") || "").trim();
  const isrc = (searchParams.get("isrc") || "").trim();

  try {
    if (type === "artist") {
      const targetName = artist || title;
      if (!targetName && !slug) return NextResponse.json({ match: null });
      const normName = norm(targetName);
      const entRes = await pool.query(
        `SELECT id, slug, name FROM entities
         WHERE entity_type != 'fictional_dj'
           AND (($1 <> '' AND slug = $1) OR LOWER(TRIM(name)) = LOWER(TRIM($2)) OR TRIM(REGEXP_REPLACE(LOWER(name), '[^a-z0-9]+', ' ', 'g')) = $3)
         LIMIT 1`,
        [slug, targetName, normName]
      );
      if (entRes.rows.length === 0) return NextResponse.json({ match: null });
      const ent = entRes.rows[0];
      const [appsRes, countRes] = await Promise.all([
        pool.query(
          `SELECT DISTINCT ON (ac.id, t.id) t.slug AS song_slug, t.title AS song_title, ac.slug AS station_slug, ac.title AS station_title, ac.frequency_mhz, g.slug AS title_slug, g.title AS media_title, g.release_year
           FROM tracks t JOIN collection_tracks ct ON ct.track_id = t.id JOIN audio_collections ac ON ac.id = ct.collection_id JOIN games g ON g.id = ac.game_id
           WHERE t.primary_artist_id = $1 ORDER BY ac.id, t.id, g.release_year DESC NULLS LAST LIMIT 6`,
          [ent.id]
        ),
        pool.query(`SELECT COUNT(DISTINCT (ct.collection_id, ct.track_id))::int AS total FROM tracks t JOIN collection_tracks ct ON ct.track_id = t.id WHERE t.primary_artist_id = $1`, [ent.id]),
      ]);
      const totalAppearances = countRes.rows[0]?.total ?? appsRes.rows.length;
      if (totalAppearances === 0) return NextResponse.json({ match: null });
      return NextResponse.json({
        match: {
          kind: "artist",
          url: `https://movieradiodb.com/artist/${ent.slug}`,
          name: ent.name,
          totalAppearances,
          appearances: appsRes.rows.map((r) => ({
            songTitle: r.song_title,
            songUrl: `https://movieradiodb.com/song/${r.song_slug}`,
            stationTitle: r.station_title,
            stationUrl: `https://movieradiodb.com/station/${r.station_slug}`,
            frequency: r.frequency_mhz || null,
            mediaTitle: r.media_title,
            mediaYear: r.release_year || null,
            mediaUrl: `https://movieradiodb.com/game/${r.title_slug}`,
          })),
        },
      });
    }

    if (!title && !slug && !isrc) return NextResponse.json({ match: null });
    const normTitle = norm(title);
    const normArtist = norm(artist);
    const trackRes = await pool.query(
      `SELECT t.id, t.slug, t.title, e.name AS artist_name
       FROM tracks t LEFT JOIN entities e ON e.id = t.primary_artist_id
       WHERE ($1 <> '' AND t.isrc = $1)
          OR (($2 <> '' AND t.slug = $2) AND ($4 = '' OR e.name IS NULL OR LOWER(e.name) LIKE '%' || LOWER($5) || '%' OR LOWER($5) LIKE '%' || LOWER(e.name) || '%'))
          OR ($3 <> '' AND TRIM(REGEXP_REPLACE(LOWER(REGEXP_REPLACE(t.title, '\([^)]*\)', ' ', 'g')), '[^a-z0-9]+', ' ', 'g')) = $3
              AND ($4 = '' OR (e.name IS NOT NULL AND (TRIM(REGEXP_REPLACE(LOWER(e.name), '[^a-z0-9]+', ' ', 'g')) = $4 OR LOWER(e.name) LIKE '%' || LOWER($5) || '%' OR LOWER($5) LIKE '%' || LOWER(e.name) || '%'))))
       LIMIT 1`,
      [isrc, slug, normTitle, normArtist, artist]
    );
    if (trackRes.rows.length === 0) return NextResponse.json({ match: null });
    const tr = trackRes.rows[0];
    const appsRes = await pool.query(
      `SELECT DISTINCT ON (ac.id) ct.in_game_context, ac.slug AS station_slug, ac.title AS station_title, ac.frequency_mhz, g.slug AS title_slug, g.title AS media_title, g.release_year
       FROM collection_tracks ct JOIN audio_collections ac ON ac.id = ct.collection_id JOIN games g ON g.id = ac.game_id
       WHERE ct.track_id = $1 ORDER BY ac.id, g.release_year DESC NULLS LAST LIMIT 6`,
      [tr.id]
    );
    if (appsRes.rows.length === 0) return NextResponse.json({ match: null });
    return NextResponse.json({
      match: {
        kind: "song",
        url: `https://movieradiodb.com/song/${tr.slug}`,
        name: tr.title,
        artistName: tr.artist_name || null,
        totalAppearances: appsRes.rows.length,
        appearances: appsRes.rows.map((r) => ({
          stationTitle: r.station_title,
          stationUrl: `https://movieradiodb.com/station/${r.station_slug}`,
          frequency: r.frequency_mhz || null,
          mediaTitle: r.media_title,
          mediaYear: r.release_year || null,
          mediaUrl: `https://movieradiodb.com/game/${r.title_slug}`,
          context: r.in_game_context || null,
        })),
      },
    });
  } catch {
    return NextResponse.json({ match: null });
  }
}
