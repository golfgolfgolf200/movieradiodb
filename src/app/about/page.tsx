import Link from "next/link";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "About, Editorial Methodology & Zero-Audio Policy | MovieRadioDB",
  description: "Learn how MovieRadioDB researches, verifies, and catalogs movie radio stations, fictional DJs, original scores, and in-game scene cues.",
};

export default function AboutPage() {
  return (
    <main className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 py-12 text-zinc-300 space-y-8">
      <div>
        <Link href="/" className="text-xs font-mono uppercase tracking-wider text-amber-400 hover:underline">
          &larr; Home
        </Link>
        <h1 className="mt-2 text-3xl font-bold tracking-tight text-zinc-100">
          About MovieRadioDB &amp; Editorial Methodology
        </h1>
        <p className="mt-2 text-sm text-zinc-400">
          Independent Movie Musicology, Broadcast Lore &amp; Discographical Index
        </p>
      </div>

      <section className="space-y-4 leading-relaxed text-zinc-400">
        <p>
          <strong className="text-zinc-200">MovieRadioDB</strong> is an independent archival publication and structured reference index dedicated to preserving the history of movie radio broadcasts, in-universe DJs, original soundtracks (OSTs), and hardware chiptune scores. Across more than 125 titles, 290+ stations and soundtrack releases, and over 3,500 documented in-game scene cues, our goal is to make movie music history searchable, accurate, and accessible to players, musicologists, and collectors.
        </p>

        <h2 className="text-lg font-semibold text-zinc-100 pt-3">Editorial Curation &amp; Verification Standards</h2>
        <p>
          Every station, tracklist, and scene cue in our archive undergoes multi-source verification before publication:
        </p>
        <ul className="list-disc pl-5 space-y-2 text-zinc-400">
          <li>
            <strong className="text-zinc-200">In-Game Credits &amp; Liner Notes:</strong> Track titles, performing artists, record labels, and release years are cross-checked against official end-credit rolls, physical vinyl/CD liner notes, and publisher soundtrack releases.
          </li>
          <li>
            <strong className="text-zinc-200">Broadcast &amp; Scene Context:</strong> Fictional dial frequencies, radio host attributions, and mission cues are documented by reviewing gameplay recordings and scripted broadcast segments—distinguishing base-game broadcasts from subsequent title updates, DLC expansions, and regional or re-release licensing changes.
          </li>
          <li>
            <strong className="text-zinc-200">Hardware &amp; Synthesis Attribution:</strong> Classic console entries note the underlying sound architecture (such as the Ricoh 2A03, Yamaha YM2612, Sony SPC700, or MOS 6581 SID) to preserve technical context alongside composer credits.
          </li>
        </ul>

        <h2 id="metadata-policy" className="text-lg font-semibold text-zinc-100 pt-3">
          Zero-Audio Metadata Policy
        </h2>
        <p>
          MovieRadioDB never hosts, mirrors, streams, or distributes copyrighted MP3/FLAC files, game audio rips, or voiceover extracts. All entries consist strictly of factual discographical metadata and original editorial commentary, linking exclusively to licensed third-party streaming platforms (Spotify, Apple Music) and authorized physical retail partners.
        </p>

        <h2 className="text-lg font-semibold text-zinc-100 pt-3">Corrections &amp; Editorial Contact</h2>
        <p>
          Spotted a missing track credit, an updated re-release tracklist, or an inaccurate scene cue? Reach our editorial desk at{" "}
          <a href="mailto:editorial@movieradiodb.com" className="text-amber-400 hover:underline">
            editorial@movieradiodb.com
          </a>{" "}
          or submit a note through our{" "}
          <Link href="/questions" className="text-amber-400 hover:underline">
            Questions &amp; FAQ page
          </Link>.
        </p>
      </section>
    </main>
  );
}
