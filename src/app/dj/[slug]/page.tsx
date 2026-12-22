import type { Metadata } from "next";
import { notFound } from "next/navigation";
import Link from "next/link";
import { pool } from "@/lib/db";
import { buildCommerceLinks } from "@/lib/monetization";

export const dynamic = "force-dynamic";

export async function generateMetadata({
  params,
}: {
  params: Promise<{ slug: string }>;
}): Promise<Metadata> {
  const { slug } = await params;
  if (!/^[a-z0-9-]+$/.test(slug)) return {
    robots: { index: false, follow: true }, title: "Not Found" };
  const res = await pool.query(
    `SELECT e.name, e.bio,
            st.station_title, st.game_title, st.va_name
     FROM entities e
     LEFT JOIN LATERAL (
       SELECT ac.title AS station_title, g.title AS game_title, va.name AS va_name
       FROM collection_hosts ch
       JOIN audio_collections ac ON ac.id = ch.collection_id
       JOIN games g ON g.id = ac.game_id
       LEFT JOIN entities va ON va.id = ch.voiced_by_entity_id
       WHERE ch.dj_entity_id = e.id
       LIMIT 1
     ) st ON TRUE
     WHERE e.slug = $1 AND e.entity_type = 'fictional_dj' LIMIT 1`,
    [slug]
  );
  if (res.rows.length === 0) return {
    robots: { index: false, follow: true }, title: "DJ Not Found" };
  const dj = res.rows[0];
  const contextBit = dj.station_title && dj.game_title ? ` (${dj.station_title}, ${dj.game_title})` : "";
  const vaBit = dj.va_name && dj.va_name !== dj.name ? ` Voiced by ${dj.va_name}.` : "";
  const title = `${dj.name}${contextBit} — Movie Radio Host & Voice Actor`;
  const description = dj.bio || `${dj.name} radio host profile${contextBit}.${vaBit} Full station tracklist, DJ quotes, and soundtrack links.`;
  return {
    title,
    robots: { index: true, follow: true },
    description,
    alternates: { canonical: `https://movieradiodb.com/dj/${slug}` },
    openGraph: { title, description, url: `https://movieradiodb.com/dj/${slug}`, type: "profile" },
  };
}

export default async function DjPage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  if (!/^[a-z0-9-]+$/.test(slug)) {
    notFound();
  }

  const djRes = await pool.query(
    `SELECT id, slug, name, bio
     FROM entities
     WHERE slug = $1 AND entity_type = 'fictional_dj'
     LIMIT 1`,
    [slug]
  );

  if (djRes.rows.length === 0) {
    notFound();
  }

  const dj = djRes.rows[0];

  const stationsRes = await pool.query(
    `SELECT
       ac.slug AS station_slug, ac.title AS station_title, ac.frequency_mhz, ac.lore_description,
       g.slug AS game_slug, g.title AS game_title, g.release_year,
       va.slug AS va_slug, va.name AS va_name,
       ch.role_notes
     FROM collection_hosts ch
     JOIN audio_collections ac ON ac.id = ch.collection_id
     JOIN games g ON g.id = ac.game_id
     LEFT JOIN entities va ON va.id = ch.voiced_by_entity_id
     WHERE ch.dj_entity_id = $1
     ORDER BY g.release_year DESC`,
    [dj.id]
  );

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
      <nav className="text-xs font-mono text-zinc-500 mb-6 flex items-center gap-2">
        <Link href="/" className="hover:text-amber-400">ARCHIVE</Link>
        <span>/</span>
        <span>DJ</span>
        <span>/</span>
        <span className="text-amber-400">{dj.name}</span>
      </nav>

      <div className="rounded-2xl border border-zinc-800 bg-zinc-900/50 p-6 sm:p-8">
        <span className="rounded bg-amber-400/15 px-2.5 py-1 font-mono text-xs font-semibold uppercase text-amber-400">
          In-Game Radio Host
        </span>
        <h1 className="mt-3 text-3xl sm:text-4xl font-bold tracking-tight text-zinc-100">
          {dj.name} — Radio Station &amp; Voice Actor Profile
        </h1>
        {dj.bio && (
          <p className="mt-4 text-sm text-zinc-400 leading-relaxed">{dj.bio}</p>
        )}
      </div>

      {stationsRes.rows.length > 0 && (() => {
        const primary = stationsRes.rows[0];
        const primaryLinks = buildCommerceLinks(`${primary.game_title} ${primary.station_title} soundtrack`);
        return (
          <div className="mt-6 mb-8 flex flex-wrap gap-3">
            <a
              href={primaryLinks.appleMusicUrl}
              target="_blank"
              rel="noopener noreferrer nofollow sponsored"
              className="inline-flex items-center gap-2 rounded-lg border border-rose-500/40 bg-rose-500/10 px-4 py-2 text-xs font-semibold text-rose-300 hover:bg-rose-500/20 transition-colors"
            >
              Listen on Apple Music &rarr;
            </a>
            <a
              href={primaryLinks.amazonUrl}
              target="_blank"
              rel="noopener noreferrer nofollow sponsored"
              className="inline-flex items-center gap-2 rounded-lg border border-amber-500/40 bg-amber-500/10 px-4 py-2 text-xs font-semibold text-amber-300 hover:bg-amber-500/20 transition-colors"
            >
              Shop {primary.game_title} Soundtracks on Amazon &rarr;
            </a>
            {primaryLinks.hasEbayTag && (
  <a
                href={primaryLinks.ebayUrl}
                target="_blank"
                rel="noopener noreferrer nofollow sponsored"
                className="inline-flex items-center gap-2 rounded-lg border border-zinc-700 bg-zinc-900 px-4 py-2 text-xs font-semibold text-zinc-200 hover:bg-zinc-800 transition-colors"
              >
                Find Collector Pressings on eBay &rarr;
              </a>
            )}
          </div>
        );
      })()}

      <section className="mt-8 space-y-4">
        <h2 className="text-lg font-semibold text-zinc-100">
          Hosted Stations ({stationsRes.rows.length})
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {stationsRes.rows.map((st, idx) => {
            const stLinks = buildCommerceLinks(`${st.game_title} ${st.station_title} soundtrack`);
            return (
              <div key={idx} className="rounded-xl border border-zinc-800 bg-zinc-900/40 p-5 flex flex-col justify-between">
                <div>
                  <div className="text-xs font-mono text-amber-400">
                    {st.frequency_mhz || "RADIO STATION"} &bull; {st.release_year}
                  </div>
                  <Link href={`/station/${st.station_slug}`} className="mt-1.5 block text-xl font-bold text-zinc-100 hover:text-amber-300">
                    {st.station_title}
                  </Link>
                  <Link href={`/game/${st.game_slug}`} className="mt-1 block text-sm text-zinc-400 hover:text-zinc-200">
                    {st.game_title}
                  </Link>
                  {st.va_name && (
                    <p className="mt-3 text-xs text-zinc-400">
                      Voiced by{" "}
                      <Link href={`/artist/${st.va_slug}`} className="text-amber-400 hover:underline">
                        {st.va_name}
                      </Link>
                    </p>
                  )}
                </div>

                <div className="mt-4 pt-3 border-t border-zinc-800/80 flex items-center justify-between gap-2 text-xs font-mono">
                  <div className="flex items-center gap-3">
                    <a
                      href={stLinks.appleMusicUrl}
                      target="_blank"
                      rel="nofollow sponsored noopener noreferrer"
                      className="text-rose-400 hover:underline"
                    >
                      Apple Music
                    </a>
                    <a
                      href={stLinks.amazonUrl}
                      target="_blank"
                      rel="nofollow sponsored noopener noreferrer"
                      className="text-amber-400 hover:underline"
                    >
                      Amazon
                    </a>
                    {stLinks.hasEbayTag && (
  <a
                        href={stLinks.ebayUrl}
                        target="_blank"
                        rel="nofollow sponsored noopener noreferrer"
                        className="text-sky-400 hover:underline"
                      >
                        eBay
                      </a>
                    )}
                  </div>
                  <Link
                    href={`/station/${st.station_slug}`}
                    className="text-zinc-200 hover:text-amber-400 shrink-0"
                  >
                    Tracklist &rarr;
                  </Link>
                </div>
              </div>
            );
          })}
        </div>
      </section>
    </div>
  );
}
