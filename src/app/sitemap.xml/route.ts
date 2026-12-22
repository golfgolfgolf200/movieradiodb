import { NextResponse } from "next/server";
import { pool } from "@/lib/db";
import { toTaxonomySlug } from "@/lib/taxonomy";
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
  const baseUrl = (process.env.NEXT_PUBLIC_SITE_URL || "https://movieradiodb.com").replace(/\/+$/, "");
  const fallbackDate = new Date().toISOString().split("T")[0];

  const staticPaths = [
    { loc: "/", priority: "1.0", changefreq: "daily" },
    { loc: "/tuner", priority: "0.95", changefreq: "daily" },
    { loc: "/stations", priority: "0.90", changefreq: "daily" },
    { loc: "/hubs", priority: "0.90", changefreq: "weekly" },
    { loc: "/soundtracks", priority: "0.90", changefreq: "daily" },
    { loc: "/moments", priority: "0.90", changefreq: "weekly" },
    { loc: "/passport", priority: "0.85", changefreq: "weekly" },
    { loc: "/vinyl", priority: "0.85", changefreq: "weekly" },
    { loc: "/news", priority: "0.90", changefreq: "daily" },
    { loc: "/browser", priority: "0.90", changefreq: "weekly" },
    { loc: "/os", priority: "0.90", changefreq: "weekly" },
    { loc: "/questions", priority: "0.80", changefreq: "monthly" },
    { loc: "/about", priority: "0.75", changefreq: "monthly" },
    { loc: "/privacy", priority: "0.60", changefreq: "monthly" },
    { loc: "/terms", priority: "0.60", changefreq: "monthly" },
  ];

  const urls: string[] = staticPaths.map(
    (p) => `  <url>
    <loc>${escapeXml(`${baseUrl}${p.loc}`)}</loc>
    <lastmod>${fallbackDate}</lastmod>
    <changefreq>${p.changefreq}</changefreq>
    <priority>${p.priority}</priority>
  </url>`
  );

  try {
    const [gamesRes, collectionsRes, tracksRes, artistsRes, djsRes, genresRes, platformsRes] = await Promise.all([
      pool.query("SELECT slug, updated_at FROM games ORDER BY id DESC LIMIT 10000"),
      pool.query("SELECT slug, updated_at FROM audio_collections ORDER BY id DESC LIMIT 15000"),
      pool.query("SELECT slug FROM tracks WHERE slug IS NOT NULL ORDER BY id DESC LIMIT 20000"),
      pool.query(`SELECT DISTINCT e.slug FROM entities e JOIN tracks t ON t.primary_artist_id = e.id WHERE e.slug IS NOT NULL LIMIT 5000`),
      pool.query(`SELECT DISTINCT e.slug FROM entities e JOIN collection_hosts ch ON ch.dj_entity_id = e.id WHERE e.slug IS NOT NULL LIMIT 3000`),
      pool.query(`SELECT DISTINCT unnest(genre_tags) AS tag FROM audio_collections WHERE genre_tags IS NOT NULL`),
      pool.query(`SELECT DISTINCT unnest(platforms) AS platform FROM games WHERE platforms IS NOT NULL`),
    ]);

    for (const g of gamesRes.rows) {
      const lastmod = g.updated_at ? new Date(g.updated_at).toISOString().split("T")[0] : fallbackDate;
      urls.push(`  <url><loc>${escapeXml(`${baseUrl}/game/${g.slug}`)}</loc><lastmod>${lastmod}</lastmod><changefreq>weekly</changefreq><priority>0.85</priority></url>`);
    }

    for (const c of collectionsRes.rows) {
      const lastmod = c.updated_at ? new Date(c.updated_at).toISOString().split("T")[0] : fallbackDate;
      urls.push(`  <url><loc>${escapeXml(`${baseUrl}/station/${c.slug}`)}</loc><lastmod>${lastmod}</lastmod><changefreq>weekly</changefreq><priority>0.85</priority></url>`);
    }

    for (const t of tracksRes.rows) {
      urls.push(`  <url><loc>${escapeXml(`${baseUrl}/song/${t.slug}`)}</loc><lastmod>${fallbackDate}</lastmod><changefreq>monthly</changefreq><priority>0.75</priority></url>`);
    }

    for (const a of artistsRes.rows) {
      urls.push(`  <url><loc>${escapeXml(`${baseUrl}/artist/${a.slug}`)}</loc><lastmod>${fallbackDate}</lastmod><changefreq>monthly</changefreq><priority>0.70</priority></url>`);
    }

    for (const d of djsRes.rows) {
      urls.push(`  <url><loc>${escapeXml(`${baseUrl}/dj/${d.slug}`)}</loc><lastmod>${fallbackDate}</lastmod><changefreq>monthly</changefreq><priority>0.70</priority></url>`);
    }

    const genreSlugs = new Set<string>();
    for (const row of genresRes.rows) {
      if (!row.tag) continue;
      const gSlug = toTaxonomySlug(String(row.tag));
      if (gSlug && /^[a-z0-9-]+$/.test(gSlug)) genreSlugs.add(gSlug);
    }
    for (const gSlug of Array.from(genreSlugs).sort()) {
      urls.push(`  <url><loc>${escapeXml(`${baseUrl}/genre/${gSlug}`)}</loc><lastmod>${fallbackDate}</lastmod><changefreq>weekly</changefreq><priority>0.75</priority></url>`);
    }

    const platformSlugs = new Set<string>();
    for (const row of platformsRes.rows) {
      if (!row.platform) continue;
      const pSlug = toTaxonomySlug(String(row.platform));
      if (pSlug && /^[a-z0-9-]+$/.test(pSlug)) platformSlugs.add(pSlug);
    }
    for (const pSlug of Array.from(platformSlugs).sort()) {
      urls.push(`  <url><loc>${escapeXml(`${baseUrl}/platform/${pSlug}`)}</loc><lastmod>${fallbackDate}</lastmod><changefreq>weekly</changefreq><priority>0.75</priority></url>`);
    }

    for (const hub of CURATED_HUBS) {
      urls.push(`  <url><loc>${escapeXml(`${baseUrl}/hub/${hub.slug}`)}</loc><lastmod>${fallbackDate}</lastmod><changefreq>weekly</changefreq><priority>0.85</priority></url>`);
    }
  } catch {
    // Serves valid static sitemap if DB is unreachable
  }

  const xml = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${urls.join("\n")}
</urlset>`;

  return new NextResponse(xml, {
    status: 200,
    headers: {
      "Content-Type": "application/xml; charset=utf-8",
      "Cache-Control": "public, max-age=3600, s-maxage=3600",
    },
  });
}
