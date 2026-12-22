"use client";

import React, { useState } from "react";

const STREAM_URL = "https://streaming.live365.com/a33857";
const TUNEIN_URL = "https://tunein.com/search/?query=Hart%20Avenue";

export function ListenOutsideBrowserBar() {
  const [copied, setCopied] = useState(false);

  const handleCopyStream = async () => {
    try {
      await navigator.clipboard.writeText(STREAM_URL);
      setCopied(true);
      setTimeout(() => setCopied(false), 2200);
    } catch {
      // Fallback prompt if clipboard API is restricted
      window.prompt("Copy Hart Avenue FM direct stream URL:", STREAM_URL);
    }
  };

  return (
    <section
      aria-label="Listen Outside the Browser"
      className="border-t border-zinc-800/90 bg-zinc-950/95"
    >
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 flex flex-col lg:flex-row lg:items-center lg:justify-between gap-3">
        <div className="flex items-center gap-2.5 shrink-0">
          <span className="inline-block h-2 w-2 rounded-full bg-emerald-400" />
          <span className="font-mono text-xs font-bold uppercase tracking-wider text-zinc-200">
            Listen Outside the Browser
          </span>
          <span className="hidden sm:inline text-xs text-zinc-500">
            · 128kbps MP3 Direct Feed
          </span>
        </div>

        <div className="flex flex-wrap items-center gap-2 text-xs font-mono">
          <a
            href="/hart-avenue.m3u"
            download="hart-avenue.m3u"
            className="inline-flex items-center gap-1.5 rounded-md border border-zinc-700 bg-zinc-900 hover:border-amber-400/60 hover:text-amber-300 px-2.5 py-1.5 text-zinc-200 transition-colors"
            title="Open in Apple Music, iTunes, or VLC"
          >
            <span>Apple Music / VLC (.m3u)</span>
            <span className="text-amber-400">↓</span>
          </a>

          <a
            href="/hart-avenue.pls"
            download="hart-avenue.pls"
            className="inline-flex items-center gap-1.5 rounded-md border border-zinc-700 bg-zinc-900 hover:border-amber-400/60 hover:text-amber-300 px-2.5 py-1.5 text-zinc-200 transition-colors"
            title="Open in Winamp, foobar2000, or desktop radio players"
          >
            <span>Winamp / foobar2000 (.pls)</span>
            <span className="text-amber-400">↓</span>
          </a>

          <a
            href={TUNEIN_URL}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1.5 rounded-md border border-zinc-700 bg-zinc-900 hover:border-sky-400/60 hover:text-sky-300 px-2.5 py-1.5 text-zinc-200 transition-colors"
            title="Listen on TuneIn or say: Alexa, play Hart Avenue on TuneIn"
          >
            <span>TuneIn &amp; Alexa</span>
            <span className="text-sky-400">↗</span>
          </a>

          <button
            type="button"
            onClick={handleCopyStream}
            className="inline-flex items-center gap-1.5 rounded-md border border-emerald-500/40 bg-emerald-500/10 hover:bg-emerald-500/20 px-2.5 py-1.5 text-emerald-300 transition-colors cursor-pointer"
            title="Copy direct stream URL for Sonos (Manage > Add Radio Station) or smart speakers"
          >
            <span>Sonos / Direct URL:</span>
            <code className="text-zinc-100 hidden sm:inline">{STREAM_URL}</code>
            <span className="font-bold text-emerald-300">
              {copied ? "Copied ✓" : "Copy"}
            </span>
          </button>
        </div>
      </div>
    </section>
  );
}
