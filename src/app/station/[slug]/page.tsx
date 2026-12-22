import type { Metadata } from "next";
import { notFound } from "next/navigation";
import Link from "next/link";
import { pool } from "@/lib/db";
import { PlaylistExportButtons } from "@/components/PlaylistExportButtons";
import { PlayHartAvenueButton } from "@/components/PlayHartAvenueButton";
import { buildCommerceLinks, buildDiscogsReleaseUrl, tagExistingAffiliateUrl } from "@/lib/monetization";
import { toTaxonomySlug } from "@/lib/taxonomy";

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
  if (!/^[a-z0-9-]+$/.test(slug)) return { robots: { index: false, follow: true }, title: "Not Found" };
  const res = await pool.query(
    `SELECT ac.id, ac.title, ac.frequency_mhz, ac.lore_description, g.title AS game_title, g.release_year,
            (SELECT COUNT(*)::int FROM collection_tracks ct WHERE ct.collection_id = ac.id) AS track_count,
            ARRAY(
              SELECT t.title
              FROM collection_tracks ct
              JOIN tracks t ON t.id = ct.track_id
              WHERE ct.collection_id = ac.id
              ORDER BY ct.track_order ASC, t.id ASC
              LIMIT 3
            ) AS sample_tracks
     FROM audio_collections ac JOIN games g ON g.id = ac.game_id WHERE ac.slug = $1 LIMIT 1`,
    [slug]
  );
  if (res.rows.length === 0) return { robots: { index: false, follow: true }, title: "Station Not Found" };
  const st = res.rows[0];
  const freq = st.frequency_mhz ? ` (${st.frequency_mhz})` : "";
  const yearStr = st.release_year ? ` (${st.release_year})` : "";
  const countStr = st.track_count > 0 ? `All ${st.track_count} Songs` : "Full Tracklist";
  const samples = Array.isArray(st.sample_tracks) && st.sample_tracks.length > 0
    ? ` featuring "${st.sample_tracks.join('", "')}"`
    : "";
  const title = `${st.title}${freq} Full Tracklist & Songs — ${st.game_title}${yearStr}`;
  const description = `${countStr} on ${st.title} in ${st.game_title}${yearStr}${samples} — plus DJ voice credits, audio previews, and Spotify playlist export.`;
  const ogImageUrl = `https://movieradiodb.com/api/og/station/${slug}`;
  return {
    title,
    description,
    robots: { index: true, follow: true },
    alternates: { canonical: `https://movieradiodb.com/station/${slug}` },
    openGraph: {
      title,
      description,
      url: `https://movieradiodb.com/station/${slug}`,
      type: "music.playlist",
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

export default async function StationPage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  if (!/^[a-z0-9-]+$/.test(slug)) {
    notFound();
  }

  const colRes = await pool.query(
    `SELECT
       ac.id, ac.slug, ac.title, ac.collection_type, ac.frequency_mhz,
       ac.genre_tags, ac.in_universe_location, ac.lore_description,
       g.id AS game_id, g.slug AS game_slug, g.title AS game_title, g.release_year, g.developer, g.platforms
     FROM audio_collections ac
     JOIN games g ON g.id = ac.game_id
     WHERE ac.slug = $1
     LIMIT 1`,
    [slug]
  );

  if (colRes.rows.length === 0) {
    notFound();
  }

  const station = colRes.rows[0];

  const [hostsRes, tracksRes, releasesRes, relatedStationsRes] = await Promise.all([
    pool.query(
      `SELECT
         dj.slug AS dj_slug, dj.name AS dj_name,
         va.slug AS voice_actor_slug, va.name AS voice_actor_name,
         ch.role_notes
       FROM collection_hosts ch
       JOIN entities dj ON dj.id = ch.dj_entity_id
       LEFT JOIN entities va ON va.id = ch.voiced_by_entity_id
       WHERE ch.collection_id = $1`,
      [station.id]
    ),
    pool.query(
      `SELECT
         ct.track_order, ct.in_game_context, ct.is_exclusive_to_version,
         t.id AS track_id, t.slug AS track_slug, t.title, t.release_year,
         t.duration_ms, t.sound_chip,
         e.slug AS artist_slug, e.name AS artist_name
       FROM collection_tracks ct
       JOIN tracks t ON t.id = ct.track_id
       LEFT JOIN entities e ON e.id = t.primary_artist_id
       WHERE ct.collection_id = $1
       ORDER BY ct.track_order ASC, t.id ASC`,
      [station.id]
    ),
    pool.query(
      `SELECT id, format, label, catalog_number, release_year, discogs_release_id, affiliate_url
       FROM physical_releases
       WHERE collection_id = $1 OR game_id = $2
       ORDER BY release_year DESC NULLS LAST
       LIMIT 6`,
      [station.id, station.game_id]
    ),
    pool.query(
      `SELECT
         ac.slug, ac.title, ac.frequency_mhz, ac.genre_tags,
         g.title AS game_title, g.release_year,
         (SELECT COUNT(*)::int FROM collection_tracks ct WHERE ct.collection_id = ac.id) AS track_count,
         COALESCE(array_length(ARRAY(
           SELECT unnest(ac.genre_tags) INTERSECT SELECT unnest(COALESCE($2::text[], ARRAY[]::text[]))
         ), 1), 0) AS genre_overlap
       FROM audio_collections ac
       JOIN games g ON g.id = ac.game_id
       WHERE ac.id <> $1
         AND (
           (COALESCE(array_length($2::text[], 1), 0) > 0 AND ac.genre_tags && $2::text[])
           OR ($3::int IS NOT NULL AND g.release_year IS NOT NULL AND ABS(g.release_year - $3::int) <= 5)
         )
       ORDER BY genre_overlap DESC, ABS(COALESCE(g.release_year, 2000) - COALESCE($3::int, 2000)) ASC, track_count DESC
       LIMIT 6`,
      [station.id, Array.isArray(station.genre_tags) ? station.genre_tags : [], station.release_year || null]
    ),
  ]);

  const tracks = tracksRes.rows;
  const tracklistText = tracks
    .map((t) => `${t.artist_name ? `${t.artist_name} - ` : ""}${t.title}`)
    .join("\n");

  const toIsoDuration = (ms: number | null) => {
    if (!ms || ms <= 0) return undefined;
    const totalSec = Math.floor(ms / 1000);
    return `PT${Math.floor(totalSec / 60)}M${totalSec % 60}S`;
  };

  const hostSummary =
    hostsRes.rows.length > 0
      ? hostsRes.rows
          .map((h) => (h.voice_actor_name ? `${h.dj_name} (voiced by ${h.voice_actor_name})` : h.dj_name))
          .join(", ")
      : null;

  const topTrackPreview = tracks
    .slice(0, 6)
    .map((t) => `${t.title}${t.artist_name ? ` by ${t.artist_name}` : ""}`)
    .join(", ");

  const faqEntities = [
    {
      "@type": "Question",
      name: `What songs are on ${station.title} in ${station.game_title}?`,
      acceptedAnswer: {
        "@type": "Answer",
        text: `${station.title} in ${station.game_title} features ${tracks.length} indexed tracks${topTrackPreview ? `, including ${topTrackPreview}` : ""}.`,
      },
    },
    ...(hostSummary
      ? [
          {
            "@type": "Question",
            name: `Who is the DJ and voice actor for ${station.title} in ${station.game_title}?`,
            acceptedAnswer: {
              "@type": "Answer",
              text: `${station.title} is hosted by ${hostSummary}.`,
            },
          },
        ]
      : []),
    ...(station.frequency_mhz
      ? [
          {
            "@type": "Question",
            name: `What radio frequency is ${station.title} on in ${station.game_title}?`,
            acceptedAnswer: {
              "@type": "Answer",
              text: `${station.title} broadcasts on ${station.frequency_mhz}${station.in_universe_location ? ` in ${station.in_universe_location}` : ""}.`,
            },
          },
        ]
      : []),
  ];

  const jsonLd = {
    "@context": "https://schema.org",
    "@graph": [
      {
        "@type": ["MusicPlaylist", "RadioStation", "MusicAlbum"],
        albumReleaseType: "http://schema.org/SoundtrackAlbum",
        "@id": `https://movieradiodb.com/station/${slug}#playlist`,
        url: `https://movieradiodb.com/station/${slug}`,
        name: `${station.title} (${station.game_title})`,
        broadcastFrequency: station.frequency_mhz || undefined,
        description: station.lore_description || `${station.title} tracklist from ${station.game_title}`,
        genre: Array.isArray(station.genre_tags) && station.genre_tags.length > 0 ? station.genre_tags : undefined,
        numTracks: tracks.length,
        isPartOf: {
          "@type": "Movie",
          name: station.game_title,
          url: `https://movieradiodb.com/game/${station.game_slug}`,
        },
        track: tracks.map((t, idx) => ({
          "@type": "MusicRecording",
          position: t.track_order || idx + 1,
          name: t.title,
          url: `https://movieradiodb.com/song/${t.track_slug}`,
          duration: toIsoDuration(t.duration_ms),
          byArtist: {
            "@type": "MusicGroup",
            name: t.artist_name || "Original Score",
            url: t.artist_slug ? `https://movieradiodb.com/artist/${t.artist_slug}` : undefined,
          },
        })),
      },
      {
        "@type": "BreadcrumbList",
        itemListElement: [
          { "@type": "ListItem", position: 1, name: "Archive", item: "https://movieradiodb.com/" },
          { "@type": "ListItem", position: 2, name: station.game_title, item: `https://movieradiodb.com/game/${station.game_slug}` },
          { "@type": "ListItem", position: 3, name: station.title, item: `https://movieradiodb.com/station/${slug}` },
        ],
      },
      {
        "@type": "FAQPage",
        mainEntity: faqEntities,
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
        <Link href={`/game/${station.game_slug}`} className="text-zinc-300 hover:text-amber-400">
          {station.game_title}
        </Link>
        <span>/</span>
        <span className="text-amber-400">{station.title}</span>
      </nav>

      <div className="rounded-2xl border border-zinc-800 bg-zinc-900/50 p-6 sm:p-8">
        <div className="flex flex-wrap items-center gap-3 text-xs font-mono">
          <span className="rounded bg-amber-400/15 px-2.5 py-1 text-amber-400 font-semibold uppercase">
            {station.frequency_mhz || station.collection_type.replace("_", " ")}
          </span>
          <Link href={`/game/${station.game_slug}`} className="text-zinc-400 hover:text-amber-400">
            {station.game_title} ({station.release_year})
          </Link>
          {station.in_universe_location && (
            <span className="text-zinc-500">&bull; {station.in_universe_location}</span>
          )}
        </div>

        <h1 className="mt-3 text-3xl sm:text-4xl font-bold tracking-tight text-zinc-100">
          {station.title}
        </h1>

        {(() => {
          const commerce = buildCommerceLinks(`${station.game_title} ${station.title} soundtrack vinyl cd`);
          return (
            <div className="mt-4 flex flex-wrap items-center gap-2 text-xs font-mono">
              <PlayHartAvenueButton label="▶ Stream Hart Avenue FM While Browsing" />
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

        {hostsRes.rows.length > 0 && (
          <div className="mt-4 flex flex-wrap gap-3 text-sm text-zinc-300">
            {hostsRes.rows.map((h, idx) => (
              <span
                key={idx}
                className="rounded-md border border-zinc-800 bg-zinc-950 px-3 py-1 text-xs"
              >
                <strong className="text-amber-400">DJ:</strong>{" "}
                <Link href={`/dj/${h.dj_slug}`} className="hover:text-amber-300 underline-offset-2 hover:underline">
                  {h.dj_name}
                </Link>
                {h.voice_actor_name && (
                  <>
                    {" "}(Voiced by{" "}
                    <Link href={`/artist/${h.voice_actor_slug}`} className="text-zinc-300 hover:text-amber-300 hover:underline">
                      {h.voice_actor_name}
                    </Link>
                    )
                  </>
                )}
              </span>
            ))}
          </div>
        )}

        {station.lore_description && (
          <p className="mt-4 max-w-3xl text-sm text-zinc-400 leading-relaxed">
            {station.lore_description}
          </p>
        )}

        {((Array.isArray(station.genre_tags) && station.genre_tags.length > 0) ||
          (Array.isArray(station.platforms) && station.platforms.length > 0)) && (
          <div className="mt-4 flex flex-wrap items-center gap-2">
            {Array.isArray(station.genre_tags) &&
              station.genre_tags.map((tag: string) => (
                <Link
                  key={tag}
                  href={`/genre/${toTaxonomySlug(tag)}`}
                  className="rounded-full border border-zinc-800 bg-zinc-950 px-3 py-1 font-mono text-xs text-zinc-300 hover:border-amber-400/50 hover:text-amber-300 transition-colors"
                >
                  #{tag}
                </Link>
              ))}
            {Array.isArray(station.platforms) &&
              station.platforms.map((plat: string) => (
                <Link
                  key={plat}
                  href={`/platform/${toTaxonomySlug(plat)}`}
                  className="rounded border border-zinc-800/80 bg-zinc-900/70 px-2.5 py-1 font-mono text-xs text-zinc-400 hover:border-amber-400/50 hover:text-amber-300 transition-colors"
                >
                  {plat}
                </Link>
              ))}
          </div>
        )}

        <div className="mt-6 pt-6 border-t border-zinc-800/80">
          <PlaylistExportButtons
            stationSlug={station.slug}
            stationTitle={station.title}
            gameTitle={station.game_title}
            trackCount={tracks.length}
            tracklistText={tracklistText}
            tracks={tracks.map((t, idx) => ({
              order: t.track_order || idx + 1,
              title: t.title,
              artist: t.artist_name || "Original Score",
              durationMs: t.duration_ms ?? null,
            }))}
            appleMusicSearchUrl={buildCommerceLinks(`${station.game_title} ${station.title}`).appleMusicUrl}
            officialSpotifyPlaylistId={station.official_spotify_playlist_id}
            spotifyEnabled={Boolean(process.env.SPOTIFY_CLIENT_ID && !process.env.SPOTIFY_CLIENT_ID.startsWith("your_"))}
          />
        </div>
      </div>

      <div className="mt-8 grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2">
          <div className="overflow-x-auto rounded-xl border border-zinc-800 bg-zinc-900/30">
            <table className="w-full text-left text-sm">
              <thead className="border-b border-zinc-800 bg-zinc-900/80 font-mono text-xs uppercase text-zinc-400">
                <tr>
                  <th className="py-3.5 px-4 w-12">#</th>
                  <th className="py-3.5 px-4">Track / Artist</th>
                  <th className="py-3.5 px-4 hidden sm:table-cell">Year</th>
                  <th className="py-3.5 px-4 hidden md:table-cell">Length</th>
                  <th className="py-3.5 px-4 text-right">Listen</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-zinc-800/70">
                {tracks.map((track) => {
                  const query = `${track.artist_name ? `${track.artist_name} ` : ""}${track.title}`;
                  const commerce = buildCommerceLinks(query);
                  return (
                    <tr key={`${track.track_id}-${track.track_order}`} className="hover:bg-zinc-900/60">
                      <td className="py-3.5 px-4 font-mono text-xs text-zinc-500">
                        {track.track_order}
                      </td>
                      <td className="py-3.5 px-4">
                        <Link href={`/song/${track.track_slug}`} className="font-medium text-zinc-100 hover:text-amber-400">
                          {track.title}
                        </Link>
                        <div className="text-xs text-zinc-400">
                          {track.artist_slug ? (
                            <Link href={`/artist/${track.artist_slug}`} className="hover:text-zinc-200 hover:underline">
                              {track.artist_name}
                            </Link>
                          ) : (
                            <span>{track.artist_name || "Original Score"}</span>
                          )}
                          {track.sound_chip ? ` • ${track.sound_chip}` : ""}
                        </div>
                        {track.in_game_context && (
                          <div className="mt-1 text-xs text-amber-400/90">{track.in_game_context}</div>
                        )}
                        {track.is_exclusive_to_version && (
                          <div className="mt-0.5 text-xs text-rose-400">{track.is_exclusive_to_version}</div>
                        )}
                      </td>
                      <td className="py-3.5 px-4 font-mono text-xs text-zinc-400 hidden sm:table-cell">
                        {track.release_year || "—"}
                      </td>
                      <td className="py-3.5 px-4 font-mono text-xs text-zinc-400 hidden md:table-cell">
                        {formatDuration(track.duration_ms)}
                      </td>
                      <td className="py-3.5 px-4 text-right whitespace-nowrap space-x-3 text-xs font-mono">
                        <a
                          href={`https://music.youtube.com/search?q=${encodeURIComponent(query)}`}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-red-400 hover:underline"
                        >
                          YouTube
                        </a>
                        <a
                          href={`https://open.spotify.com/search/${encodeURIComponent(query)}`}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-emerald-400 hover:underline"
                        >
                          Spotify
                        </a>
                        <a
                          href={commerce.appleMusicUrl}
                          target="_blank"
                          rel="nofollow sponsored noopener noreferrer"
                          className="text-pink-400 hover:underline"
                        >
                          Apple
                        </a>
                        <a
                          href={commerce.amazonUrl}
                          target="_blank"
                          rel="nofollow sponsored noopener noreferrer"
                          className="text-amber-400 hover:underline"
                        >
                          Amazon
                        </a>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
          {(() => {
            const tags = Array.isArray(station.genre_tags)
              ? station.genre_tags.map((t: string) => t.toLowerCase())
              : [];
            const titleLower = `${station.title} ${station.game_title}`.toLowerCase();
            const isMatchingVibe =
              tags.some((t: string) =>
                /(synth|wave|disco|electronic|1980|80s|chill|ambient|indie|pop|cyberpunk|out?run|retro|drive)/.test(t)
              ) ||
              /(flash fm|wave 103|night fm|body heat|horizon pulse|paradise|vice city|cyberpunk|drive|blade runner|miami vice)/.test(
                titleLower
              );
            if (!isMatchingVibe) return null;
            return (
              <div className="mt-6 rounded-xl border border-amber-500/30 bg-gradient-to-r from-zinc-900/90 via-zinc-900/70 to-amber-950/20 p-5 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
                <div>
                  <div className="font-mono text-xs uppercase tracking-wider text-amber-400 font-semibold">
                    24/7 Live Companion Stream • Hart Avenue FM
                  </div>
                  <p className="mt-1 text-sm text-zinc-300">
                    Love this vibe? Tune into our 24/7 live coastal synthwave, indie electronic &amp; night-drive broadcast on{" "}
                    <a
                      href="https://hartavenue.tech"
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-amber-300 font-semibold hover:underline"
                    >
                      Hart Avenue FM
                    </a>{" "}
                    or stream hands-free on TuneIn.
                  </p>
                </div>
                <div className="flex flex-wrap items-center gap-2.5 shrink-0 font-mono text-xs">
                  <a
                    href="https://tunein.com/radio/Hart-Avenue-s366077/"
                    target="_blank"
                    rel="noopener noreferrer"
                    className="rounded-lg border border-amber-400/50 bg-amber-400/15 px-3.5 py-2 font-semibold text-amber-300 hover:bg-amber-400/25 transition-colors"
                  >
                    Listen on TuneIn &rarr;
                  </a>
                  <a
                    href="https://hartavenue.tech"
                    target="_blank"
                    rel="noopener noreferrer"
                    className="rounded-lg border border-zinc-700 bg-zinc-950 px-3.5 py-2 font-semibold text-zinc-200 hover:border-amber-400/40 hover:text-amber-300 transition-colors"
                  >
                    Web Tuner &rarr;
                  </a>
                </div>
              </div>
            );
          })()}
        </div>

        <aside className="space-y-6">
          <div className="rounded-xl border border-zinc-800 bg-zinc-900/40 p-5">
            <h2 className="font-mono text-xs uppercase tracking-wider text-amber-400 font-semibold">
              Vinyl, CDs &amp; Collector Editions
            </h2>
            {(() => {
              const commerce = buildCommerceLinks(`${station.game_title} soundtrack vinyl`);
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
                              href={tagExistingAffiliateUrl(rel.affiliate_url, `${station.game_title} ${rel.label || "soundtrack"}`)}
                              target="_blank"
                              rel="noopener noreferrer nofollow sponsored"
                              className="inline-block text-xs font-semibold text-amber-400 hover:underline"
                            >
                              Amazon &rarr;
                            </a>
                            <a
                              href={buildDiscogsReleaseUrl(rel.discogs_release_id, `${station.game_title} ${rel.catalog_number || rel.label || "soundtrack"}`)}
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

      {relatedStationsRes.rows.length > 0 && (
        <section className="mt-10 pt-8 border-t border-zinc-800/80">
          <div className="flex flex-wrap items-center justify-between gap-2 mb-4">
            <div>
              <p className="font-mono text-xs uppercase tracking-wider text-amber-400">
                Cross-Dial Discovery
              </p>
              <h2 className="text-xl font-bold text-zinc-100">
                Similar Stations &amp; Same-Era Soundtracks
              </h2>
            </div>
            <Link href="/tuner" className="font-mono text-xs text-amber-400 hover:underline">
              Scan All Stations in Live FM Tuner &rarr;
            </Link>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {relatedStationsRes.rows.map((rel) => (
              <Link
                key={rel.slug}
                href={`/station/${rel.slug}`}
                className="group rounded-xl border border-zinc-800 bg-zinc-900/40 p-4 hover:border-amber-400/50 hover:bg-zinc-900/70 transition-colors"
              >
                <div className="flex items-center justify-between gap-2 text-xs font-mono">
                  <span className="text-amber-400 font-semibold">
                    {rel.frequency_mhz || "SOUNDTRACK"}
                  </span>
                  <span className="text-zinc-500">{rel.track_count} tracks</span>
                </div>
                <div className="mt-1.5 text-base font-bold text-zinc-100 group-hover:text-amber-300 transition-colors line-clamp-1">
                  {rel.title}
                </div>
                <div className="mt-0.5 text-xs text-zinc-400 line-clamp-1">
                  {rel.game_title} {rel.release_year ? `(${rel.release_year})` : ""}
                </div>
                {Array.isArray(rel.genre_tags) && rel.genre_tags.length > 0 && (
                  <div className="mt-2.5 flex flex-wrap gap-1.5">
                    {rel.genre_tags.slice(0, 3).map((tag: string) => (
                      <span
                        key={tag}
                        className="px-2 py-0.5 rounded bg-zinc-950 border border-zinc-800 text-[11px] font-mono text-zinc-400"
                      >
                        #{tag}
                      </span>
                    ))}
                  </div>
                )}
              </Link>
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
