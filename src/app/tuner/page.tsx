import { EmbedTunerCard } from "@/components/EmbedTunerCard";
import { HartAvenueYouTubeShowcase } from "@/components/HartAvenueYouTubeShowcase";
import type { Metadata } from "next";
import { pool } from "@/lib/db";
import { buildCommerceLinks } from "@/lib/monetization";
import { RadioTunerClient, type TunerStation } from "@/components/RadioTunerClient";

export const dynamic = "force-dynamic";

export const metadata: Metadata = {
  title: "Interactive Movie FM Radio Tuner — Live Dial Simulator",
  description:
    "Tune through iconic movie FM radio stations and film soundtracks across Tarantino, 1980s neon, cult cinema, and sci-fi classics with 30-second song previews and Spotify/Apple Music links.",
};

function parseDialFrequency(freq: string | null, fallbackIndex: number): { label: string; numeric: number } {
  if (freq) {
    const match = freq.match(/(\d{2,3}(?:\.\d+)?)/);
    if (match) {
      const val = parseFloat(match[1]);
      if (val >= 87.5 && val <= 108.0) {
        return { label: freq, numeric: val };
      }
    }
  }
  const synthetic = Number((88.5 + ((fallbackIndex * 1.7) % 19.0)).toFixed(1));
  return { label: freq || `${synthetic} FM`, numeric: synthetic };
}

export default async function RadioTunerPage() {
  const stationsRes = await pool.query(`
    SELECT
      ac.id,
      ac.slug,
      ac.title,
      ac.frequency_mhz,
      ac.genre_tags,
      ac.in_universe_location,
      ac.lore_description,
      g.title AS game_title,
      g.slug AS game_slug,
      g.release_year,
      dj.name AS dj_name,
      dj.slug AS dj_slug,
      va.name AS va_name
    FROM audio_collections ac
    JOIN games g ON g.id = ac.game_id
    LEFT JOIN collection_hosts ch ON ch.collection_id = ac.id
    LEFT JOIN entities dj ON dj.id = ch.dj_entity_id
    LEFT JOIN entities va ON va.id = ch.voiced_by_entity_id
    WHERE ac.collection_type = 'radio_station'
    ORDER BY g.release_year DESC NULLS LAST, ac.title ASC;
  `);

  const stationIds = stationsRes.rows.map((r) => r.id);
  const tracksByCollection = new Map<number, TunerStation["tracks"]>();

  if (stationIds.length > 0) {
    const tracksRes = await pool.query(
      `
      SELECT
        ct.collection_id,
        ct.track_order,
        ct.in_game_context,
        t.id,
        t.slug,
        t.title,
        t.spotify_track_id,
        t.apple_music_track_id,
        e.name AS artist_name,
        e.slug AS artist_slug
      FROM collection_tracks ct
      JOIN tracks t ON t.id = ct.track_id
      LEFT JOIN entities e ON e.id = t.primary_artist_id
      WHERE ct.collection_id = ANY($1::int[])
      ORDER BY ct.collection_id ASC, ct.track_order ASC;
      `,
      [stationIds]
    );

    for (const row of tracksRes.rows) {
      const artistName = row.artist_name || "Unknown Artist";
      const commerce = buildCommerceLinks(`${artistName} ${row.title}`);
      const list = tracksByCollection.get(row.collection_id) || [];
      list.push({
        id: row.id,
        slug: row.slug,
        trackOrder: row.track_order,
        title: row.title,
        artistName,
        artistSlug: row.artist_slug || null,
        inGameContext: row.in_game_context || null,
        spotifyTrackId: row.spotify_track_id || null,
        appleMusicTrackId: row.apple_music_track_id || null,
        appleSearchUrl: commerce.appleMusicUrl,
      });
      tracksByCollection.set(row.collection_id, list);
    }
  }

  const stations: TunerStation[] = stationsRes.rows
    .map((row, idx) => {
      const dial = parseDialFrequency(row.frequency_mhz, idx);
      return {
        id: row.id,
        slug: row.slug,
        title: row.title,
        frequencyMhz: dial.label,
        dialNumber: dial.numeric,
        gameTitle: row.game_title,
        gameSlug: row.game_slug,
        releaseYear: row.release_year || null,
        genreTags: Array.isArray(row.genre_tags) ? row.genre_tags : [],
        inUniverseLocation: row.in_universe_location || null,
        loreDescription: row.lore_description || null,
        djName: row.dj_name || null,
        djSlug: row.dj_slug || null,
        vaName: row.va_name || null,
        tracks: tracksByCollection.get(row.id) || [],
      };
    })
    .filter((st) => st.tracks.length > 0)
    .sort((a, b) => a.dialNumber - b.dialNumber);

  const hartAvenueStation: TunerStation = {
    id: 108000,
    slug: "hart-avenue-fm",
    title: "Hart Avenue FM",
    frequencyMhz: "108.0 FM",
    dialNumber: 108.0,
    gameTitle: "Hart Avenue Broadcast Network (24/7 Live)",
    gameSlug: "hart-avenue-fm",
    releaseYear: 2026,
    genreTags: ["Coastal Synthwave", "Indie Electronic", "Night Drive", "Retrowave"],
    inUniverseLocation: "108.0 MHz • Live365 Station A33857",
    loreDescription: "24/7 coastal synthwave, indie electronic, and midnight-drive radio broadcasting live from Hart Avenue.",
    djName: "Hart Avenue Auto-DJ",
    djSlug: null,
    vaName: null,
    liveStreamUrl: "https://streaming.live365.com/a33857",
    tracks: [{
      id: 108001,
      slug: "hart-avenue-live-stream",
      trackOrder: 1,
      title: "24/7 Live Broadcast (Station A33857)",
      artistName: "Hart Avenue FM",
      artistSlug: null,
      inGameContext: "Live stream via Live365 — press ▶ Tune to play directly in the tuner",
      spotifyTrackId: null,
      appleMusicTrackId: null,
      appleSearchUrl: "",
    }],
  };
  stations.unshift(hartAvenueStation);

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 rounded-xl border border-zinc-800 bg-zinc-900/70 px-4 py-3">
        <div className="flex items-center gap-2 text-xs font-mono">
          <span className="inline-block w-2 h-2 rounded-full bg-amber-400" />
          <span className="text-zinc-300 font-semibold">ACTIVE BAND:</span>
          <span className="text-amber-400">Movie & TV Radio Dial</span>
        </div>
        <div className="inline-flex rounded-lg border border-zinc-800 bg-zinc-950 p-1 text-xs font-mono">
          <span className="px-3 py-1 rounded-md bg-amber-400/15 text-amber-300 font-semibold">
            Movie & TV Radio Dial
          </span>
          <a
            href="https://gameradiodb.com/tuner"
            className="px-3 py-1 rounded-md text-cyan-300 hover:bg-cyan-500/15 transition-colors"
          >
            Switch to GameRadioDB (Video Game Radio Dial) &#8599;
          </a>
        </div>
      </div>

      <div className="space-y-2">
        <p className="font-mono text-xs uppercase tracking-widest text-amber-400">
          Interactive Broadcast Archive
        </p>
        <h1 className="text-3xl sm:text-4xl font-extrabold tracking-tight text-zinc-100">
          Movie FM Radio Tuner
        </h1>
        <p className="text-zinc-400 max-w-3xl text-sm sm:text-base">
          Scan across {stations.length} classic open-world radio dials with synthesized FM tuning static, DJ archive notes, 30-second Apple Music previews, and instant Spotify playlist links.
        </p>
      </div>

      <RadioTunerClient stations={stations} siteName="MovieRadioDB" mediaLabel="In-Movie Context" entityBasePath="/movie" trademarkSubject="Movie titles" />

      <EmbedTunerCard siteDomain="movieradiodb.com" />

      <HartAvenueYouTubeShowcase />
    </div>
  );
}
