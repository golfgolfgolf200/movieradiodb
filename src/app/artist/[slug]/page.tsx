import type { Metadata } from "next";
import { notFound } from "next/navigation";
import Link from "next/link";
import { pool } from "@/lib/db";
import { buildCommerceLinks } from "@/lib/monetization";
import { AlsoHeardInNetwork } from "@/components/AlsoHeardInNetwork";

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
    "SELECT name, bio FROM entities WHERE slug = $1 AND entity_type != 'fictional_dj' LIMIT 1",
    [slug]
  );
  if (res.rows.length === 0) return {
    robots: { index: false, follow: true }, title: "Artist Not Found" };
  const ent = res.rows[0];
  const title = `${ent.name} — Movie Soundtracks & Radio Appearances`;
  const description = ent.bio || `Every movie radio station, soundtrack, and voice role featuring ${ent.name}.`;
  return {
    title,
    robots: { index: true, follow: true },
    description,
    alternates: { canonical: `https://movieradiodb.com/artist/${slug}` },
    openGraph: { title, description, url: `https://movieradiodb.com/artist/${slug}`, type: "profile" },
  };
}

export default async function ArtistPage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  if (!/^[a-z0-9-]+$/.test(slug)) {
    notFound();
  }

  const entityRes = await pool.query(
    `SELECT id, slug, name, entity_type, bio
     FROM entities
     WHERE slug = $1 AND entity_type != 'fictional_dj'
     LIMIT 1`,
    [slug]
  );

  if (entityRes.rows.length === 0) {
    notFound();
  }

  const entity = entityRes.rows[0];

  const [tracksRes, voicedRes] = await Promise.all([
    pool.query(
      `SELECT
         t.id AS track_id, t.slug AS track_slug, t.title AS track_title, t.release_year,
         ac.slug AS station_slug, ac.title AS station_title, ac.frequency_mhz,
         g.slug AS game_slug, g.title AS game_title
       FROM tracks t
       JOIN collection_tracks ct ON ct.track_id = t.id
       JOIN audio_collections ac ON ac.id = ct.collection_id
       JOIN games g ON g.id = ac.game_id
       WHERE t.primary_artist_id = $1
       ORDER BY g.release_year DESC, ac.title ASC, ct.track_order ASC`,
      [entity.id]
    ),
    pool.query(
      `SELECT
         dj.slug AS dj_slug, dj.name AS dj_name,
         ac.slug AS station_slug, ac.title AS station_title,
         g.slug AS game_slug, g.title AS game_title
       FROM collection_hosts ch
       JOIN entities dj ON dj.id = ch.dj_entity_id
       JOIN audio_collections ac ON ac.id = ch.collection_id
       JOIN games g ON g.id = ac.game_id
       WHERE ch.voiced_by_entity_id = $1
       ORDER BY g.release_year DESC`,
      [entity.id]
    ),
  ]);

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
      <nav className="text-xs font-mono text-zinc-500 mb-6 flex items-center gap-2">
        <Link href="/" className="hover:text-amber-400">ARCHIVE</Link>
        <span>/</span>
        <span className="uppercase">{entity.entity_type.replace("_", " ")}</span>
        <span>/</span>
        <span className="text-amber-400">{entity.name}</span>
      </nav>

      <div className="rounded-2xl border border-zinc-800 bg-zinc-900/50 p-6 sm:p-8">
        <span className="rounded bg-amber-400/15 px-2.5 py-1 font-mono text-xs font-semibold uppercase text-amber-400">
          {entity.entity_type.replace("_", " ")}
        </span>
        <h1 className="mt-3 text-3xl sm:text-4xl font-bold tracking-tight text-zinc-100">
          {entity.name} — Movie Soundtrack &amp; Radio Appearances
        </h1>
        {entity.bio && (
          <p className="mt-4 text-sm text-zinc-400 leading-relaxed">{entity.bio}</p>
        )}
      </div>

      {(() => {
        const discogLinks = buildCommerceLinks(`${entity.name} soundtrack vinyl`);
        const streamLinks = buildCommerceLinks(entity.name);
        return (
          <div className="mt-6 mb-8 flex flex-wrap gap-3">
            <a
              href={`https://gameradiodb.com/?q=${encodeURIComponent(entity.name)}`}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-2 rounded-lg border border-cyan-500/40 bg-cyan-500/10 px-4 py-2 text-xs font-semibold text-cyan-300 hover:bg-cyan-500/20 transition-colors"
            >
              Search {entity.name} on GameRadioDB &#8599;
            </a>
            <a
              href={streamLinks.appleMusicUrl}
              target="_blank"
              rel="noopener noreferrer nofollow sponsored"
              className="inline-flex items-center gap-2 rounded-lg border border-rose-500/40 bg-rose-500/10 px-4 py-2 text-xs font-semibold text-rose-300 hover:bg-rose-500/20 transition-colors"
            >
              Listen on Apple Music &rarr;
            </a>
            <a
              href={discogLinks.amazonUrl}
              target="_blank"
              rel="noopener noreferrer nofollow sponsored"
              className="inline-flex items-center gap-2 rounded-lg border border-amber-500/40 bg-amber-500/10 px-4 py-2 text-xs font-semibold text-amber-300 hover:bg-amber-500/20 transition-colors"
            >
              Shop {entity.name} Vinyl &amp; CDs on Amazon &rarr;
            </a>
            {discogLinks.hasEbayTag && (
  <a
                href={discogLinks.ebayUrl}
                target="_blank"
                rel="noopener noreferrer nofollow sponsored"
                className="inline-flex items-center gap-2 rounded-lg border border-zinc-700 bg-zinc-900 px-4 py-2 text-xs font-semibold text-zinc-200 hover:bg-zinc-800 transition-colors"
              >
                Find Rare Pressings on eBay &rarr;
              </a>
            )}
          </div>
        );
      })()}

      {tracksRes.rows.length > 0 && (
        <section className="mt-8">
          <h2 className="text-lg font-semibold text-zinc-100 mb-4">
            Featured Tracks in Movies ({tracksRes.rows.length})
          </h2>
          <div className="overflow-x-auto rounded-xl border border-zinc-800 bg-zinc-900/30">
            <table className="w-full text-left text-sm">
              <thead className="border-b border-zinc-800 bg-zinc-900/80 font-mono text-xs uppercase text-zinc-400">
                <tr>
                  <th className="py-3 px-4">Song</th>
                  <th className="py-3 px-4">Station / OST</th>
                  <th className="py-3 px-4">Movie</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-zinc-800/70">
                {tracksRes.rows.map((row, idx) => (
                  <tr key={`${row.track_id}-${idx}`} className="hover:bg-zinc-900/60">
                    <td className="py-3 px-4 font-medium">
                      <Link href={`/song/${row.track_slug}`} className="text-zinc-100 hover:text-amber-400">
                        {row.track_title}
                      </Link>
                    </td>
                    <td className="py-3 px-4">
                      <Link href={`/station/${row.station_slug}`} className="text-amber-400 hover:underline">
                        {row.station_title}
                      </Link>
                    </td>
                    <td className="py-3 px-4">
                      <Link href={`/game/${row.game_slug}`} className="text-zinc-400 hover:text-zinc-200">
                        {row.game_title}
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}

      <AlsoHeardInNetwork type="artist" slug={entity.slug} title={entity.name} artist={entity.name} />

      {voicedRes.rows.length > 0 && (
        <section className="mt-8">
          <h2 className="text-lg font-semibold text-zinc-100 mb-4">
            Voice Acting &amp; Radio Host Roles
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {voicedRes.rows.map((v, idx) => (
              <div key={idx} className="rounded-xl border border-zinc-800 bg-zinc-900/40 p-5">
                <div className="text-xs font-mono text-amber-400">FICTIONAL DJ</div>
                <Link href={`/dj/${v.dj_slug}`} className="mt-1 block text-lg font-bold text-zinc-100 hover:text-amber-300">
                  {v.dj_name}
                </Link>
                <p className="mt-2 text-xs text-zinc-400">
                  Host on{" "}
                  <Link href={`/station/${v.station_slug}`} className="text-amber-400 hover:underline">
                    {v.station_title}
                  </Link>{" "}
                  in{" "}
                  <Link href={`/game/${v.game_slug}`} className="text-zinc-300 hover:underline">
                    {v.game_title}
                  </Link>
                </p>
              </div>
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
