import { HartAvenueYouTubeShowcase } from "@/components/HartAvenueYouTubeShowcase";
import Link from "next/link";
import { pool } from "@/lib/db";
import { toTaxonomySlug } from "@/lib/taxonomy";

export const dynamic = "force-dynamic";

interface SearchParams {
  q?: string;
  type?: string;
}

export default async function HomePage({
  searchParams,
}: {
  searchParams: Promise<SearchParams>;
}) {
  const params = await searchParams;
  const q = (params.q || "").trim().slice(0, 100);
  const type = (params.type || "").trim();

  let collections: Array<{
    id: number;
    slug: string;
    title: string;
    collection_type: string;
    frequency_mhz: string | null;
    genre_tags: string[] | null;
    game_title: string;
    game_slug: string;
    release_year: number;
    track_count: string;
  }> = [];

  let allGames: Array<{
    id: number;
    slug: string;
    title: string;
    release_year: number;
    collection_count: string;
  }> = [];

  try {
    const conditions: string[] = [];
    const values: unknown[] = [];

    if (q) {
      values.push(`%${q}%`);
      conditions.push(
        `(ac.title ILIKE $${values.length} OR g.title ILIKE $${values.length} OR EXISTS (
          SELECT 1 FROM collection_tracks ct
          JOIN tracks t ON t.id = ct.track_id
          LEFT JOIN entities e ON e.id = t.primary_artist_id
          WHERE ct.collection_id = ac.id AND (t.title ILIKE $${values.length} OR e.name ILIKE $${values.length})
        ))`
      );
    }

    if (["radio_station", "ost", "chiptune", "sfx_archive", "score"].includes(type)) {
      values.push(type);
      conditions.push(`ac.collection_type = $${values.length}`);
    }

    const whereClause = conditions.length > 0 ? `WHERE ${conditions.join(" AND ")}` : "";

    const [colRes, gamesRes] = await Promise.all([
      pool.query(
        `SELECT
           ac.id, ac.slug, ac.title, ac.collection_type, ac.frequency_mhz, ac.genre_tags,
           g.title AS game_title, g.slug AS game_slug, g.release_year,
           COUNT(ct.id) AS track_count
         FROM audio_collections ac
         JOIN games g ON g.id = ac.game_id
         LEFT JOIN collection_tracks ct ON ct.collection_id = ac.id
         ${whereClause}
         GROUP BY ac.id, g.title, g.slug, g.release_year
         ORDER BY g.release_year DESC, ac.title ASC
         LIMIT 120`,
        values
      ),
      pool.query(
        `SELECT g.id, g.slug, g.title, g.release_year, COUNT(ac.id) AS collection_count
         FROM games g
         LEFT JOIN audio_collections ac ON ac.game_id = g.id
         GROUP BY g.id
         ORDER BY g.title ASC`
      ),
    ]);

    collections = colRes.rows;
    allGames = gamesRes.rows;
  } catch {
    collections = [];
    allGames = [];
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      {/* Hero & Search Console */}
      <section className="rounded-2xl border border-zinc-800 bg-zinc-900/50 p-8 sm:p-10">
        <div className="max-w-3xl">
          <p className="font-mono text-xs uppercase tracking-widest text-amber-400">
            Broadcast Console &amp; Film & Cinema Audio Archive
          </p>
          <h1 className="mt-3 text-3xl sm:text-4xl font-bold tracking-tight text-zinc-100">
            In-Movie Radio Station, DJ, Soundtrack &amp; Film Score in Cinema History.
          </h1>
          <p className="mt-4 text-zinc-400 leading-relaxed">
            Search verified tracklists across iconic movie radio dials, needle-drop soundtracks, and
            theatrical film scores—and export any station directly to Spotify or Apple Music in one click.
          </p>

          <form method="GET" action="/" className="mt-6 flex flex-col sm:flex-row gap-3">
            <input
              type="search"
              name="q"
              defaultValue={q}
              placeholder="Search movie, radio station, song, or artist (e.g. K-Billy's Super Sounds, Reservoir Dogs, Pulp Fiction)..."
              className="flex-1 rounded-lg border border-zinc-700 bg-zinc-950 px-4 py-3 text-sm text-zinc-100 placeholder-zinc-500 focus:border-amber-400 focus:outline-none"
            />
            <button
              type="submit"
              className="rounded-lg bg-amber-400 px-6 py-3 text-sm font-semibold text-zinc-950 hover:bg-amber-300 transition-colors"
            >
              Search Archive
            </button>
          </form>
        </div>
      </section>

      {/* Interactive Gamer Console Tools Strip */}
      <section aria-label="Interactive Audio Tools" className="mt-6 grid grid-cols-1 md:grid-cols-3 gap-4">
        <Link
          href="/tuner"
          className="group rounded-xl border border-emerald-500/30 bg-zinc-900/70 hover:border-emerald-400 hover:bg-zinc-900 p-4 transition-all flex flex-col justify-between gap-2"
        >
          <div className="flex items-center justify-between">
            <span className="font-mono text-[11px] uppercase tracking-wider text-emerald-400 flex items-center gap-1.5">
              <span className="inline-block w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
              Live Dial Simulator
            </span>
            <span className="font-mono text-xs text-zinc-500 group-hover:text-emerald-300 transition-colors">
              88.0–108.0 FM →
            </span>
          </div>
          <h2 className="text-base font-bold text-zinc-100 group-hover:text-emerald-300 transition-colors">
            Interactive FM Radio Tuner
          </h2>
          <p className="text-xs text-zinc-400 leading-relaxed">
            Scan iconic movie radio stations with synthesized FM static, DJ lore, and 30-second song previews.
          </p>
        </Link>

        <Link
          href="/moments"
          className="group rounded-xl border border-amber-500/30 bg-zinc-900/70 hover:border-amber-400 hover:bg-zinc-900 p-4 transition-all flex flex-col justify-between gap-2"
        >
          <div className="flex items-center justify-between">
            <span className="font-mono text-[11px] uppercase tracking-wider text-amber-400">
              Cue &amp; Mission Index
            </span>
            <span className="font-mono text-xs text-zinc-500 group-hover:text-amber-300 transition-colors">
              Explore Cues →
            </span>
          </div>
          <h2 className="text-base font-bold text-zinc-100 group-hover:text-amber-300 transition-colors">
            Heard It In-Movie Scene Finder
          </h2>
          <p className="text-xs text-zinc-400 leading-relaxed">
            Look up exact songs from iconic boss fights, radio intros, and mission sequences.
          </p>
        </Link>

        <Link
          href="/passport"
          className="group rounded-xl border border-sky-500/30 bg-zinc-900/70 hover:border-sky-400 hover:bg-zinc-900 p-4 transition-all flex flex-col justify-between gap-2"
        >
          <div className="flex items-center justify-between">
            <span className="font-mono text-[11px] uppercase tracking-wider text-sky-400">
              1200×630 PNG Card
            </span>
            <span className="font-mono text-xs text-zinc-500 group-hover:text-sky-300 transition-colors">
              Mint Card →
            </span>
          </div>
          <h2 className="text-base font-bold text-zinc-100 group-hover:text-sky-300 transition-colors">
            Cinema Audio Passport
          </h2>
          <p className="text-xs text-zinc-400 leading-relaxed">
            Pick your top 5 game stations or OSTs to decode your broadcast persona and export a share card.
          </p>
        </Link>
      </section>

      <HartAvenueYouTubeShowcase />

      {/* Reserved High-CTR Leaderboard Ad Container (Zero CLS) */}
      <div
        aria-label="Advertisement"
        className="my-8 min-h-[90px] rounded-xl border border-dashed border-zinc-800 bg-zinc-900/20 flex items-center justify-center text-xs font-mono text-zinc-600"
      >
        ADVERTISEMENT SLOT (728x90 / RESPONSIVE)
      </div>

      {/* Indexed Stations & Collections Grid */}
      <section>
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-lg font-semibold text-zinc-100">
            {q ? `Search Results for "${q}"` : "Featured Radio Stations & Soundtracks"}
          </h2>
          <span className="font-mono text-xs text-zinc-500">{collections.length} COLLECTIONS</span>
        </div>

        {collections.length === 0 ? (
          <div className="rounded-xl border border-zinc-800 bg-zinc-900/30 p-10 text-center text-zinc-400">
            <p className="font-medium text-zinc-200">No stations matched that filter.</p>
            <p className="mt-2 text-sm">
              Try clearing your search query or browse the complete game directory below.
            </p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
            {collections.map((item) => (
              <div
                key={item.id}
                className="group rounded-xl border border-zinc-800 bg-zinc-900/40 p-6 hover:border-amber-400/60 hover:bg-zinc-900/80 transition-all flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-center justify-between gap-2 text-xs font-mono">
                    <span className="uppercase text-amber-400">
                      {item.frequency_mhz || item.collection_type.replace("_", " ")}
                    </span>
                    <span className="text-zinc-500">{item.release_year}</span>
                  </div>
                  <Link href={`/station/${item.slug}`} className="block mt-2">
                    <h3 className="text-xl font-bold text-zinc-100 group-hover:text-amber-300 transition-colors">
                      {item.title}
                    </h3>
                  </Link>
                  <Link href={`/game/${item.game_slug}`} className="mt-1 inline-block text-sm text-zinc-400 hover:text-zinc-200">
                    {item.game_title}
                  </Link>
                  {Array.isArray(item.genre_tags) && item.genre_tags.length > 0 && (
                    <div className="mt-3 flex flex-wrap gap-1.5">
                      {item.genre_tags.slice(0, 3).map((tag: string) => (
                        <Link
                          key={tag}
                          href={`/genre/${toTaxonomySlug(tag)}`}
                          className="rounded border border-zinc-800 bg-zinc-950/90 px-2 py-0.5 font-mono text-[11px] text-zinc-400 hover:border-amber-400/50 hover:text-amber-300 transition-colors"
                        >
                          {tag}
                        </Link>
                      ))}
                    </div>
                  )}
                </div>

                <div className="mt-6 pt-4 border-t border-zinc-800/80 flex items-center justify-between text-xs text-zinc-400">
                  <span>{item.track_count} Tracks</span>
                  <Link
                    href={`/station/${item.slug}`}
                    className="font-mono text-amber-400 group-hover:translate-x-0.5 transition-transform"
                  >
                    View Tracklist &rarr;
                  </Link>
                </div>
              </div>
            ))}
          </div>
        )}
      </section>

      {/* Complete Game Directory (All 52 Games Linked Directly for Users & Crawlers) */}
      {allGames.length > 0 && (
        <section id="games-directory" className="mt-16 pt-12 border-t border-zinc-800/80">
          <div className="flex items-center justify-between mb-6">
            <div>
              <h2 className="text-xl font-bold text-zinc-100">
                Complete Movie & Film Directory ({allGames.length} Games)
              </h2>
              <p className="mt-1 text-xs text-zinc-400">
                Browse every indexed movie soundtrack, radio dial, and physical collector edition.
              </p>
            </div>
            <Link href="/vinyl" className="font-mono text-xs text-amber-400 hover:underline">
              Vinyl &amp; CDs &rarr;
            </Link>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-3">
            {allGames.map((game) => (
              <Link
                key={game.id}
                href={`/game/${game.slug}`}
                className="rounded-lg border border-zinc-800/90 bg-zinc-900/30 px-4 py-3 hover:border-amber-400/50 hover:bg-zinc-900/70 transition-colors flex items-center justify-between gap-2"
              >
                <div className="min-w-0">
                  <div className="text-sm font-medium text-zinc-100 truncate">{game.title}</div>
                  <div className="text-[11px] font-mono text-zinc-500">
                    {game.release_year} &bull; {game.collection_count} {Number(game.collection_count) === 1 ? "Archive" : "Archives"}
                  </div>
                </div>
                <span className="text-xs font-mono text-amber-400 shrink-0">&rarr;</span>
              </Link>
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
