"use client";

import React, { useState } from "react";

export function EmbedTunerCard({ siteDomain = "gameradiodb.com" }: { siteDomain?: string }) {
  const [copied, setCopied] = useState(false);
  const src = `https://${siteDomain}/embed/tuner`;
  const snippet = `<iframe src="${src}" width="100%" height="205" style="border:0;border-radius:12px;overflow:hidden;" allow="autoplay" loading="lazy" title="108.0 FM Hart Avenue Radio"></iframe>`;

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(snippet);
      setCopied(true);
      setTimeout(() => setCopied(false), 2500);
    } catch {}
  };

  return (
    <section className="rounded-2xl border border-zinc-800 bg-zinc-900/60 p-5 sm:p-6 space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <p className="font-mono text-xs uppercase tracking-widest text-cyan-400">
            Community &amp; Blog Widget
          </p>
          <h2 className="text-lg sm:text-xl font-bold text-zinc-100">
            Embed 108.0 FM &bull; Hart Avenue Radio on Your Site
          </h2>
        </div>
        <button
          type="button"
          onClick={handleCopy}
          className="rounded-lg border border-amber-400/40 bg-amber-500/15 hover:bg-amber-500/25 px-3.5 py-2 text-xs font-mono font-semibold text-amber-300 transition-colors cursor-pointer"
        >
          {copied ? "✓ Copied Embed Code" : "Copy <iframe> Snippet"}
        </button>
      </div>
      <p className="text-xs sm:text-sm text-zinc-400">
        Drop this lightweight player into any music blog, synthwave fan wiki, or Discord resource page to stream 24/7 curated Outrun &amp; Dreamwave.
      </p>
      <pre className="overflow-x-auto rounded-lg border border-zinc-800 bg-zinc-950 p-3 text-[11px] font-mono text-zinc-300">
        {snippet}
      </pre>
    </section>
  );
}
