import type { Metadata } from "next";
import { notFound } from "next/navigation";
import Link from "next/link";
import { pool } from "@/lib/db";
import { CURATED_HUBS, getHubBySlug } from "@/lib/curated-hubs";
import { toTaxonomySlug } from "@/lib/taxonomy";

export const dynamic = "force-dynamic";

export async function generateMetadata({
  params,
}: {
  params: Promise<{ slug: string }>;
}): Promise<Metadata> {
  const { slug } = await params;
  const hub = getHubBySlug(slug);
  if (!hub) {
    return { robots: { index: false, follow: true }, title: "Hub Not Found" };
  }
  return {
    title: `${hub.title} — MovieRadioDB`,
    description: hub.seoDescription,
    robots: { index: true, follow: true },
    alternates: { canonical: `https://movieradiodb.com/hub/${hub.slug}` },
    openGraph: {
      title: hub.title,
      description: hub.seoDescription,
      url: `https://movieradiodb.com/hub/${hub.slug}`,
      type: "website",
    },
  };
}

export default async function CuratedHubPage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  const hub = getHubBySlug(slug);
  if (!hub) {
    notFound();
  }

  const colRes = await pool.query(
    `SELECT
       ac.id, ac.slug, ac.title, ac.collection_type, ac.frequency_mhz, ac.genre_tags,
       g.title AS media_title, g.slug AS media_slug, g.release_year,
       COUNT(ct.id)::int AS track_count
     FROM audio_collections ac
     JOIN games g ON g.id = ac.game_id
     LEFT JOIN collection_tracks ct ON ct.collection_id = ac.id
     WHERE ac.genre_tags && $1::text[]
       AND ($2::int IS NULL OR g.release_year >= $2::int)
       AND ($3::int IS NULL OR g.release_year <= $3::int)
     GROUP BY ac.id, g.title, g.slug, g.release_year
     ORDER BY COUNT(ct.id) DESC, g.release_year DESC NULLS LAST, ac.title ASC
     LIMIT 60`,
    [hub.genreTags, hub.yearMin ?? null, hub.yearMax ?? null]
  );

  const stations = colRes.rows;
  const siblingHubs = CURATED_HUBS.filter((h) => h.slug !== hub.slug).slice(0, 3);

  const jsonLd = {
    "@context": "https://schema.org",
    "@type": "CollectionPage",
    name: hub.title,
    description: hub.seoDescription,
    url: `https://movieradiodb.com/hub/${hub.slug}`,
    numberOfItems: stations.length,
  };

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8">
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd).replace(/</g, "\\u003c") }}
      />

      <nav className="text-xs font-mono text-zinc-500 flex flex-wrap items-center gap-2">
        <Link href="/" className="hover:text-amber-400">ARCHIVE</Link>
        <span>/</span>
        <Link href="/hubs" className="hover:text-amber-400">HUBS</Link>
        <span>/</span>
        <span className="text-amber-400 uppercase">{hub.slug}</span>
      </nav>

      <div className="rounded-2xl border border-zinc-800 bg-zinc-900/50 p-6 sm:p-8 space-y-4">
        <div className="font-mono text-xs uppercase tracking-widest text-amber-400">
          {hub.eyebrow}
        </div>
        <h1 className="text-3xl sm:text-4xl font-extrabold tracking-tight text-zinc-100">
          {hub.title}
        </h1>
        <p className="text-sm sm:text-base text-zinc-300 max-w-3xl leading-relaxed">
          {hub.subtitle}
        </p>

        <div className="pt-2 space-y-2">
          <div className="text-[11px] font-mono uppercase tracking-wider text-zinc-500">
            Linked Genre &amp; Format Taxonomy Hubs
          </div>
          <div className="flex flex-wrap gap-2">
            {hub.genreTags.map((tag) => (
              <Link
                key={tag}
                href={`/genre/${toTaxonomySlug(tag)}`}
                className="rounded-lg border border-amber-500/30 bg-amber-500/10 px-3 py-1.5 text-xs font-mono font-semibold text-amber-300 hover:bg-amber-500/20 transition-colors"
              >
                Genre: {tag} &rarr;
              </Link>
            ))}
            {(hub.platforms || []).map((plat) => (
              <Link
                key={plat}
                href={`/platform/${toTaxonomySlug(plat)}`}
                className="rounded-lg border border-cyan-500/30 bg-cyan-500/10 px-3 py-1.5 text-xs font-mono font-semibold text-cyan-300 hover:bg-cyan-500/20 transition-colors"
              >
                Format: {plat} &rarr;
              </Link>
            ))}
          </div>
        </div>
      </div>

      <section className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-xl font-bold text-zinc-100">
            Curated Stations &amp; Soundtracks ({stations.length})
          </h2>
          <Link
            href="/tuner"
            className="inline-flex items-center gap-1.5 rounded-lg bg-amber-400 px-3.5 py-2 text-xs font-mono font-bold text-zinc-950 hover:bg-amber-300 transition-colors"
          >
            &#9654; Open Full FM Tuner
          </Link>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {stations.map((st) => (
            <div
              key={st.id}
              className="rounded-xl border border-zinc-800 bg-zinc-900/40 p-5 flex flex-col justify-between gap-4 hover:border-amber-400/40 transition-colors"
            >
              <div className="space-y-1.5">
                <div className="flex items-center justify-between gap-2 text-[11px] font-mono text-amber-400">
                  <span>{st.frequency_mhz || st.collection_type || "SOUNDTRACK"}</span>
                  <span className="text-zinc-500">{st.track_count} tracks</span>
                </div>
                <Link
                  href={`/station/${st.slug}`}
                  className="block text-base font-bold text-zinc-100 hover:text-amber-300 transition-colors"
                >
                  {st.title}
                </Link>
                <Link
                  href={`/game/${st.media_slug}`}
                  className="block text-xs text-zinc-400 hover:text-zinc-200"
                >
                  {st.media_title}{st.release_year ? ` (${st.release_year})` : ""}
                </Link>
              </div>

              <div className="pt-3 border-t border-zinc-800/80 flex items-center justify-between gap-2 text-xs font-mono">
                <Link
                  href={`/tuner?station=${encodeURIComponent(st.slug)}`}
                  className="text-amber-400 hover:underline font-semibold"
                >
                  &#9654; Tune Dial
                </Link>
                <Link
                  href={`/station/${st.slug}`}
                  className="text-zinc-400 hover:text-zinc-200"
                >
                  Tracklist &rarr;
                </Link>
              </div>
            </div>
          ))}
        </div>
      </section>

      <section className="pt-6 border-t border-zinc-800/80 space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-bold text-zinc-100">More Era &amp; Mood Hubs</h2>
          <Link href="/hubs" className="text-xs font-mono text-amber-400 hover:underline">
            View All Hubs &rarr;
          </Link>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          {siblingHubs.map((sh) => (
            <Link
              key={sh.slug}
              href={`/hub/${sh.slug}`}
              className="rounded-xl border border-zinc-800 bg-zinc-900/30 p-4 hover:border-amber-400/40 transition-colors"
            >
              <div className="text-[10px] font-mono text-amber-400 uppercase">{sh.eyebrow}</div>
              <div className="mt-1 font-bold text-sm text-zinc-100">{sh.title}</div>
            </Link>
          ))}
        </div>
      </section>
    </div>
  );
}
