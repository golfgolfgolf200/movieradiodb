import Link from "next/link";
import type { Metadata } from "next";
import { pool } from "@/lib/db";

export const dynamic = "force-dynamic";

export const metadata: Metadata = {
  title: "Chiptune & Sound Chips",
  description: "Classic console PSG, FM synthesis, and hardware-accurate movie soundtracks.",
};

export default async function ArchivePage() {
  let rows: Array<{
    id: number;
    slug: string;
    title: string;
    frequency_mhz: string | null;
    genre_tags: string[] | null;
    game_title: string;
    release_year: number;
    track_count: string;
  }> = [];

  try {
    const res = await pool.query(
      `SELECT ac.id, ac.slug, ac.title, ac.frequency_mhz, ac.genre_tags,
              g.title AS game_title, g.release_year,
              COUNT(ct.track_id)::text AS track_count
       FROM audio_collections ac
       JOIN games g ON g.id = ac.game_id
       LEFT JOIN collection_tracks ct ON ct.collection_id = ac.id
       WHERE ac.collection_type = ANY($1::text[])
       GROUP BY ac.id, g.title, g.release_year
       ORDER BY g.release_year DESC, ac.title ASC`,
      [["chiptune"]]
    );
    rows = res.rows;
  } catch {
    // Render empty state if DB is temporarily unreachable
  }

  return (
    <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      <div className="mb-8">
        <Link href="/" className="text-xs font-mono uppercase tracking-wider text-amber-400 hover:underline">
          &larr; All Archives
        </Link>
        <h1 className="mt-2 text-3xl font-bold tracking-tight text-zinc-100">Chiptune & Sound Chips</h1>
        <p className="mt-2 text-zinc-400 max-w-2xl">Classic console PSG, FM synthesis, and hardware-accurate movie soundtracks.</p>
      </div>

            <section className="mb-10 rounded-xl border border-zinc-800 bg-zinc-900/60 p-6 space-y-3 text-sm text-zinc-400 leading-relaxed">
        <h2 className="text-base font-semibold text-zinc-100">Programmable Sound Generators &amp; FM Synthesis Heritage</h2>
        <p>
          Before CD-ROM streaming and multi-gigabyte PCM audio libraries, movie composers programmed music directly into dedicated sound chips in real time. Hardware constraints—such as the 4-channel pulse/triangle/noise architecture of the NES Ricoh 2A03, the 6-channel FM synthesis of the Sega Genesis Yamaha YM2612, or the 8-channel sample-based Sony SPC700 in the Super Nintendo—shaped iconic melodic techniques including rapid arpeggios, pitch bends, and custom waveform modulation.
        </p>
        <p>
          Explore hardware-accurate chiptune soundtracks below, indexed by console platform, sound chip family, and composer credits.
        </p>
      </section>

      {rows.length === 0 ? (
        <div className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-8 text-center text-zinc-400">
          No entries indexed in this category yet.
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {rows.map((item) => (
            <Link
              key={item.id}
              href={`/station/${item.slug}`}
              className="group rounded-xl border border-zinc-800 bg-zinc-900/60 p-5 hover:border-amber-500/50 transition"
            >
              <div className="flex items-center justify-between text-xs text-zinc-400">
                <span>{item.game_title} ({item.release_year})</span>
                {item.frequency_mhz && (
                  <span className="font-mono text-amber-400">{item.frequency_mhz}</span>
                )}
              </div>
              <h2 className="mt-2 text-lg font-semibold text-zinc-100 group-hover:text-amber-400 transition">
                {item.title}
              </h2>
              <div className="mt-4 flex items-center justify-between text-xs text-zinc-500">
                <span>{item.track_count} tracks</span>
                <span>{(item.genre_tags || []).slice(0, 2).join(" • ")}</span>
              </div>
            </Link>
          ))}
        </div>
      )}
    </main>
  );
}
