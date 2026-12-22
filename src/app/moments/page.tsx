import type { Metadata } from "next";
import { pool } from "@/lib/db";
import { buildCommerceLinks } from "@/lib/monetization";
import { MomentsExplorerClient, type GameMomentItem } from "@/components/MomentsExplorerClient";

export const dynamic = "force-dynamic";

export const metadata: Metadata = {
  title: "Heard It In-Game — Movie Scene, Mission & Boss Fight Song Finder",
  description:
    "Find the exact song that plays during iconic movie scenes, missions, boss fights, and radio cues across Control, GTA, Fallout, Cyberpunk 2077, Halo, The Witcher 3, and more.",
};

export default async function GameMomentsPage() {
  const res = await pool.query(`
    SELECT
      ct.collection_id,
      ct.track_id,
      ct.track_order,
      ct.in_game_context,
      t.slug AS track_slug,
      t.title AS track_title,
      t.spotify_track_id,
      e.name AS artist_name,
      e.slug AS artist_slug,
      ac.slug AS collection_slug,
      ac.title AS collection_title,
      ac.collection_type,
      ac.frequency_mhz,
      g.slug AS game_slug,
      g.title AS game_title,
      g.release_year
    FROM collection_tracks ct
    JOIN tracks t ON t.id = ct.track_id
    LEFT JOIN entities e ON e.id = t.primary_artist_id
    JOIN audio_collections ac ON ac.id = ct.collection_id
    JOIN games g ON g.id = ac.game_id
    WHERE ct.in_game_context IS NOT NULL
      AND TRIM(ct.in_game_context) <> ''
    ORDER BY g.release_year DESC NULLS LAST, g.title ASC, ct.track_order ASC;
  `);

  const moments: GameMomentItem[] = res.rows.map((row) => {
    const artistName = row.artist_name || "Unknown Artist";
    const commerce = buildCommerceLinks(`${artistName} ${row.track_title}`);
    return {
      id: `${row.collection_id}-${row.track_id}-${row.track_order}`,
      trackSlug: row.track_slug,
      trackTitle: row.track_title,
      artistName,
      artistSlug: row.artist_slug || null,
      inGameContext: row.in_game_context,
      collectionSlug: row.collection_slug,
      collectionTitle: row.collection_title,
      collectionType: row.collection_type,
      frequencyMhz: row.frequency_mhz || null,
      gameSlug: row.game_slug,
      gameTitle: row.game_title,
      releaseYear: row.release_year || null,
      spotifyTrackId: row.spotify_track_id || null,
      appleMusicUrl: commerce.appleMusicUrl,
    };
  });

  const jsonLd = {
    "@context": "https://schema.org",
    "@type": "ItemList",
    name: "Iconic Movie Soundtrack & Radio Scene Moments",
    numberOfItems: moments.length,
    itemListElement: moments.slice(0, 50).map((m, idx) => ({
      "@type": "ListItem",
      position: idx + 1,
      name: `${m.trackTitle} by ${m.artistName} — ${m.inGameContext} (${m.gameTitle})`,
      url: `https://movieradiodb.com/song/${m.trackSlug}`,
    })),
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-6">
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }}
      />

      <div className="space-y-2">
        <p className="font-mono text-xs uppercase tracking-widest text-amber-400">
          Scene &amp; Mission Cue Index
        </p>
        <h1 className="text-3xl sm:text-4xl font-extrabold tracking-tight text-zinc-100">
          Heard It In-Game: Scene &amp; Boss Fight Song Finder
        </h1>
        <p className="text-zinc-400 max-w-3xl text-sm sm:text-base">
          Identify the exact track behind unforgettable movie moments—from Ahti&apos;s Walkman in Control&apos;s Ashtray Maze to opening-scene radio cues in Vice City, Cyberpunk 2077, Halo, and Fallout.
        </p>
      </div>

            <section className="rounded-xl border border-zinc-800 bg-zinc-900/60 p-6 space-y-3 text-sm text-zinc-400 leading-relaxed">
        <h2 className="text-base font-semibold text-zinc-100">Why Needle-Drop Moments Define Iconic Gameplay</h2>
        <p>
          A well-timed needle drop turns an interactive sequence into a permanent gaming memory. When a scripted mission trigger, boss phase transition, or late-night highway drive synchronizes with a specific track, the music becomes inseparable from the mechanics on screen.
        </p>
        <p>
          Use the filterable scene index below to search over 3,500 verified mission cues, opening credits, end-title themes, and radio broadcasts by game title, artist, or in-game event.
        </p>
      </section>

      <MomentsExplorerClient moments={moments} />
    </div>
  );
}
