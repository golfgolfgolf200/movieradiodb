import type { Metadata } from "next";
import Link from "next/link";
import { CURATED_HUBS } from "@/lib/curated-hubs";
import { toTaxonomySlug } from "@/lib/taxonomy";

export const metadata: Metadata = {
  title: "Curated Era & Mood Soundtrack Hubs — MovieRadioDB",
  description: "Explore curated era and mood collections of movies & films radio stations and original soundtracks, from 90s cyberpunk and 80s synth to late-night ambient.",
  robots: { index: true, follow: true },
  alternates: { canonical: "https://movieradiodb.com/hubs" },
};

export default function CuratedHubsIndexPage() {
  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8">
      <nav className="text-xs font-mono text-zinc-500 flex items-center gap-2">
        <Link href="/" className="hover:text-amber-400">ARCHIVE</Link>
        <span>/</span>
        <span className="text-amber-400">ERA &amp; MOOD HUBS</span>
      </nav>

      <div className="rounded-2xl border border-zinc-800 bg-zinc-900/50 p-6 sm:p-8 space-y-3">
        <p className="font-mono text-xs uppercase tracking-widest text-amber-400">
          Curated Listening Channels
        </p>
        <h1 className="text-3xl sm:text-4xl font-extrabold tracking-tight text-zinc-100">
          Era &amp; Mood Soundtrack Hubs
        </h1>
        <p className="text-sm sm:text-base text-zinc-400 max-w-3xl">
          Jump straight into thematic dials curated by decade, atmosphere, and genre—complete with direct FM tuner links, vinyl pressings, and deep taxonomy tags.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        {CURATED_HUBS.map((hub) => (
          <div
            key={hub.slug}
            className="rounded-2xl border border-zinc-800 bg-zinc-900/40 p-6 flex flex-col justify-between gap-5 hover:border-amber-400/50 transition-colors"
          >
            <div className="space-y-2.5">
              <div className="font-mono text-[11px] uppercase tracking-wider text-amber-400">
                {hub.eyebrow}
              </div>
              <Link href={`/hub/${hub.slug}`} className="block text-xl font-bold text-zinc-100 hover:text-amber-300 transition-colors">
                {hub.title}
              </Link>
              <p className="text-sm text-zinc-400 leading-relaxed">
                {hub.subtitle}
              </p>
              <div className="pt-2 flex flex-wrap gap-1.5">
                {hub.genreTags.map((tag) => (
                  <Link
                    key={tag}
                    href={`/genre/${toTaxonomySlug(tag)}`}
                    className="rounded-md border border-zinc-800 bg-zinc-950 px-2.5 py-1 text-[11px] font-mono text-zinc-300 hover:border-amber-400/50 hover:text-amber-300"
                  >
                    #{tag}
                  </Link>
                ))}
              </div>
            </div>

            <div className="pt-3 border-t border-zinc-800/80 flex items-center justify-between">
              <Link
                href={`/hub/${hub.slug}`}
                className="inline-flex items-center gap-1.5 rounded-lg bg-amber-400 px-3.5 py-2 text-xs font-mono font-bold text-zinc-950 hover:bg-amber-300 transition-colors"
              >
                Explore Hub &rarr;
              </Link>
              {hub.yearMin && hub.yearMax && (
                <span className="font-mono text-xs text-zinc-500">
                  {hub.yearMin}–{hub.yearMax}
                </span>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
