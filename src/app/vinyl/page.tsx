import Link from "next/link";
import type { Metadata } from "next";
import { pool } from "@/lib/db";
import { buildCommerceLinks, tagExistingAffiliateUrl } from "@/lib/monetization";

export const dynamic = "force-dynamic";

export const metadata: Metadata = {
  title: "Vinyl & Physical Releases",
  description: "Official movie soundtrack vinyl pressings, CD box sets, and physical collector editions from Mondo, iam8bit, Laced Records, and Data Discs.",
  alternates: { canonical: "https://movieradiodb.com/vinyl" },
};

export default async function VinylPage() {
  let releases: Array<{
    id: number;
    format: string;
    label: string | null;
    catalog_number: string | null;
    release_year: number | null;
    affiliate_url: string | null;
    collection_title: string;
    collection_slug: string;
    game_title: string;
    game_slug: string;
  }> = [];

  try {
    const res = await pool.query(
      `SELECT pr.id, pr.format, pr.label, pr.catalog_number, pr.release_year, pr.affiliate_url,
              ac.title AS collection_title, ac.slug AS collection_slug,
              g.title AS game_title, g.slug AS game_slug
       FROM physical_releases pr
       JOIN audio_collections ac ON ac.id = pr.collection_id
       JOIN games g ON g.id = ac.game_id
       ORDER BY pr.release_year DESC NULLS LAST, g.title ASC`
    );
    releases = res.rows;
  } catch {
    // Fallback if physical_releases has no rows yet
  }

  return (
    <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <div className="mb-8">
        <Link href="/" className="text-xs font-mono uppercase tracking-wider text-amber-400 hover:underline">
          &larr; All Archives
        </Link>
        <h1 className="mt-2 text-3xl font-bold tracking-tight text-zinc-100">
          Vinyl &amp; Physical Releases ({releases.length})
        </h1>
        <p className="mt-2 text-zinc-400 max-w-2xl">
          Official LP pressings, CD box sets, and licensed physical collector editions from Mondo, iam8bit, Laced Records, Data Discs, and Square Enix Music.
        </p>
      </div>

      {releases.length === 0 ? (
        <div className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-8 text-zinc-400 space-y-3">
          <p>Physical pressing catalog entries are actively being indexed.</p>
          <p className="text-sm text-zinc-500">
            Browse any station or soundtrack page to view linked vinyl and physical collector editions.
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {releases.map((rel) => {
            const searchQuery = `${rel.game_title} ${rel.format} ${rel.label || ""}`.trim();
            const commerce = buildCommerceLinks(searchQuery);
            const amazonHref = rel.affiliate_url
              ? tagExistingAffiliateUrl(rel.affiliate_url, searchQuery)
              : commerce.amazonUrl;

            return (
              <div key={rel.id} className="rounded-xl border border-zinc-800 bg-zinc-900/60 p-5 flex flex-col justify-between">
                <div>
                  <div className="flex items-center justify-between text-xs font-mono">
                    <span className="text-amber-400 font-semibold">
                      {rel.format} {rel.release_year ? `• ${rel.release_year}` : ""}
                    </span>
                    {rel.catalog_number && (
                      <span className="text-zinc-500">{rel.catalog_number}</span>
                    )}
                  </div>
                  <Link href={`/station/${rel.collection_slug}`} className="mt-1.5 block text-lg font-semibold text-zinc-100 hover:text-amber-300">
                    {rel.collection_title}
                  </Link>
                  <Link href={`/game/${rel.game_slug}`} className="block text-sm text-zinc-400 hover:text-zinc-200">
                    {rel.game_title}
                  </Link>
                  {rel.label && (
                    <p className="mt-2 text-xs text-zinc-500">
                      Label: {rel.label}
                    </p>
                  )}
                </div>

                <div className="mt-4 pt-3 border-t border-zinc-800 space-y-2.5 text-xs">
                  <div className="flex flex-wrap items-center gap-2 font-mono">
                    <a
                      href={amazonHref}
                      target="_blank"
                      rel="noopener noreferrer nofollow sponsored"
                      className="rounded border border-amber-500/40 bg-amber-500/10 px-2.5 py-1 font-semibold text-amber-300 hover:bg-amber-500/20"
                    >
                      Amazon &rarr;
                    </a>
                    <a
                      href={commerce.discogsUrl}
                      target="_blank"
                      rel="noopener noreferrer nofollow"
                      className="rounded border border-emerald-500/40 bg-emerald-500/10 px-2.5 py-1 font-semibold text-emerald-300 hover:bg-emerald-500/20"
                    >
                      Discogs &rarr;
                    </a>
                    {commerce.hasEbayTag && (
  <a
                        href={commerce.ebayUrl}
                        target="_blank"
                        rel="noopener noreferrer nofollow sponsored"
                        className="rounded border border-sky-500/40 bg-sky-500/10 px-2.5 py-1 font-semibold text-sky-300 hover:bg-sky-500/20"
                      >
                        eBay &rarr;
                      </a>
                    )}
                    <a
                      href={commerce.appleMusicUrl}
                      target="_blank"
                      rel="noopener noreferrer nofollow sponsored"
                      className="rounded border border-rose-500/40 bg-rose-500/10 px-2.5 py-1 font-semibold text-rose-300 hover:bg-rose-500/20"
                    >
                      Apple Music &rarr;
                    </a>
                  </div>
                  <div className="flex items-center justify-between text-zinc-400 pt-1">
                    <Link href={`/station/${rel.collection_slug}`} className="hover:text-amber-400">
                      View Tracklist &rarr;
                    </Link>
                    <Link href={`/game/${rel.game_slug}`} className="hover:text-zinc-200">
                      Game Hub &rarr;
                    </Link>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </main>
  );
}
