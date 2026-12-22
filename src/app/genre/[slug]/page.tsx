import { PlayHartAvenueButton } from "@/components/PlayHartAvenueButton";
import type { Metadata } from "next";
import { notFound } from "next/navigation";
import Link from "next/link";
import { pool } from "@/lib/db";
import { toTaxonomySlug } from "@/lib/taxonomy";
import { buildCommerceLinks } from "@/lib/monetization";

export const dynamic = "force-dynamic";

async function findGenreCollections(slug: string) {
  const tagsRes = await pool.query<{ tag: string }>(
    `SELECT DISTINCT unnest(genre_tags) AS tag
     FROM audio_collections
     WHERE genre_tags IS NOT NULL`
  );

  const matchedTags = tagsRes.rows
    .map((r) => r.tag)
    .filter((tag) => toTaxonomySlug(tag) === slug);

  if (matchedTags.length === 0) {
    return null;
  }

  const displayTitle = matchedTags[0];

  const colRes = await pool.query(
    `SELECT
       ac.id, ac.slug, ac.title, ac.collection_type, ac.frequency_mhz, ac.genre_tags,
       g.title AS game_title, g.slug AS game_slug, g.release_year,
       COUNT(ct.id) AS track_count
     FROM audio_collections ac
     JOIN games g ON g.id = ac.game_id
     LEFT JOIN collection_tracks ct ON ct.collection_id = ac.id
     WHERE ac.genre_tags && $1::text[]
     GROUP BY ac.id, g.title, g.slug, g.release_year
     ORDER BY g.release_year DESC, ac.title ASC`,
    [matchedTags]
  );

  return {
    robots: { index: false, follow: true }, displayTitle, collections: colRes.rows };
}

export async function generateMetadata({
  params,
}: {
  params: Promise<{ slug: string }>;
}): Promise<Metadata> {
  const { slug } = await params;
  if (!/^[a-z0-9-]+$/.test(slug)) return {
    robots: { index: false, follow: true }, title: "Not Found" };
  const data = await findGenreCollections(slug);
  if (!data) return {
    robots: { index: false, follow: true }, title: "Genre Not Found" };

  const title = `${data.displayTitle} Movie Radio Stations & Soundtracks`;
  const description = `Browse ${data.collections.length} movie radio stations and original soundtracks tagged with ${data.displayTitle}, complete with tracklists and vinyl links.`;

  return {
    title,
    robots: { index: true, follow: true },
    description,
    alternates: { canonical: `https://movieradiodb.com/genre/${slug}` },
    openGraph: { title, description, url: `https://movieradiodb.com/genre/${slug}`, type: "website" },
  };
}

export default async function GenrePage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  if (!/^[a-z0-9-]+$/.test(slug)) {
    notFound();
  }

  const data = await findGenreCollections(slug);
  if (!data || data.collections.length === 0) {
    notFound();
  }

  const commerce = buildCommerceLinks(`${data.displayTitle} movie soundtrack vinyl`);

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
      <nav className="text-xs font-mono text-zinc-500 mb-6 flex items-center gap-2">
        <Link href="/" className="hover:text-amber-400">ARCHIVE</Link>
        <span>/</span>
        <span>GENRE</span>
        <span>/</span>
        <span className="text-amber-400 uppercase">{data.displayTitle}</span>
      </nav>

      <div className="rounded-2xl border border-zinc-800 bg-zinc-900/50 p-6 sm:p-8">
        <span className="rounded bg-amber-400/15 px-2.5 py-1 font-mono text-xs font-semibold uppercase text-amber-400">
          Genre Archive &bull; {data.collections.length} Collections
        </span>
        <h1 className="mt-3 text-3xl sm:text-4xl font-bold tracking-tight text-zinc-100">
          {data.displayTitle} Movie Radio Stations &amp; Soundtracks
        </h1>
        <p className="mt-3 max-w-3xl text-sm text-zinc-400 leading-relaxed">
          Verified tracklists, in-game radio stations, and official scores featuring {data.displayTitle}.
        </p>

        <div className="mt-6 flex flex-wrap items-center gap-3">
          <PlayHartAvenueButton label={`▶ Stream 108.0 FM (${data.displayTitle} Vibes)`} className="py-2 px-3.5 rounded-lg" />
          <a
            href="https://newcityradio.com"
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1.5 rounded-lg border border-cyan-500/40 bg-cyan-500/10 px-3.5 py-2 text-xs font-mono font-semibold text-cyan-300 hover:bg-cyan-500/20"
          >
            Rain Window &amp; Live FM &#8599;
          </a>
          <a
            href={commerce.amazonUrl}
            target="_blank"
            rel="noopener noreferrer nofollow sponsored"
            className="inline-flex items-center gap-2 rounded-lg border border-amber-500/40 bg-amber-500/10 px-4 py-2 text-xs font-semibold text-amber-300 hover:bg-amber-500/20"
          >
            Shop {data.displayTitle} VGM Vinyl on Amazon &rarr;
          </a>
          {commerce.hasEbayTag && (
  <a
              href={commerce.ebayUrl}
              target="_blank"
              rel="noopener noreferrer nofollow sponsored"
              className="inline-flex items-center gap-2 rounded-lg border border-zinc-700 bg-zinc-900 px-4 py-2 text-xs font-semibold text-zinc-200 hover:bg-zinc-800"
            >
              Find Rare Pressings on eBay &rarr;
            </a>
          )}
        </div>
      </div>

      <section className="mt-8 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {data.collections.map((col) => (
          <div
            key={col.id}
            className="group rounded-xl border border-zinc-800 bg-zinc-900/40 p-5 hover:border-amber-400/60 hover:bg-zinc-900/80 transition-all flex flex-col justify-between"
          >
            <div>
              <div className="flex items-center justify-between text-xs font-mono">
                <span className="uppercase text-amber-400">
                  {col.frequency_mhz || col.collection_type.replace("_", " ")}
                </span>
                <span className="text-zinc-500">{col.release_year}</span>
              </div>
              <Link href={`/station/${col.slug}`} className="mt-2 block text-lg font-bold text-zinc-100 group-hover:text-amber-300">
                {col.title}
              </Link>
              <Link href={`/game/${col.game_slug}`} className="mt-1 inline-block text-sm text-zinc-400 hover:text-zinc-200">
                {col.game_title}
              </Link>
            </div>
            <div className="mt-4 pt-3 border-t border-zinc-800/80 flex items-center justify-between text-xs text-zinc-400">
              <span>{col.track_count} Tracks</span>
              <Link href={`/station/${col.slug}`} className="font-mono text-amber-400 hover:underline">
                View Tracklist &rarr;
              </Link>
            </div>
          </div>
        ))}
      </section>
    </div>
  );
}
