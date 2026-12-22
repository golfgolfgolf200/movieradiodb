import { NextResponse } from "next/server";
import { pool } from "@/lib/db";
import { CURATED_HUBS } from "@/lib/curated-hubs";

export const dynamic = "force-dynamic";

function escapeXml(str: string): string {
  return str
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&apos;");
}

export async function GET() {
  const baseUrl = "https://movieradiodb.com";

  const res = await pool.query(
    `SELECT
       ac.id, ac.slug, ac.title, ac.collection_type, ac.frequency_mhz,
       ac.genre_tags, ac.lore_description,
       COALESCE(ac.updated_at, g.updated_at, NOW()) AS published_at,
       g.title AS media_title, g.slug AS media_slug, g.release_year,
       COUNT(ct.id)::int AS track_count
     FROM audio_collections ac
     JOIN games g ON g.id = ac.game_id
     LEFT JOIN collection_tracks ct ON ct.collection_id = ac.id
     GROUP BY ac.id, g.title, g.slug, g.release_year, g.updated_at
     ORDER BY COALESCE(ac.updated_at, g.updated_at, NOW()) DESC, ac.id DESC
     LIMIT 35`
  );

  const items: string[] = [];

  for (const row of res.rows) {
    const url = `${baseUrl}/station/${row.slug}`;
    const pubDate = new Date(row.published_at || Date.now()).toUTCString();
    const freqPart = row.frequency_mhz ? ` (${row.frequency_mhz})` : "";
    const yearPart = row.release_year ? ` (${row.release_year})` : "";
    const tags = Array.isArray(row.genre_tags) ? row.genre_tags : [];
    const title = `${row.title}${freqPart} — ${row.media_title}${yearPart}`;
    const summary = row.lore_description
      ? `${row.lore_description} (${row.track_count} archived tracks • Tune live at ${baseUrl}/tuner?station=${row.slug} or browse vinyl editions at ${baseUrl}/vinyl)`
      : `Explore ${row.track_count} archived tracks from ${row.title} in ${row.media_title}${yearPart}, stream 30-second previews on the interactive FM tuner, or check vinyl pressings.`;

    const categoriesXml = tags
      .map((t: string) => `      <category>${escapeXml(t)}</category>`)
      .join("\n");

    items.push(`    <item>
      <title>${escapeXml(title)}</title>
      <link>${escapeXml(url)}</link>
      <guid isPermaLink="true">${escapeXml(url)}</guid>
      <pubDate>${escapeXml(pubDate)}</pubDate>
      <description>${escapeXml(summary)}</description>
${categoriesXml}
    </item>`);
  }

  for (const hub of CURATED_HUBS) {
    const url = `${baseUrl}/hub/${hub.slug}`;
    items.push(`    <item>
      <title>${escapeXml(`Curated Channel: ${hub.title}`)}</title>
      <link>${escapeXml(url)}</link>
      <guid isPermaLink="true">${escapeXml(url)}</guid>
      <pubDate>${escapeXml(new Date("2026-12-21T20:00:00Z").toUTCString())}</pubDate>
      <description>${escapeXml(hub.seoDescription)}</description>
      <category>Curated Hub</category>
    </item>`);
  }

  const lastBuildDate = new Date().toUTCString();
  const xml = `<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>${escapeXml("MovieRadioDB — New Movie Radio Stations, Film Scores & Vinyl Drops")}</title>
    <link>${baseUrl}</link>
    <atom:link href="${baseUrl}/feed.xml" rel="self" type="application/rss+xml" />
    <description>${escapeXml("Weekly digest of newly archived movie radio stations, needle-drop film soundtracks, cinema scores, and curated era hubs.")}</description>
    <language>en-us</language>
    <lastBuildDate>${escapeXml(lastBuildDate)}</lastBuildDate>
    <ttl>360</ttl>
${items.join("\n")}
  </channel>
</rss>`;

  return new NextResponse(xml, {
    headers: {
      "Content-Type": "application/rss+xml; charset=utf-8",
      "Cache-Control": "public, max-age=1800, s-maxage=3600",
    },
  });
}
