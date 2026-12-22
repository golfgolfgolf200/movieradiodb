import type { Metadata } from "next";
import { notFound } from "next/navigation";
import Link from "next/link";
import { pool } from "@/lib/db";
import { toTaxonomySlug } from "@/lib/taxonomy";
import { buildCommerceLinks } from "@/lib/monetization";

export const dynamic = "force-dynamic";

async function findPlatformGames(slug: string) {
  const platsRes = await pool.query<{ platform: string }>(
    `SELECT DISTINCT unnest(platforms) AS platform
     FROM games
     WHERE platforms IS NOT NULL`
  );

  const matchedPlatforms = platsRes.rows
    .map((r) => r.platform)
    .filter((p) => toTaxonomySlug(p) === slug);

  if (matchedPlatforms.length === 0) {
    return null;
  }

  const displayTitle = matchedPlatforms[0];

  const gamesRes = await pool.query(
    `SELECT
       g.id, g.slug, g.title, g.release_year, g.developer, g.summary,
       COUNT(ac.id) AS collection_count
     FROM games g
     LEFT JOIN audio_collections ac ON ac.game_id = g.id
     WHERE g.platforms && $1::text[]
     GROUP BY g.id
     ORDER BY g.release_year DESC, g.title ASC`,
    [matchedPlatforms]
  );

  return {
    robots: { index: false, follow: true }, displayTitle, games: gamesRes.rows };
}

export async function generateMetadata({
  params,
}: {
  params: Promise<{ slug: string }>;
}): Promise<Metadata> {
  const { slug } = await params;
  if (!/^[a-z0-9-]+$/.test(slug)) return {
    robots: { index: false, follow: true }, title: "Not Found" };
  const data = await findPlatformGames(slug);
  if (!data) return {
    robots: { index: false, follow: true }, title: "Platform Not Found" };

  const title = `${data.displayTitle} Movie Soundtracks & Radio Stations`;
  const description = `Complete archive of ${data.games.length} ${data.displayTitle} movie soundtracks, in-game radio dials, and vinyl pressings.`;

  return {
    title,
    robots: { index: true, follow: true },
    description,
    alternates: { canonical: `https://movieradiodb.com/platform/${slug}` },
    openGraph: { title, description, url: `https://movieradiodb.com/platform/${slug}`, type: "website" },
  };
}

export default async function PlatformPage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  if (!/^[a-z0-9-]+$/.test(slug)) {
    notFound();
  }

  const data = await findPlatformGames(slug);
  if (!data || data.games.length === 0) {
    notFound();
  }

  const commerce = buildCommerceLinks(`${data.displayTitle} movie soundtrack vinyl`);

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
      <nav className="text-xs font-mono text-zinc-500 mb-6 flex items-center gap-2">
        <Link href="/" className="hover:text-amber-400">ARCHIVE</Link>
        <span>/</span>
        <span>PLATFORM</span>
        <span>/</span>
        <span className="text-amber-400 uppercase">{data.displayTitle}</span>
      </nav>

      <div className="rounded-2xl border border-zinc-800 bg-zinc-900/50 p-6 sm:p-8">
        <span className="rounded bg-amber-400/15 px-2.5 py-1 font-mono text-xs font-semibold uppercase text-amber-400">
          Platform Archive &bull; {data.games.length} Games
        </span>
        <h1 className="mt-3 text-3xl sm:text-4xl font-bold tracking-tight text-zinc-100">
          {data.displayTitle} Movie Soundtracks &amp; Radio Stations
        </h1>
        <p className="mt-3 max-w-3xl text-sm text-zinc-400 leading-relaxed">
          Explore every indexed {data.displayTitle} title, complete with radio station tracklists, composers, and physical vinyl releases.
        </p>

        <div className="mt-6 flex flex-wrap gap-3">
          <a
            href={commerce.amazonUrl}
            target="_blank"
            rel="noopener noreferrer nofollow sponsored"
            className="inline-flex items-center gap-2 rounded-lg border border-amber-500/40 bg-amber-500/10 px-4 py-2 text-xs font-semibold text-amber-300 hover:bg-amber-500/20"
          >
            Shop {data.displayTitle} Soundtracks on Amazon &rarr;
          </a>
          {commerce.hasEbayTag && (
  <a
              href={commerce.ebayUrl}
              target="_blank"
              rel="noopener noreferrer nofollow sponsored"
              className="inline-flex items-center gap-2 rounded-lg border border-zinc-700 bg-zinc-900 px-4 py-2 text-xs font-semibold text-zinc-200 hover:bg-zinc-800"
            >
              Browse Retro OSTs on eBay &rarr;
            </a>
          )}
        </div>
      </div>

      <section className="mt-8 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {data.games.map((game) => (
          <Link
            key={game.id}
            href={`/game/${game.slug}`}
            className="group rounded-xl border border-zinc-800 bg-zinc-900/40 p-5 hover:border-amber-400/60 hover:bg-zinc-900/80 transition-all flex flex-col justify-between"
          >
            <div>
              <div className="flex items-center justify-between text-xs font-mono">
                <span className="text-amber-400">{game.release_year}</span>
                <span className="text-zinc-500">{game.collection_count} {Number(game.collection_count) === 1 ? "Archive" : "Archives"}</span>
              </div>
              <h2 className="mt-2 text-lg font-bold text-zinc-100 group-hover:text-amber-300">
                {game.title}
              </h2>
              {game.developer && (
                <p className="mt-1 text-xs text-zinc-500">{game.developer}</p>
              )}
              {game.summary && (
                <p className="mt-2 text-xs text-zinc-400 line-clamp-2">{game.summary}</p>
              )}
            </div>
            <div className="mt-4 pt-3 border-t border-zinc-800/80 text-xs font-mono text-amber-400">
              Open Game Archive &rarr;
            </div>
          </Link>
        ))}
      </section>
    </div>
  );
}
