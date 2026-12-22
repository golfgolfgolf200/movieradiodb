import type { Metadata } from "next";
import { notFound } from "next/navigation";
import Link from "next/link";
import { pool } from "@/lib/db";
import { buildCommerceLinks, buildDiscogsReleaseUrl, tagExistingAffiliateUrl } from "@/lib/monetization";
import { toTaxonomySlug } from "@/lib/taxonomy";

export const dynamic = "force-dynamic";

export async function generateMetadata({
  params,
}: {
  params: Promise<{ slug: string }>;
}): Promise<Metadata> {
  const { slug } = await params;
  if (!/^[a-z0-9-]+$/.test(slug)) return { robots: { index: false, follow: true }, title: "Not Found" };
  const res = await pool.query(
    `SELECT g.title, g.release_year, g.summary,
            ARRAY(
              SELECT ac.title
              FROM audio_collections ac
              WHERE ac.game_id = g.id
              ORDER BY ac.title ASC
              LIMIT 4
            ) AS station_names,
            (SELECT COUNT(*)::int FROM audio_collections ac WHERE ac.game_id = g.id) AS station_count
     FROM games g WHERE g.slug = $1 LIMIT 1`,
    [slug]
  );
  if (res.rows.length === 0) return { robots: { index: false, follow: true }, title: "Not Found" };
  const game = res.rows[0];
  const yearStr = game.release_year ? ` (${game.release_year})` : "";
  const stList = Array.isArray(game.station_names) && game.station_names.length > 0
    ? ` including ${game.station_names.join(", ")}`
    : "";
  const title = `${game.title}${yearStr} Radio Stations & Full Soundtrack Tracklist`;
  const description = `Complete guide to all ${game.station_count || ""} radio stations and soundtrack songs in ${game.title}${yearStr}${stList} — with DJ hosts, audio previews, and Spotify links.`.replace("all  radio", "all radio");
  const ogImageUrl = `https://movieradiodb.com/api/og/game/${slug}`;
  return {
    title,
    description,
    robots: { index: true, follow: true },
    alternates: { canonical: `https://movieradiodb.com/game/${slug}` },
    openGraph: {
      title,
      description,
      url: `https://movieradiodb.com/game/${slug}`,
      type: "website",
      images: [{ url: ogImageUrl, width: 1200, height: 630, alt: title }],
    },
    twitter: {
      card: "summary_large_image",
      title,
      description,
      images: [ogImageUrl],
    },
  };
}

export default async function GamePage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  if (!/^[a-z0-9-]+$/.test(slug)) {
    notFound();
  }

  const gameRes = await pool.query(
    `SELECT
       g.id, g.slug, g.title, g.release_year, g.developer, g.publisher,
       g.platforms, g.era, g.summary,
       f.name AS franchise_name
     FROM games g
     LEFT JOIN franchises f ON f.id = g.franchise_id
     WHERE g.slug = $1
     LIMIT 1`,
    [slug]
  );

  if (gameRes.rows.length === 0) {
    notFound();
  }

  const game = gameRes.rows[0];

  const [collectionsRes, releasesRes] = await Promise.all([
    pool.query(
      `SELECT
         ac.id, ac.slug, ac.title, ac.collection_type, ac.frequency_mhz,
         ac.genre_tags, ac.lore_description,
         COUNT(ct.id) AS track_count
       FROM audio_collections ac
       LEFT JOIN collection_tracks ct ON ct.collection_id = ac.id
       WHERE ac.game_id = $1
       GROUP BY ac.id
       ORDER BY ac.title ASC`,
      [game.id]
    ),
    pool.query(
      `SELECT id, format, label, catalog_number, release_year, discogs_release_id, affiliate_url
       FROM physical_releases
       WHERE game_id = $1
       ORDER BY release_year DESC NULLS LAST
       LIMIT 8`,
      [game.id]
    ),
  ]);

  const collections = collectionsRes.rows;

  const totalGameTracks = collections.reduce((acc, c) => acc + Number(c.track_count || 0), 0);
  const gameGenres = Array.from(
    new Set(
      collections.flatMap((c) => (Array.isArray(c.genre_tags) ? (c.genre_tags as string[]) : []))
    )
  ).slice(0, 12);
  const collectionNames = collections.map((c) => c.title).join(", ");

  const jsonLd = {
    "@context": "https://schema.org",
    "@graph": [
      {
        "@type": "Movie",
        "@id": `https://movieradiodb.com/game/${slug}#movie`,
        url: `https://movieradiodb.com/game/${slug}`,
        name: game.title,
        datePublished: String(game.release_year),
        director: game.developer ? { "@type": "Person", name: game.developer } : undefined,
        productionCompany: game.publisher ? { "@type": "Organization", name: game.publisher } : undefined,
        description: game.summary || `${game.title} radio stations and soundtrack archive`,
        hasPart: collections.map((c) => ({
          "@type": "MusicPlaylist",
          name: c.title,
          url: `https://movieradiodb.com/station/${c.slug}`,
          numTracks: Number(c.track_count || 0),
        })),
      },
      {
        "@type": "MusicAlbum",
        "@id": `https://movieradiodb.com/game/${slug}#soundtrack`,
        url: `https://movieradiodb.com/game/${slug}`,
        name: `${game.title} (Original Soundtrack & Radio Archive)`,
        albumReleaseType: "http://schema.org/SoundtrackAlbum",
        datePublished: String(game.release_year),
        numTracks: totalGameTracks,
        genre: gameGenres.length > 0 ? gameGenres : undefined,
        byArtist: game.developer ? { "@type": "Organization", name: game.developer } : undefined,
        about: { "@id": `https://movieradiodb.com/game/${slug}#movie` },
      },
      {
        "@type": "BreadcrumbList",
        itemListElement: [
          { "@type": "ListItem", position: 1, name: "Archive", item: "https://movieradiodb.com/" },
          { "@type": "ListItem", position: 2, name: game.title, item: `https://movieradiodb.com/game/${slug}` },
        ],
      },
      {
        "@type": "FAQPage",
        mainEntity: [
          {
            "@type": "Question",
            name: `What radio stations and soundtracks are in ${game.title}?`,
            acceptedAnswer: {
              "@type": "Answer",
              text: `${game.title} (${game.release_year}) includes ${collections.length} indexed audio collection${collections.length === 1 ? "" : "s"} (${totalGameTracks} tracks total)${collectionNames ? `: ${collectionNames}` : ""}.`,
            },
          },
        ],
      },
    ],
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd).replace(/</g, "\\u003c") }}
      />
      <nav className="text-xs font-mono text-zinc-500 mb-6 flex items-center gap-2">
        <Link href="/" className="hover:text-amber-400">ARCHIVE</Link>
        <span>/</span>
        <span className="text-amber-400">{game.title}</span>
      </nav>

      <div className="rounded-2xl border border-zinc-800 bg-zinc-900/50 p-6 sm:p-8">
        <div className="flex flex-wrap items-center gap-3 text-xs font-mono">
          <span className="rounded bg-amber-400/15 px-2.5 py-1 text-amber-400 font-semibold uppercase">
            {game.release_year}
          </span>
          {game.franchise_name && (
            <span className="text-zinc-400">{game.franchise_name}</span>
          )}
          {game.developer && (
            <span className="text-zinc-500">&bull; {game.developer}</span>
          )}
          {game.era && (
            <span className="text-zinc-500">&bull; {game.era}</span>
          )}
        </div>

        <h1 className="mt-3 text-3xl sm:text-4xl font-bold tracking-tight text-zinc-100">
          {game.title} — Radio Stations &amp; Soundtrack Archive
        </h1>

        {(() => {
          const commerce = buildCommerceLinks(`${game.title} soundtrack vinyl cd`);
          return (
            <div className="mt-4 flex flex-wrap items-center gap-2 text-xs font-mono">
              <a
                href={commerce.discogsUrl}
                target="_blank"
                rel="noopener noreferrer nofollow"
                className="rounded-lg border border-emerald-500/40 bg-emerald-500/10 px-3 py-1.5 font-semibold text-emerald-300 hover:bg-emerald-500/20 transition-colors"
              >
                Shop Vinyl &amp; CD on Discogs &rarr;
              </a>
              <a
                href={commerce.amazonUrl}
                target="_blank"
                rel="noopener noreferrer nofollow sponsored"
                className="rounded-lg border border-amber-500/40 bg-amber-500/10 px-3 py-1.5 font-semibold text-amber-300 hover:bg-amber-500/20 transition-colors"
              >
                Search Amazon &rarr;
              </a>
              {commerce.hasEbayTag && (
                <a
                  href={commerce.ebayUrl}
                  target="_blank"
                  rel="noopener noreferrer nofollow sponsored"
                  className="rounded-lg border border-sky-500/40 bg-sky-500/10 px-3 py-1.5 font-semibold text-sky-300 hover:bg-sky-500/20 transition-colors"
                >
                  Rare Editions on eBay &rarr;
                </a>
              )}
              <Link
                href="/browser"
                className="rounded-lg border border-cyan-500/40 bg-cyan-500/10 px-3 py-1.5 font-semibold text-cyan-300 hover:bg-cyan-500/20 transition-colors"
              >
                Open in Hart Avenue Browser &rarr;
              </Link>
            </div>
          );
        })()}

        {((game.platforms && game.platforms.length > 0) || gameGenres.length > 0) && (
          <div className="mt-4 flex flex-wrap items-center gap-2">
            {Array.isArray(game.platforms) &&
              game.platforms.map((plat: string) => (
                <Link
                  key={plat}
                  href={`/platform/${toTaxonomySlug(plat)}`}
                  className="rounded border border-zinc-800 bg-zinc-950 px-2.5 py-0.5 font-mono text-xs text-zinc-400 hover:border-amber-400/50 hover:text-amber-300 transition-colors"
                >
                  {plat}
                </Link>
              ))}
            {gameGenres.map((genre) => (
              <Link
                key={genre}
                href={`/genre/${toTaxonomySlug(genre)}`}
                className="rounded-full border border-zinc-800 bg-zinc-950 px-3 py-0.5 font-mono text-xs text-zinc-300 hover:border-amber-400/50 hover:text-amber-300 transition-colors"
              >
                #{genre}
              </Link>
            ))}
          </div>
        )}

        {game.summary && (
          <p className="mt-4 max-w-3xl text-sm text-zinc-400 leading-relaxed">
            {game.summary}
          </p>
        )}
      </div>

      <div className="mt-8 grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-zinc-100">
              Stations &amp; Soundtracks ({collections.length})
            </h2>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {collections.map((col) => {
              const baseTitle = col.title.toLowerCase().includes(game.title.toLowerCase())
                ? col.title
                : `${game.title} ${col.title}`;
              const colQuery = /\b(soundtracks?|score)$/i.test(baseTitle.trim())
                ? baseTitle.trim()
                : `${baseTitle.trim()} soundtrack`;
              const colCommerce = buildCommerceLinks(colQuery);
              return (
                <div
                  key={col.id}
                  className="group rounded-xl border border-zinc-800 bg-zinc-900/40 p-5 hover:border-amber-400/60 hover:bg-zinc-900/80 transition-all flex flex-col justify-between"
                >
                  <div>
                    <div className="flex items-center justify-between text-xs font-mono">
                      <span className="uppercase text-amber-400">
                        {col.frequency_mhz || col.collection_type.replace("_", " ")}
                      </span>
                      <span className="text-zinc-500">{col.track_count} Tracks</span>
                    </div>
                    <Link href={`/station/${col.slug}`} className="block mt-2">
                      <h3 className="text-lg font-bold text-zinc-100 group-hover:text-amber-300 transition-colors">
                        {col.title}
                      </h3>
                    </Link>
                    {col.lore_description && (
                      <p className="mt-1.5 text-xs text-zinc-400 line-clamp-2">
                        {col.lore_description}
                      </p>
                    )}
                    {col.genre_tags && col.genre_tags.length > 0 && (
                      <div className="mt-2.5 text-xs text-zinc-500 truncate">
                        {col.genre_tags.join(" • ")}
                      </div>
                    )}
                  </div>

                  <div className="mt-4 pt-3 border-t border-zinc-800/80 flex items-center justify-between gap-2 text-xs font-mono">
                    <div className="flex items-center gap-3">
                      <a
                        href={colCommerce.amazonUrl}
                        target="_blank"
                        rel="nofollow sponsored noopener noreferrer"
                        className="text-amber-400 hover:underline"
                      >
                        Amazon
                      </a>
                      {colCommerce.hasEbayTag && (
  <a
                          href={colCommerce.ebayUrl}
                          target="_blank"
                          rel="nofollow sponsored noopener noreferrer"
                          className="text-sky-400 hover:underline"
                        >
                          eBay
                        </a>
                      )}
                    </div>
                    <Link
                      href={`/station/${col.slug}`}
                      className="text-zinc-200 hover:text-amber-400 shrink-0"
                    >
                      Tracklist &rarr;
                    </Link>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        <aside className="space-y-6">
          <div className="rounded-xl border border-zinc-800 bg-zinc-900/40 p-5">
            <h2 className="font-mono text-xs uppercase tracking-wider text-amber-400 font-semibold">
              Vinyl, CDs &amp; Collector Editions
            </h2>
            {(() => {
              const commerce = buildCommerceLinks(`${game.title} soundtrack vinyl`);
              return (
                <>
                  {releasesRes.rows.length > 0 && (
                    <ul className="mt-4 space-y-3">
                      {releasesRes.rows.map((rel) => (
                        <li key={rel.id} className="rounded-lg border border-zinc-800 bg-zinc-950 p-3.5">
                          <div className="text-xs font-mono text-amber-400">{rel.format}</div>
                          <div className="mt-1 text-sm font-medium text-zinc-100">
                            {rel.label || "Official Pressing"} {rel.release_year ? `(${rel.release_year})` : ""}
                          </div>
                          {rel.catalog_number && (
                            <div className="text-xs font-mono text-zinc-500 mt-0.5">Cat: {rel.catalog_number}</div>
                          )}
                          <div className="mt-2.5 flex items-center gap-4">
                            <a
                              href={tagExistingAffiliateUrl(rel.affiliate_url, `${game.title} ${rel.label || "soundtrack"}`)}
                              target="_blank"
                              rel="noopener noreferrer nofollow sponsored"
                              className="inline-block text-xs font-semibold text-amber-400 hover:underline"
                            >
                              Amazon &rarr;
                            </a>
                            <a
                              href={buildDiscogsReleaseUrl(rel.discogs_release_id, `${game.title} ${rel.catalog_number || rel.label || "soundtrack"}`)}
                              target="_blank"
                              rel="noopener noreferrer nofollow sponsored"
                              className="inline-block text-xs font-semibold text-emerald-300 hover:underline"
                            >
                              {rel.discogs_release_id ? "Discogs Release" : "Discogs"} &rarr;
                            </a>
                          </div>
                        </li>
                      ))}
                    </ul>
                  )}
                  <div className="mt-4 pt-4 border-t border-zinc-800/80 space-y-2">
                    <a
                      href={commerce.amazonUrl}
                      target="_blank"
                      rel="noopener noreferrer nofollow sponsored"
                      className="block w-full rounded-lg border border-amber-500/40 bg-amber-500/10 px-3.5 py-2 text-center text-xs font-semibold text-amber-300 hover:bg-amber-500/20 transition-colors"
                    >
                      Search Vinyl &amp; CDs on Amazon &rarr;
                    </a>
                    {commerce.hasEbayTag && (
  <a
                        href={commerce.ebayUrl}
                        target="_blank"
                        rel="noopener noreferrer nofollow sponsored"
                        className="block w-full rounded-lg border border-zinc-700 bg-zinc-950 px-3.5 py-2 text-center text-xs font-semibold text-zinc-200 hover:bg-zinc-800 transition-colors"
                      >
                        Find Out-of-Print Pressings on eBay &rarr;
                      </a>
                    )}
                  </div>
                </>
              );
            })()}
          </div>
        </aside>
      </div>
    </div>
  );
}
