"use client";

import { useEffect, useState } from "react";

export function HartAvenueYouTubeShowcase() {
  const [shortId, setShortId] = useState("8oBvbDjPqX8");

  useEffect(() => {
    fetch("/api/youtube/latest-short")
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => {
        if (d?.videoId && /^[a-zA-Z0-9_-]{11}$/.test(d.videoId)) {
          setShortId(d.videoId);
        }
      })
      .catch(() => {});
  }, []);

  return (
    <section
      aria-label="Hart Avenue FM Live Broadcast Console"
      className="my-8 rounded-2xl border border-amber-500/30 bg-zinc-900/70 p-6 sm:p-8 shadow-xl"
    >
      <div className="mb-6 flex flex-wrap items-center justify-between gap-4">
        <div>
          <span className="font-mono text-xs uppercase tracking-widest text-amber-400 flex items-center gap-2">
            <span className="inline-block h-2 w-2 rounded-full bg-emerald-400 animate-pulse" />
            Hart Avenue FM • Live365 24/7 Radio &amp; YouTube Broadcast
          </span>
          <h2 className="mt-2 text-2xl font-bold tracking-tight text-zinc-100">
            24/7 Coastal Synthwave, Indie Electronic &amp; Night Drive Radio
          </h2>
          <p className="mt-1 text-sm text-zinc-400">
            Tune into the live 24/7 Live365 audio stream or watch the 2-hour 1986 Ocean Drive YouTube mixes.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <a
            href="https://live365.com/station/Hart-Avenue-a33857"
            target="_blank"
            rel="noopener noreferrer"
            className="rounded-lg border border-emerald-500/40 bg-emerald-500/10 px-4 py-2.5 text-xs font-mono font-semibold uppercase tracking-wider text-emerald-300 hover:bg-emerald-500/20 transition-colors"
          >
            Pop-Out Radio ↗
          </a>
          <a
            href="https://www.youtube.com/@HartAvenue?sub_confirmation=1"
            target="_blank"
            rel="noopener noreferrer"
            className="rounded-lg bg-amber-400 px-4 py-2.5 text-xs font-mono font-semibold uppercase tracking-wider text-zinc-950 hover:bg-amber-300 transition-colors"
          >
            Subscribe on YouTube &rarr;
          </a>
        </div>
      </div>

      {/* Live365 24/7 Audio Deck + Recently Played */}
      <div className="mb-8 rounded-xl border border-zinc-800 bg-zinc-950/70 p-4 sm:p-5">
        <div className="mb-3 flex flex-wrap items-center justify-between gap-2 text-xs font-mono text-zinc-400">
          <span className="text-emerald-400 uppercase tracking-wider">
            &bull; ON AIR: LIVE365 STATION A33857 (MP3 STREAM)
          </span>
          <span>LIVE AUDIO + REAL-TIME TRACK HISTORY</span>
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-5 items-start justify-items-center">
          <iframe
            title="Hart Avenue Live365 Player"
            src="https://live365.com/embeds/v1/player/a33857?s=md&m=dark&c=mp3"
            className="w-full max-w-[450px] h-[316px] rounded-xl border border-zinc-800 bg-black"
            allow="autoplay"
          />
          <iframe
            title="Hart Avenue Recently Played"
            src="https://live365.com/embeds/v1/played/a33857?s=md&m=dark"
            className="w-full max-w-[450px] h-[316px] rounded-xl border border-zinc-800 bg-black"
          />
        </div>
      </div>

      {/* YouTube 16:9 Master Mix + 9:16 Latest Short */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12 items-start">
        <div className="lg:col-span-8">
          <div className="relative aspect-video w-full overflow-hidden rounded-xl border border-zinc-800 bg-black">
            <iframe
              className="h-full w-full"
              src="https://www.youtube-nocookie.com/embed/Kw2_rksnZ2g?rel=0"
              title="80s Synthwave & Night Drive Mix — Beach Synth, Outrun & Chill Beats (Vol. 1)"
              allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
              allowFullScreen
              loading="lazy"
            />
          </div>
          <div className="mt-2.5 flex items-center justify-between text-xs font-mono text-zinc-400">
            <span>2:04:06 &bull; BEACH SYNTH, OUTRUN &amp; CHILL BEATS</span>
            <a
              href="https://youtu.be/Kw2_rksnZ2g"
              target="_blank"
              rel="noopener noreferrer"
              className="text-amber-400 hover:underline"
            >
              Open on YouTube &rarr;
            </a>
          </div>
        </div>

        <div className="flex flex-col items-center lg:col-span-4">
          <div className="relative aspect-[9/16] w-full max-w-[260px] overflow-hidden rounded-xl border border-zinc-800 bg-black">
            <iframe
              key={shortId}
              className="h-full w-full"
              src={`https://www.youtube-nocookie.com/embed/${shortId}?rel=0`}
              title="Hart Avenue — Latest YouTube Short"
              allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
              allowFullScreen
              loading="lazy"
            />
          </div>
          <div className="mt-2.5 text-center text-xs font-mono text-zinc-400">
            <a
              href="https://www.youtube.com/@HartAvenue/shorts"
              target="_blank"
              rel="noopener noreferrer"
              className="text-amber-400 hover:underline"
            >
              LATEST SHORTS &bull; WATCH ALL &rarr;
            </a>
          </div>
        </div>
      </div>
    </section>
  );
}
