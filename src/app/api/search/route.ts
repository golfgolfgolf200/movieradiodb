import { NextResponse } from "next/server";
import { pool } from "@/lib/db";

export const dynamic = "force-dynamic";

export async function GET(request: Request) {
  const { searchParams } = new URL(request.url);
  const raw = (searchParams.get("q") || "").trim().slice(0, 80);

  if (raw.length < 2) {
    return NextResponse.json({ results: [] });
  }

  const pattern = `%${raw}%`;

  try {
    const [gamesRes, stationsRes, songsRes, entitiesRes] = await Promise.all([
      pool.query(
        `SELECT slug, title, release_year
         FROM games
         WHERE title ILIKE $1
         ORDER BY release_year DESC
         LIMIT 5`,
        [pattern]
      ),
      pool.query(
        `SELECT ac.slug, ac.title, ac.frequency_mhz, g.title AS game_title
         FROM audio_collections ac
         JOIN games g ON g.id = ac.game_id
         WHERE ac.title ILIKE $1 OR g.title ILIKE $1
         ORDER BY g.release_year DESC
         LIMIT 6`,
        [pattern]
      ),
      pool.query(
        `SELECT t.slug, t.title, e.name AS artist_name
         FROM tracks t
         LEFT JOIN entities e ON e.id = t.primary_artist_id
         WHERE t.title ILIKE $1 OR e.name ILIKE $1
         ORDER BY t.id DESC
         LIMIT 6`,
        [pattern]
      ),
      pool.query(
        `SELECT slug, name, entity_type
         FROM entities
         WHERE name ILIKE $1
         ORDER BY name ASC
         LIMIT 5`,
        [pattern]
      ),
    ]);

    const results = [
      ...gamesRes.rows.map((r) => ({
        type: "Game",
        title: r.title,
        subtitle: `${r.release_year}`,
        href: `/game/${r.slug}`,
      })),
      ...stationsRes.rows.map((r) => ({
        type: "Station / OST",
        title: r.title,
        subtitle: r.frequency_mhz ? `${r.frequency_mhz} • ${r.game_title}` : r.game_title,
        href: `/station/${r.slug}`,
      })),
      ...songsRes.rows.map((r) => ({
        type: "Song",
        title: r.title,
        subtitle: r.artist_name || "Track",
        href: `/song/${r.slug}`,
      })),
      ...entitiesRes.rows.map((r) => ({
        type: r.entity_type === "fictional_dj" ? "Radio DJ" : "Artist / Composer",
        title: r.name,
        subtitle: r.entity_type.replace("_", " "),
        href: r.entity_type === "fictional_dj" ? `/dj/${r.slug}` : `/artist/${r.slug}`,
      })),
    ];

    return NextResponse.json({ results });
  } catch {
    return NextResponse.json({ results: [] }, { status: 500 });
  }
}
