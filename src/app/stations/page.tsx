import { PlayHartAvenueButton } from "@/components/PlayHartAvenueButton";
import Link from "next/link";
import type { Metadata } from "next";
import { pool } from "@/lib/db";

export const dynamic = "force-dynamic";

export const metadata: Metadata = {
  title: "In-Game Radio Stations",
  description: "Verified tracklists, dial frequencies, and in-universe DJ archives across open-world movie radio stations.",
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
      [["radio_station"]]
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
        <h1 className="mt-2 text-3xl font-bold tracking-tight text-zinc-100">In-Game Radio Stations</h1>
        <div className="mt-3"><PlayHartAvenueButton label="▶ Listen to Hart Avenue FM 24/7 While You Browse" /></div>
        <p className="mt-2 text-zinc-400 max-w-2xl">Verified tracklists, dial frequencies, and in-universe DJ archives across open-world movie radio stations.</p>
      </div>

            <section className="mb-10 rounded-xl border border-zinc-800 bg-zinc-900/60 p-6 space-y-3 text-sm text-zinc-400 leading-relaxed">
        <h2 className="text-base font-semibold text-zinc-100">The Art of Diegetic Movie Radio</h2>
        <p>
          In-game radio stations transform background music into active environmental storytelling. Rather than scoring a scene from outside the narrative, diegetic broadcasts anchor the player inside a living world—complete with regional FM/AM frequencies, satirical advertisements, breaking news bulletins reacting to story missions, and DJs with distinct personalities.
        </p>
        <p>
          From the neon-drenched 1980s synthpop and hair metal of Vice City&apos;s <em className="text-zinc-300">Flash FM</em> and <em className="text-zinc-300">V-Rock</em> to the wasteland Swing of Fallout&apos;s <em className="text-zinc-300">Galaxy News Radio</em> and the underground electronic sets of Night City&apos;s <em className="text-zinc-300">Body Heat Radio</em>, each station below is cataloged with verified track orders, host credits, and version-exclusivity notes.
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
