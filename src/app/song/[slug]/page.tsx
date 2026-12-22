import type { Metadata } from "next";
import { notFound } from "next/navigation";
import Link from "next/link";
import { pool } from "@/lib/db";
import { buildCommerceLinks } from "@/lib/monetization";
import { CollectorBuyCard } from "@/components/CollectorBuyCard";
import { AlsoHeardInNetwork } from "@/components/AlsoHeardInNetwork";
import { PlayHartAvenueButton } from "@/components/PlayHartAvenueButton";

export const dynamic = "force-dynamic";

function formatDuration(ms: number | null): string {
  if (!ms || ms <= 0) return "--:--";
  const totalSec = Math.floor(ms / 1000);
  const mins = Math.floor(totalSec / 60);
  const secs = totalSec % 60;
  return `${mins}:${secs.toString().padStart(2, "0")}`;
}

export async function generateMetadata({
  params,
}: {
  params: Promise<{ slug: string }>;
}): Promise<Metadata> {
  const { slug } = await params;
  if (!/^[a-z0-9-]+$/.test(slug)) return {
    robots: { index: false, follow: true }, title: "Not Found" };
  const res = await pool.query(
    `SELECT t.title, t.release_year, e.name AS artist_name,
            app.game_slug, app.game_title, app.game_year, app.station_title, app.frequency_mhz
     FROM tracks t
     LEFT JOIN entities e ON e.id = t.primary_artist_id
     LEFT JOIN LATERAL (
       SELECT g.slug AS game_slug, g.title AS game_title, g.release_year AS game_year,
              ac.title AS station_title, ac.frequency_mhz
       FROM collection_tracks ct
       JOIN audio_collections ac ON ac.id = ct.collection_id
       JOIN games g ON g.id = ac.game_id
       WHERE ct.track_id = t.id
       ORDER BY g.release_year DESC NULLS LAST
       LIMIT 1
     ) app ON TRUE
     WHERE t.slug = $1 LIMIT 1`,
    [slug]
  );
  if (res.rows.length === 0) return {
    robots: { index: false, follow: true }, title: "Song Not Found" };
  const tr = res.rows[0];
  const byLine = tr.artist_name ? ` by ${tr.artist_name}` : "";
  const featuredIn = tr.game_title
    ? `${tr.game_title}${tr.game_year ? ` (${tr.game_year})` : ""}`
    : `Movie Soundtracks`;
  const stationBit = tr.station_title
    ? ` on ${tr.station_title}${tr.frequency_mhz ? ` (${tr.frequency_mhz})` : ""}`
    : "";
  const title = `${tr.title}${byLine} — ${featuredIn} Soundtrack & Radio`;
  const description = `Hear ${tr.title}${byLine} featured in ${featuredIn}${stationBit}. Full soundtrack credits, scene context, 30s preview, and Spotify/Apple Music links.`;
  const ogImageUrl = tr.game_slug ? `https://movieradiodb.com/api/og/game/${tr.game_slug}` : `https://movieradiodb.com/icon.png?v=3`;
  return {
    title,
    robots: { index: true, follow: true },
    description,
    alternates: { canonical: `https://movieradiodb.com/song/${slug}` },
    openGraph: {
      title,
      description,
      url: `https://movieradiodb.com/song/${slug}`,
      type: "music.song",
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

export default async function SongPage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  if (!/^[a-z0-9-]+$/.test(slug)) {
    notFound();
  }

  const trackRes = await pool.query(
    `SELECT
       t.id, t.slug, t.title, t.release_year, t.duration_ms, t.isrc, t.sound_chip,
       e.slug AS artist_slug, e.name AS artist_name
     FROM tracks t
     LEFT JOIN entities e ON e.id = t.primary_artist_id
     WHERE t.slug = $1
     LIMIT 1`,
    [slug]
  );

  if (trackRes.rows.length === 0) {
    notFound();
  }

  const track = trackRes.rows[0];

  const appearancesRes = await pool.query(
    `SELECT
       ct.track_order, ct.in_game_context, ct.is_exclusive_to_version,
       ac.id AS collection_id, ac.slug AS station_slug, ac.title AS station_title, ac.frequency_mhz, ac.genre_tags,
       g.slug AS game_slug, g.title AS game_title, g.release_year AS game_year,
       dj.slug AS dj_slug, dj.name AS dj_name
     FROM collection_tracks ct
     JOIN audio_collections ac ON ac.id = ct.collection_id
     JOIN games g ON g.id = ac.game_id
     LEFT JOIN LATERAL (
       SELECT d.slug, d.name
       FROM collection_hosts ch
       JOIN entities d ON d.id = ch.dj_entity_id
       WHERE ch.collection_id = ac.id
       LIMIT 1
     ) dj ON true
     WHERE ct.track_id = $1
     ORDER BY g.release_year DESC, ac.title ASC`,
    [track.id]
  );

  const query = `${track.artist_name ? `${track.artist_name} ` : ""}${track.title}`;
  const isoDuration =
    track.duration_ms && track.duration_ms > 0
      ? `PT${Math.floor(Math.floor(track.duration_ms / 1000) / 60)}M${Math.floor(track.duration_ms / 1000) % 60}S`
      : undefined;

  const appearances = appearancesRes.rows;
  const primaryApp = appearances[0];
  const seedGenres: string[] = Array.isArray(primaryApp?.genre_tags) ? primaryApp.genre_tags : [];
  const seedYear: number | null = primaryApp?.game_year || track.release_year || null;

  const relatedSongsRes = await pool.query(
    `SELECT DISTINCT ON (t.id)
       t.slug, t.title, e.name AS artist_name,
       ac.slug AS station_slug, ac.title AS station_title, ac.frequency_mhz,
       g.title AS game_title, g.release_year AS game_year
     FROM collection_tracks ct
     JOIN tracks t ON t.id = ct.track_id
     LEFT JOIN entities e ON e.id = t.primary_artist_id
     JOIN audio_collections ac ON ac.id = ct.collection_id
     JOIN games g ON g.id = ac.game_id
     WHERE t.id <> $1
       AND (
         ($2::text IS NOT NULL AND e.name = $2::text)
         OR (COALESCE(array_length($3::text[], 1), 0) > 0 AND ac.genre_tags && $3::text[])
         OR ($4::int IS NOT NULL AND g.release_year IS NOT NULL AND ABS(g.release_year - $4::int) <= 5)
       )
     ORDER BY t.id,
       CASE WHEN $2::text IS NOT NULL AND e.name = $2::text THEN 0 ELSE 1 END,
       ABS(COALESCE(g.release_year, 2000) - COALESCE($4::int, 2000)) ASC
     LIMIT 6`,
    [track.id, track.artist_name || null, seedGenres, seedYear]
  );

  const appearanceSummary = appearances
    .map(
      (app) =>
        `${app.station_title}${app.frequency_mhz ? ` (${app.frequency_mhz})` : ""} in ${app.game_title}${app.dj_name ? `, hosted by ${app.dj_name}` : ""}${app.in_game_context ? ` — ${app.in_game_context}` : ""}`
    )
    .join("; ");

  const sceneCues = appearances.filter((a) => a.in_game_context);

  const faqEntities = [
    {
      "@type": "Question",
      name: `What movie is "${track.title}"${track.artist_name ? ` by ${track.artist_name}` : ""} in?`,
      acceptedAnswer: {
        "@type": "Answer",
        text: `"${track.title}"${track.artist_name ? ` by ${track.artist_name}` : ""} is featured on ${appearanceSummary || "movie soundtracks archived on MovieRadioDB"}.`,
      },
    },
    ...(sceneCues.length > 0
      ? [
          {
            "@type": "Question",
            name: `Where does "${track.title}" play in the movie?`,
            acceptedAnswer: {
              "@type": "Answer",
              text: sceneCues
                .map((s) => `In ${s.game_title} (${s.station_title}): ${s.in_game_context}.`)
                .join(" "),
            },
          },
        ]
      : []),
  ];

  const jsonLd = {
    "@context": "https://schema.org",
    "@graph": [
      {
        "@type": "MusicRecording",
        "@id": `https://movieradiodb.com/song/${slug}#recording`,
        url: `https://movieradiodb.com/song/${slug}`,
        name: track.title,
        datePublished: track.release_year ? String(track.release_year) : undefined,
        duration: isoDuration,
        isrcCode: track.isrc || undefined,
        byArtist: {
          "@type": "MusicGroup",
          name: track.artist_name || "Original Score",
          url: track.artist_slug ? `https://movieradiodb.com/artist/${track.artist_slug}` : undefined,
        },
        inPlaylist: appearances.map((app) => ({
          "@type": "MusicPlaylist",
          name: `${app.station_title} (${app.game_title})`,
          url: `https://movieradiodb.com/station/${app.station_slug}`,
        })),
      },
      {
        "@type": "BreadcrumbList",
        itemListElement: primaryApp
          ? [
              { "@type": "ListItem", position: 1, name: "Archive", item: "https://movieradiodb.com/" },
              { "@type": "ListItem", position: 2, name: primaryApp.game_title, item: `https://movieradiodb.com/game/${primaryApp.game_slug}` },
              { "@type": "ListItem", position: 3, name: primaryApp.station_title, item: `https://movieradiodb.com/station/${primaryApp.station_slug}` },
              { "@type": "ListItem", position: 4, name: track.title, item: `https://movieradiodb.com/song/${slug}` },
            ]
          : [
              { "@type": "ListItem", position: 1, name: "Archive", item: "https://movieradiodb.com/" },
              { "@type": "ListItem", position: 2, name: track.title, item: `https://movieradiodb.com/song/${slug}` },
            ],
      },
      {
        "@type": "FAQPage",
        mainEntity: faqEntities,
      },
    ],
  };

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd).replace(/</g, "\\u003c") }}
      />
      <nav className="text-xs font-mono text-zinc-500 mb-6 flex items-center gap-2">
        <Link href="/" className="hover:text-amber-400">ARCHIVE</Link>
        <span>/</span>
        <span>SONG</span>
        <span>/</span>
        <span className="text-amber-400">{track.title}</span>
      </nav>

      <div className="rounded-2xl border border-zinc-800 bg-zinc-900/50 p-6 sm:p-8">
        <div className="flex flex-wrap items-center gap-3 text-xs font-mono text-zinc-400">
          {track.release_year && (
            <span className="rounded bg-amber-400/15 px-2.5 py-1 text-amber-400 font-semibold">
              {track.release_year}
            </span>
          )}
          <span>Length: {formatDuration(track.duration_ms)}</span>
          {track.isrc && <span>&bull; ISRC: {track.isrc}</span>}
          {track.sound_chip && <span>&bull; {track.sound_chip}</span>}
        </div>

        <h1 className="mt-3 text-3xl sm:text-4xl font-bold tracking-tight text-zinc-100">
          {track.title}
        </h1>

        <p className="mt-2 text-lg text-zinc-300">
          by{" "}
          {track.artist_slug ? (
            <Link href={`/artist/${track.artist_slug}`} className="text-amber-400 hover:underline font-medium">
              {track.artist_name}
            </Link>
          ) : (
            <span>{track.artist_name || "Original Score"}</span>
          )}
        </p>

        {primaryApp && (
          <div className="mt-5 rounded-xl border border-amber-500/25 bg-zinc-950/90 p-4 sm:p-5">
            <div className="font-mono text-[11px] uppercase tracking-wider text-amber-400 font-semibold">
              Where You Heard It In-Film
            </div>
            <p className="mt-1.5 text-sm text-zinc-200 leading-relaxed">
              Featured on{" "}
              <Link href={`/station/${primaryApp.station_slug}`} className="font-semibold text-amber-300 hover:underline">
                {primaryApp.station_title}
              </Link>
              {primaryApp.frequency_mhz ? ` (${primaryApp.frequency_mhz})` : ""} in{" "}
              <Link href={`/game/${primaryApp.game_slug}`} className="font-semibold text-zinc-100 hover:underline">
                {primaryApp.game_title} ({primaryApp.game_year})
              </Link>
              {primaryApp.dj_name && (
                <>
                  {", hosted by "}
                  <Link href={`/dj/${primaryApp.dj_slug}`} className="text-amber-300 hover:underline">
                    {primaryApp.dj_name}
                  </Link>
                </>
              )}
              {appearances.length > 1
                ? `, plus ${appearances.length - 1} other movie appearance${appearances.length > 2 ? "s" : ""}.`
                : "."}
            </p>
            {primaryApp.in_game_context && (
              <p className="mt-1.5 text-xs text-zinc-400">
                <strong className="text-zinc-300">Scene / Broadcast Context:</strong> {primaryApp.in_game_context}
              </p>
            )}
            <div className="mt-3.5 pt-3 border-t border-zinc-800/80 flex flex-wrap items-center gap-2.5">
              <Link
                href={`/tuner?station=${encodeURIComponent(primaryApp.station_slug)}`}
                className="inline-flex items-center gap-1.5 rounded-lg bg-amber-400 px-3.5 py-2 text-xs font-mono font-bold text-zinc-950 hover:bg-amber-300 transition-colors"
              >
                <span>&#9654; Tune {primaryApp.station_title} on FM Dial</span>
              </Link>
              <Link
                href={`/station/${primaryApp.station_slug}`}
                className="inline-flex items-center gap-1.5 rounded-lg border border-amber-400/40 bg-amber-400/10 px-3 py-2 text-xs font-mono font-semibold text-amber-300 hover:bg-amber-400/20 transition-colors"
              >
                <span>Full Station Tracklist &rarr;</span>
              </Link>
              <PlayHartAvenueButton label="&#9654; Stream Live 24/7 Radio" className="py-2 px-3 rounded-lg" />
            </div>
          </div>
        )}

        <div className="mt-6 flex flex-wrap gap-3">
          <a
            href={`https://gameradiodb.com/?q=${encodeURIComponent(track.title)}`}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-2 rounded-lg border border-cyan-500/40 bg-cyan-500/10 px-4 py-2.5 text-sm font-semibold text-cyan-300 hover:bg-cyan-500/20 transition-colors"
          >
            Search on GameRadioDB &#8599;
          </a>
          <a
            href={`https://music.youtube.com/search?q=${encodeURIComponent(query)}`}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-2 rounded-lg bg-red-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-red-500 transition-colors"
          >
            Listen on YouTube Music
          </a>
          <a
            href={`https://open.spotify.com/search/${encodeURIComponent(query)}`}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-2 rounded-lg border border-zinc-700 bg-zinc-900 px-4 py-2.5 text-sm font-semibold text-emerald-400 hover:bg-zinc-800 transition-colors"
          >
            Search on Spotify
          </a>
          <a
            href={buildCommerceLinks(query).amazonUrl}
            target="_blank"
            rel="noopener noreferrer nofollow sponsored"
            className="inline-flex items-center gap-2 rounded-lg border border-amber-500/40 bg-amber-500/10 px-4 py-2.5 text-sm font-semibold text-amber-300 hover:bg-amber-500/20 transition-colors"
          >
            Buy MP3 / Vinyl on Amazon &rarr;
          </a>
          <a
            href={buildCommerceLinks(query).discogsUrl}
            target="_blank"
            rel="noopener noreferrer nofollow sponsored"
            className="inline-flex items-center gap-2 rounded-lg border border-emerald-500/40 bg-emerald-500/10 px-4 py-2.5 text-sm font-semibold text-emerald-300 hover:bg-emerald-500/20 transition-colors"
          >
            Find Vinyl / CD on Discogs &rarr;
          </a>
        </div>
      </div>

      <AlsoHeardInNetwork type="song" slug={track.slug} title={track.title} artist={track.artist_name} isrc={track.isrc} />

      <div className="mt-8">
        <CollectorBuyCard
          title={`Own "${track.title}" & Related Soundtracks`}
          subtitle={
            primaryApp
              ? `Featured on ${primaryApp.station_title} in ${primaryApp.game_title} (${primaryApp.game_year}). Compare vinyl pressings, CD box sets, and digital editions.`
              : "Compare physical vinyl pressings, CD editions, and digital downloads."
          }
          searchQuery={primaryApp ? `${primaryApp.game_title} soundtrack vinyl` : `${query} vinyl`}
          gameQuery={primaryApp ? primaryApp.game_title : undefined}
          compact
        />
      </div>

      <section className="mt-8">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold text-zinc-100">
            Featured in Movies ({appearances.length})
          </h2>
          <Link href="/moments" className="font-mono text-xs text-amber-400 hover:underline">
            Browse All Movie Scene Cues &rarr;
          </Link>
        </div>
        <div className="space-y-3">
          {appearances.map((app, idx) => (
            <div key={idx} className="rounded-xl border border-zinc-800 bg-zinc-900/40 p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div>
                <div className="text-xs font-mono text-amber-400">
                  {app.frequency_mhz || "SOUNDTRACK"} &bull; TRACK #{app.track_order}
                  {app.dj_name ? ` • DJ: ${app.dj_name}` : ""}
                </div>
                <Link href={`/station/${app.station_slug}`} className="mt-1 block text-lg font-bold text-zinc-100 hover:text-amber-300">
                  {app.station_title}
                </Link>
                <Link href={`/game/${app.game_slug}`} className="text-sm text-zinc-400 hover:text-zinc-200">
                  {app.game_title} ({app.game_year})
                </Link>
                {app.in_game_context && (
                  <p className="mt-1.5 text-xs text-amber-400/90">{app.in_game_context}</p>
                )}
              </div>
              <Link
                href={`/station/${app.station_slug}`}
                className="font-mono text-xs text-amber-400 hover:underline shrink-0"
              >
                Full Station Tracklist &rarr;
              </Link>
            </div>
          ))}
        </div>
      </section>

      {relatedSongsRes.rows.length > 0 && (
        <section className="mt-8 pt-8 border-t border-zinc-800/80">
          <div className="flex flex-wrap items-center justify-between gap-2 mb-4">
            <div>
              <p className="font-mono text-xs uppercase tracking-wider text-amber-400">
                Same-Era &amp; Genre Rotation
              </p>
              <h2 className="text-lg font-semibold text-zinc-100">
                More Tracks Heard Across Similar Movies Stations
              </h2>
            </div>
            <Link href="/tuner" className="font-mono text-xs text-amber-400 hover:underline">
              Launch Interactive FM Tuner &rarr;
            </Link>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3.5">
            {relatedSongsRes.rows.map((rel) => (
              <div
                key={rel.slug}
                className="rounded-xl border border-zinc-800 bg-zinc-900/40 p-4 flex flex-col justify-between gap-3 hover:border-amber-400/40 transition-colors"
              >
                <div>
                  <Link
                    href={`/song/${rel.slug}`}
                    className="font-semibold text-sm text-zinc-100 hover:text-amber-300 transition-colors line-clamp-1"
                  >
                    {rel.title}
                  </Link>
                  <div className="text-xs text-zinc-400 truncate mt-0.5">
                    {rel.artist_name || "Original Score"}
                  </div>
                </div>
                <div className="pt-2 border-t border-zinc-800/70 text-[11px] font-mono text-zinc-400 flex items-center justify-between gap-2">
                  <Link href={`/station/${rel.station_slug}`} className="text-amber-400 hover:underline truncate">
                    {rel.station_title}
                  </Link>
                  <span className="text-zinc-500 shrink-0">
                    {rel.game_title}{rel.game_year ? ` (${rel.game_year})` : ""}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
