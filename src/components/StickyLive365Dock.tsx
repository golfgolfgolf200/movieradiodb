"use client";

import React, { useEffect, useRef, useState } from "react";
import { trackUmamiEvent } from "@/lib/umami";

interface NowPlayingInfo {
  title: string;
  artist: string;
}

export function StickyLive365Dock({ source = "movieradiodb" }: { source?: string }) {
  const [open, setOpen] = useState(false);
  const [hasStarted, setHasStarted] = useState(false);
  const [nowPlaying, setNowPlaying] = useState<NowPlayingInfo | null>(null);
  const startedAtRef = useRef<number | null>(null);

  useEffect(() => {
    let active = true;

    async function fetchNowPlaying() {
      try {
        const res = await fetch("https://api.live365.com/station/a33857", {
          cache: "no-store",
        });
        if (!res.ok) return;
        const data = await res.json();
        const track = data?.["current-track"];
        if (active && track?.title) {
          setNowPlaying({
            title: String(track.title),
            artist: track.artist ? String(track.artist) : "",
          });
        }
      } catch {
        // Keep fallback tagline if network/CORS blocks metadata poll
      }
    }

    fetchNowPlaying();
    const timer = setInterval(fetchNowPlaying, 25000);

    const onExternalPlay = () => {
      setHasStarted((prev) => {
        if (!prev) {
          startedAtRef.current = Date.now();
          trackUmamiEvent("stream_play", { player: "live365_dock", station: "Hart Avenue FM", source });
        }
        return true;
      });
      setOpen(true);
    };
    window.addEventListener("hartavenue:play", onExternalPlay);

    return () => {
      active = false;
      clearInterval(timer);
      window.removeEventListener("hartavenue:play", onExternalPlay);
    };
  }, []);

  useEffect(() => {
    if (!hasStarted) return;
    const hb = setInterval(() => {
      if (document.visibilityState === "visible" && startedAtRef.current) {
        const elapsed = Math.round((Date.now() - startedAtRef.current) / 1000);
        trackUmamiEvent("listener_heartbeat", {
          player: "live365_dock",
          station: "Hart Avenue FM",
          source,
          elapsed_sec: elapsed,
        });
      }
    }, 30000);
    return () => clearInterval(hb);
  }, [hasStarted, source]);

  const handleToggle = () => {
    if (!hasStarted) {
      startedAtRef.current = Date.now();
      trackUmamiEvent("stream_play", { player: "live365_dock", station: "Hart Avenue FM", source });
      setHasStarted(true);
      setOpen(true);
      return;
    }
    setOpen((prev) => !prev);
  };

  return (
    <aside
      aria-label="Hart Avenue FM Persistent Radio Player"
      className="fixed bottom-0 inset-x-0 z-40 border-t border-[var(--border)] bg-[var(--bg)]/95 backdrop-blur-md shadow-[0_-8px_30px_rgba(0,0,0,0.65)]"
    >
      <div className="max-w-7xl mx-auto px-4 py-2 flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2.5 min-w-0 flex-1">
          <span className="inline-block h-2.5 w-2.5 rounded-full bg-emerald-400 animate-pulse shrink-0" />
          <span className="font-mono text-xs font-bold uppercase tracking-wider text-[var(--accent)] shrink-0">
            Hart Avenue FM
          </span>
          {nowPlaying ? (
            <span className="text-xs text-zinc-200 truncate">
              <span className="text-emerald-300 font-mono uppercase text-[10px] mr-1.5">Now Spinning:</span>
              <strong>{nowPlaying.title}</strong>
              {nowPlaying.artist ? <span className="text-zinc-400"> — {nowPlaying.artist}</span> : null}
            </span>
          ) : (
            <span className="hidden sm:inline text-xs text-zinc-400 truncate">
              24/7 Coastal Synthwave &amp; Night Drive Stream
            </span>
          )}
        </div>

        <div className="flex items-center gap-2 shrink-0">
          <a
            href={`https://hartavenuebrowser.tech/?utm_source=${source}&utm_medium=sticky_dock&utm_campaign=radio_hud`}
            target="_blank"
            rel="noopener noreferrer"
            className="hidden md:inline-flex items-center gap-1 rounded-md border border-sky-400/40 bg-sky-500/10 hover:bg-sky-500/20 px-2.5 py-1 text-[11px] font-mono font-semibold text-sky-300 transition-colors"
          >
            Dock in Hart Avenue Browser ↗
          </a>
          <a
            href="https://live365.com/station/Hart-Avenue-a33857"
            target="_blank"
            rel="noopener noreferrer"
            className="rounded-md border border-zinc-700 bg-zinc-900/80 hover:border-amber-400/50 px-2.5 py-1 text-[11px] font-mono text-zinc-300 hover:text-amber-300 transition-colors"
          >
            Pop-Out ↗
          </a>
          <button
            type="button"
            onClick={handleToggle}
            aria-expanded={open}
            className="rounded-md bg-amber-400 hover:bg-amber-300 px-3 py-1 text-xs font-mono font-bold uppercase tracking-wider text-zinc-950 transition-colors cursor-pointer"
          >
            {!hasStarted ? "▶ Listen Live" : open ? "Minimize (Keep Playing) ▾" : "Expand Player ▴"}
          </button>
        </div>
      </div>

      {hasStarted && (
        <div
          className={
            open
              ? "border-t border-zinc-800/80 bg-zinc-950/95 transition-all"
              : "h-0 overflow-hidden opacity-0 pointer-events-none"
          }
        >
          <div className="max-w-3xl mx-auto px-4 py-2">
            <iframe
              title="Hart Avenue FM Sticky Live365 Player"
              src="https://live365.com/embeds/v1/player/a33857?s=sm&m=dark&c=mp3"
              width="100%"
              height="110"
              frameBorder="0"
              allow="autoplay"
              className="rounded-lg w-full"
            />
          </div>
        </div>
      )}
    </aside>
  );
}
