import type { Metadata } from "next";
import { pool } from "@/lib/db";
import { AudioPassportClient, type PassportCollection } from "@/components/AudioPassportClient";

export const dynamic = "force-dynamic";

export async function generateMetadata({
  searchParams,
}: {
  searchParams: Promise<{ name?: string; picks?: string }>;
}): Promise<Metadata> {
  const resolvedParams = await searchParams;
  const rawName = typeof resolvedParams?.name === "string" ? resolvedParams.name.trim().slice(0, 28) : "";
  const rawPicks = typeof resolvedParams?.picks === "string" ? resolvedParams.picks.trim() : "";

  const ogParams = new URLSearchParams();
  if (rawName) ogParams.set("name", rawName);
  if (rawPicks) ogParams.set("picks", rawPicks);

  const ogQuery = ogParams.toString();
  const ogImageUrl = ogQuery
    ? `https://movieradiodb.com/api/og/passport?${ogQuery}`
    : "https://movieradiodb.com/api/og/passport";

  const pageTitle = rawName
    ? `${rawName}'s Cinema Audio Passport — Top Movie Stations & OSTs`
    : "Cinema Audio Passport — Shareable Movie Soundtrack & Radio Card";

  const description = rawName
    ? `Check out ${rawName}'s top movie radio dials and original soundtracks on MovieRadioDB, or mint your own 1200x630 Cinema Audio Passport.`
    : "Build and download your shareable 1200x630 Cinema Audio Passport card featuring your top 5 movie radio stations, original soundtracks, and chiptune scores.";

  return {
    title: pageTitle,
    description,
    openGraph: {
      title: pageTitle,
      description,
      url: ogQuery ? `https://movieradiodb.com/passport?${ogQuery}` : "https://movieradiodb.com/passport",
      siteName: "MovieRadioDB",
      type: "website",
      images: [
        {
          url: ogImageUrl,
          width: 1200,
          height: 630,
          alt: pageTitle,
        },
      ],
    },
    twitter: {
      card: "summary_large_image",
      title: pageTitle,
      description,
      images: [ogImageUrl],
    },
  };
}

export default async function AudioPassportPage({
  searchParams,
}: {
  searchParams: Promise<{ name?: string; picks?: string }>;
}) {
  const resolvedParams = await searchParams;
  const initialName = typeof resolvedParams?.name === "string" ? resolvedParams.name.slice(0, 28) : "PLAYER ONE";
  const initialSlugs =
    typeof resolvedParams?.picks === "string"
      ? resolvedParams.picks
          .split(",")
          .map((s) => s.trim())
          .filter(Boolean)
          .slice(0, 5)
      : [];

  const res = await pool.query(`
    SELECT
      ac.id,
      ac.slug,
      ac.title,
      ac.collection_type,
      ac.frequency_mhz,
      ac.genre_tags,
      g.title AS game_title,
      g.slug AS game_slug,
      g.release_year,
      COUNT(ct.track_id)::int AS track_count
    FROM audio_collections ac
    JOIN games g ON g.id = ac.game_id
    LEFT JOIN collection_tracks ct ON ct.collection_id = ac.id
    GROUP BY ac.id, g.id
    HAVING COUNT(ct.track_id) > 0
    ORDER BY g.release_year DESC NULLS LAST, ac.title ASC;
  `);

  const collections: PassportCollection[] = res.rows.map((row) => ({
    id: row.id,
    slug: row.slug,
    title: row.title,
    collectionType: row.collection_type,
    frequencyMhz: row.frequency_mhz || null,
    gameTitle: row.game_title,
    gameSlug: row.game_slug,
    releaseYear: row.release_year || null,
    genreTags: Array.isArray(row.genre_tags) ? row.genre_tags : [],
    trackCount: row.track_count || 0,
  }));

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-6">
      <div className="space-y-2">
        <p className="font-mono text-xs uppercase tracking-widest text-amber-400">
          Community Audio Profile
        </p>
        <h1 className="text-3xl sm:text-4xl font-extrabold tracking-tight text-zinc-100">
          Cinema Audio Passport Generator
        </h1>
        <p className="text-zinc-400 max-w-3xl text-sm sm:text-base">
          Pick your top 5 movie radio dials, OSTs, or chiptune scores to decode your broadcast archetype. Paste your share link into Discord, Reddit, or X to unfurl your live 1200×630 card automatically.
        </p>
      </div>

      <div className="rounded-xl border border-amber-500/30 bg-zinc-900/70 p-4 sm:p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="space-y-1">
          <div className="font-mono text-xs uppercase tracking-wider text-amber-400">
            Support Independent Game Music Archiving
          </div>
          <p className="text-sm text-zinc-300">
            Unlock <strong className="text-zinc-100">Passport Pro</strong> ($19/yr or one-time tip) to support new station indexing, bulk franchise playlist exports, and custom collector themes.
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2.5 shrink-0">
          <a
            href={process.env.NEXT_PUBLIC_STRIPE_SUPPORTER_URL || process.env.NEXT_PUBLIC_KOFI_URL || "/browser"}
            target={process.env.NEXT_PUBLIC_STRIPE_SUPPORTER_URL || process.env.NEXT_PUBLIC_KOFI_URL ? "_blank" : undefined}
            rel={process.env.NEXT_PUBLIC_STRIPE_SUPPORTER_URL || process.env.NEXT_PUBLIC_KOFI_URL ? "noopener noreferrer sponsored" : undefined}
            className="rounded-lg bg-amber-400 hover:bg-amber-300 px-4 py-2 text-xs font-bold text-zinc-950 transition-colors"
          >
            {process.env.NEXT_PUBLIC_STRIPE_SUPPORTER_URL || process.env.NEXT_PUBLIC_KOFI_URL ? "Get Passport Pro →" : "Try Hart Avenue Browser →"}
          </a>
        </div>
      </div>

      <AudioPassportClient
        collections={collections}
        initialName={initialName}
        initialSlugs={initialSlugs}
      />
    </div>
  );
}
