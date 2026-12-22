"use client";

import React, { useState, useMemo } from "react";
import Link from "next/link";

export interface GameMomentItem {
  id: string;
  trackSlug: string;
  trackTitle: string;
  artistName: string;
  artistSlug: string | null;
  inGameContext: string;
  collectionSlug: string;
  collectionTitle: string;
  collectionType: string;
  frequencyMhz: string | null;
  gameSlug: string;
  gameTitle: string;
  releaseYear: number | null;
  spotifyTrackId: string | null;
  appleMusicUrl: string;
}

export function MomentsExplorerClient({ moments }: { moments: GameMomentItem[] }) {
  const [query, setQuery] = useState("");
  const [selectedGame, setSelectedGame] = useState("all");

  const gamesList = useMemo(() => {
    const map = new Map<string, string>();
    for (const m of moments) {
      if (!map.has(m.gameSlug)) {
        map.set(m.gameSlug, m.gameTitle);
      }
    }
    return Array.from(map.entries()).sort((a, b) => a[1].localeCompare(b[1]));
  }, [moments]);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return moments.filter((m) => {
      if (selectedGame !== "all" && m.gameSlug !== selectedGame) return false;
      if (!q) return true;
      return (
        m.inGameContext.toLowerCase().includes(q) ||
        m.trackTitle.toLowerCase().includes(q) ||
        m.artistName.toLowerCase().includes(q) ||
        m.gameTitle.toLowerCase().includes(q) ||
        m.collectionTitle.toLowerCase().includes(q)
      );
    });
  }, [moments, query, selectedGame]);

  return (
    <div className="space-y-6">
      {/* Search & Game Filter Bar */}
      <div className="rounded-2xl border border-zinc-800 bg-zinc-900/60 p-4 sm:p-5 flex flex-col md:flex-row gap-3">
        <div className="flex-1">
          <label htmlFor="moment-search" className="sr-only">
            Search scene, mission, song, or artist
          </label>
          <input
            id="moment-search"
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search a scene, mission, vehicle, or lyric (e.g. Ashtray Maze, Admiral, Scarabs, boss fight)..."
            className="w-full px-4 py-2.5 rounded-xl bg-zinc-950 border border-zinc-700 text-sm text-zinc-100 placeholder:text-zinc-500 focus:outline-none focus:border-amber-400"
          />
        </div>

        <div className="md:w-72">
          <label htmlFor="moment-game-filter" className="sr-only">
            Filter by game
          </label>
          <select
            id="moment-game-filter"
            value={selectedGame}
            onChange={(e) => setSelectedGame(e.target.value)}
            className="w-full px-3.5 py-2.5 rounded-xl bg-zinc-950 border border-zinc-700 text-sm text-zinc-100 focus:outline-none focus:border-amber-400"
          >
            <option value="all">All Movies ({gamesList.length})</option>
            {gamesList.map(([slug, title]) => (
              <option key={slug} value={slug}>
                {title}
              </option>
            ))}
          </select>
        </div>
      </div>

      <div className="flex items-center justify-between text-xs font-mono text-zinc-400">
        <span>
          Showing {filtered.length} of {moments.length} documented in-game audio moments
        </span>
        {(query || selectedGame !== "all") && (
          <button
            type="button"
            onClick={() => {
              setQuery("");
              setSelectedGame("all");
            }}
            className="text-amber-400 hover:underline"
          >
            Reset Filters
          </button>
        )}
      </div>

      {/* Moments Cards Grid */}
      {filtered.length === 0 ? (
        <div className="p-8 rounded-2xl border border-zinc-800 bg-zinc-900/40 text-center text-zinc-400 text-sm">
          No matching scenes found. Try clearing your filter or searching by game or artist name.
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {filtered.map((item) => {
            const spotifyUrl = item.spotifyTrackId
              ? `https://open.spotify.com/track/${item.spotifyTrackId}`
              : `https://open.spotify.com/search/${encodeURIComponent(`${item.artistName} ${item.trackTitle}`)}`;

            return (
              <article
                key={item.id}
                className="rounded-2xl border border-zinc-800/90 bg-zinc-900/50 hover:border-amber-500/40 transition-colors p-5 flex flex-col justify-between gap-4"
              >
                <div className="space-y-3">
                  {/* Game & Station Header */}
                  <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
                    <Link
                      href={`/game/${item.gameSlug}`}
                      className="font-mono font-bold text-amber-400 hover:underline"
                    >
                      {item.gameTitle} {item.releaseYear ? `(${item.releaseYear})` : ""}
                    </Link>
                    <Link
                      href={`/station/${item.collectionSlug}`}
                      className="px-2.5 py-0.5 rounded-full bg-zinc-800 text-zinc-300 hover:text-amber-300 font-mono text-[11px] transition-colors"
                    >
                      {item.frequencyMhz ? `${item.frequencyMhz} • ` : ""}
                      {item.collectionTitle}
                    </Link>
                  </div>

                  {/* Scene / Mission Cue */}
                  <blockquote className="rounded-xl bg-amber-500/10 border border-amber-500/25 px-3.5 py-2.5 text-sm text-amber-200 leading-relaxed">
                    &ldquo;{item.inGameContext}&rdquo;
                  </blockquote>

                  {/* Track & Artist */}
                  <div>
                    <Link
                      href={`/song/${item.trackSlug}`}
                      className="text-lg font-bold text-zinc-100 hover:text-amber-400 transition-colors"
                    >
                      {item.trackTitle}
                    </Link>
                    <div className="text-sm text-zinc-400">
                      by{" "}
                      {item.artistSlug ? (
                        <Link href={`/artist/${item.artistSlug}`} className="text-zinc-300 hover:text-amber-400 hover:underline">
                          {item.artistName}
                        </Link>
                      ) : (
                        <span className="text-zinc-300">{item.artistName}</span>
                      )}
                    </div>
                  </div>
                </div>

                {/* Action Links */}
                <div className="flex items-center gap-2 pt-2 border-t border-zinc-800/70 text-xs">
                  <a
                    href={spotifyUrl}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="px-3 py-1.5 rounded-lg bg-emerald-500/15 hover:bg-emerald-500/25 border border-emerald-500/30 text-emerald-300 font-medium transition-colors"
                  >
                    Spotify
                  </a>
                  <a
                    href={item.appleMusicUrl}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="px-3 py-1.5 rounded-lg bg-pink-500/15 hover:bg-pink-500/25 border border-pink-500/30 text-pink-300 font-medium transition-colors"
                  >
                    Apple Music
                  </a>
                  <Link
                    href={`/song/${item.trackSlug}`}
                    className="ml-auto font-mono text-zinc-400 hover:text-amber-400 transition-colors"
                  >
                    Track Details →
                  </Link>
                </div>
              </article>
            );
          })}
        </div>
      )}

      {/* Nominative Fair-Use & Trademark Footer */}
      <div className="rounded-xl border border-zinc-800/80 bg-zinc-950/80 p-4 text-xs text-zinc-500 leading-relaxed">
        <strong className="text-zinc-400">Editorial &amp; Trademark Notice:</strong> Mission names, character references, radio call signs, and movie titles are trademarks and copyrights of their respective publishers, documented strictly for archival soundtrack identification. MovieRadioDB hosts zero copyrighted audio files.
      </div>
    </div>
  );
}
