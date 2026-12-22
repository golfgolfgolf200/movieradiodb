"use client";

import { useState } from "react";

export interface ExportTrackItem {
  order: number;
  title: string;
  artist: string;
  durationMs: number | null;
}

interface Props {
  stationSlug: string;
  stationTitle: string;
  gameTitle: string;
  trackCount: number;
  tracklistText: string;
  tracks?: ExportTrackItem[];
  appleMusicSearchUrl: string;
  spotifyEnabled: boolean;
  officialSpotifyPlaylistId?: string | null;
}

export function PlaylistExportButtons({
  stationSlug,
  stationTitle,
  gameTitle,
  trackCount,
  tracklistText,
  tracks = [],
  appleMusicSearchUrl,
  spotifyEnabled,
  officialSpotifyPlaylistId,
}: Props) {
  const [copied, setCopied] = useState(false);
  const [shared, setShared] = useState(false);
  const [showEmbed, setShowEmbed] = useState(false);
  const [copiedSnippet, setCopiedSnippet] = useState<string | null>(null);
  const [exporting, setExporting] = useState(false);
  const [playlistUrl, setPlaylistUrl] = useState<string | null>(null);
  const [statusMsg, setStatusMsg] = useState<string | null>(null);

  async function handleCopy() {
    if (!tracklistText) return;
    await navigator.clipboard.writeText(tracklistText);
    setCopied(true);
    setTimeout(() => setCopied(false), 3000);
  }

  async function handleShareStation() {
    const shareUrl = `https://movieradiodb.com/station/${stationSlug}`;
    const shareText = `${stationTitle} (${gameTitle}) — Full Tracklist & Audio Previews`;
    if (typeof navigator !== "undefined" && navigator.share) {
      try {
        await navigator.share({ title: shareText, text: shareText, url: shareUrl });
        return;
      } catch {
        // Fall through to clipboard copy
      }
    }
    await navigator.clipboard.writeText(shareUrl);
    setShared(true);
    setTimeout(() => setShared(false), 3000);
  }

  function triggerDownload(content: string, filename: string, mimeType: string) {
    const blob = new Blob([content], { type: mimeType });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  }

  function handleDownloadM3u() {
    const items =
      tracks.length > 0
        ? tracks
        : tracklistText.split("\n").filter(Boolean).map((line, i) => {
            const [artist, ...rest] = line.split(" - ");
            return {
              order: i + 1,
              artist: rest.length > 0 ? artist : "Original Score",
              title: rest.length > 0 ? rest.join(" - ") : line,
              durationMs: null,
            };
          });

    const lines = ["#EXTM3U", `#PLAYLIST:${stationTitle} (${gameTitle})`];
    for (const item of items) {
      const secs = item.durationMs && item.durationMs > 0 ? Math.floor(item.durationMs / 1000) : -1;
      lines.push(`#EXTINF:${secs},${item.artist} - ${item.title}`);
      lines.push(`${item.artist} - ${item.title}.mp3`);
    }
    triggerDownload(lines.join("\n"), `${stationSlug}.m3u`, "audio/x-mpegurl;charset=utf-8");
  }

  function handleDownloadCsv() {
    const escapeCsv = (val: string) => `"${val.replace(/"/g, '""')}"`;
    const items =
      tracks.length > 0
        ? tracks
        : tracklistText.split("\n").filter(Boolean).map((line, i) => {
            const [artist, ...rest] = line.split(" - ");
            return {
              order: i + 1,
              artist: rest.length > 0 ? artist : "Original Score",
              title: rest.length > 0 ? rest.join(" - ") : line,
              durationMs: null,
            };
          });

    const rows = ["Track Order,Title,Artist,Duration (Seconds),Station,Game"];
    for (const item of items) {
      const secs = item.durationMs && item.durationMs > 0 ? String(Math.floor(item.durationMs / 1000)) : "";
      rows.push(
        [
          String(item.order),
          escapeCsv(item.title),
          escapeCsv(item.artist),
          secs,
          escapeCsv(stationTitle),
          escapeCsv(gameTitle),
        ].join(",")
      );
    }
    triggerDownload(rows.join("\n"), `${stationSlug}.csv`, "text/csv;charset=utf-8");
  }

  async function handleSpotifyExport() {
    setExporting(true);
    setStatusMsg(null);
    try {
      const res = await fetch("/api/spotify/export", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        credentials: "same-origin",
        body: JSON.stringify({ stationSlug }),
      });
      const rawText = await res.text();
      let data: { needsAuth?: boolean; error?: string; playlistUrl?: string; matchedCount?: number; totalCount?: number } = {};
      try {
        data = JSON.parse(rawText);
      } catch {
        setStatusMsg(`Export failed (HTTP ${res.status}): ${rawText.slice(0, 120) || "Unexpected server response"}`);
        return;
      }
      if (res.status === 401 && data.needsAuth) {
        window.location.href = `/api/spotify/login?returnTo=${encodeURIComponent(`/station/${stationSlug}`)}`;
        return;
      }
      if (!res.ok) {
        setStatusMsg(data.error || `Could not export playlist (HTTP ${res.status}).`);
        return;
      }
      setPlaylistUrl(data.playlistUrl || null);
      setStatusMsg(`Saved ${data.matchedCount}/${data.totalCount} tracks to your Spotify library.`);
    } catch (err) {
      setStatusMsg(`Export request failed: ${err instanceof Error ? err.message : "Network error"}`);
    } finally {
      setExporting(false);
    }
  }

  const youtubePlaylistSearch = `https://www.youtube.com/results?search_query=${encodeURIComponent(
    `${gameTitle} ${stationTitle} full radio soundtrack`
  )}`;

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center gap-2.5">
        {officialSpotifyPlaylistId && (<a href={`https://open.spotify.com/playlist/${officialSpotifyPlaylistId}`} target="_blank" rel="noopener noreferrer" className="inline-flex items-center gap-2 rounded-lg bg-emerald-500 px-4 py-2.5 text-sm font-bold text-zinc-950 hover:bg-emerald-400 transition-colors shadow-sm">Official Spotify Playlist ↗</a>)}{spotifyEnabled && (
          <button
            type="button"
            onClick={() => void handleSpotifyExport()}
            disabled={trackCount === 0 || exporting}
            className="inline-flex items-center gap-2 rounded-lg bg-emerald-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-emerald-500 disabled:opacity-40 transition-colors"
          >
            {exporting ? "Creating Spotify Playlist..." : `Save Playlist to Spotify (${trackCount})`}
          </button>
        )}

        <a
          href={appleMusicSearchUrl}
          target="_blank"
          rel="noopener noreferrer nofollow"
          className="inline-flex items-center gap-2 rounded-lg bg-pink-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-pink-500 transition-colors"
        >
          Open in Apple Music
        </a>

        <a
          href={youtubePlaylistSearch}
          target="_blank"
          rel="noopener noreferrer"
          className="inline-flex items-center gap-2 rounded-lg bg-red-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-red-500 transition-colors"
        >
          YouTube Mix
        </a>

        <button
          type="button"
          onClick={() => void handleShareStation()}
          className="inline-flex items-center gap-2 rounded-lg border border-amber-500/50 bg-amber-500/15 px-3.5 py-2.5 text-sm font-semibold text-amber-300 hover:bg-amber-500/25 transition-colors"
        >
          {shared ? "✓ Station Link Copied!" : "Share Station"}
        </button>

        <button
          type="button"
          onClick={() => void handleCopy()}
          disabled={trackCount === 0}
          className="inline-flex items-center gap-2 rounded-lg border border-zinc-700 bg-zinc-900 px-3.5 py-2.5 text-sm font-semibold text-zinc-200 hover:bg-zinc-800 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
        >
          {copied ? `Copied ${trackCount} Tracks!` : "Copy Text"}
        </button>

        <button
          type="button"
          onClick={handleDownloadM3u}
          disabled={trackCount === 0}
          className="inline-flex items-center gap-1.5 rounded-lg border border-zinc-800 bg-zinc-950 px-3 py-2.5 font-mono text-xs font-semibold text-zinc-300 hover:border-zinc-700 hover:text-zinc-100 disabled:opacity-40 transition-colors"
          title="Download standard .M3U playlist file"
        >
          .M3U
        </button>

        <button
          type="button"
          onClick={handleDownloadCsv}
          disabled={trackCount === 0}
          className="inline-flex items-center gap-1.5 rounded-lg border border-zinc-800 bg-zinc-950 px-3 py-2.5 font-mono text-xs font-semibold text-zinc-300 hover:border-zinc-700 hover:text-zinc-100 disabled:opacity-40 transition-colors"
          title="Download structured .CSV tracklist"
        >
          .CSV
        </button>

        <button
          type="button"
          onClick={() => setShowEmbed((prev) => !prev)}
          className="inline-flex items-center gap-1.5 rounded-lg border border-cyan-500/40 bg-cyan-500/10 px-3 py-2.5 font-mono text-xs font-semibold text-cyan-300 hover:bg-cyan-500/20 transition-colors"
          title="Copy OBS / VLC stream URL or blog embed badge"
        >
          {showEmbed ? "Hide Stream / Embed" : "OBS / Embed"}
        </button>
      </div>

      {showEmbed && (
        <div className="rounded-xl border border-zinc-800 bg-zinc-950/90 p-3.5 space-y-2.5 text-xs">
          <div className="font-mono text-[11px] uppercase tracking-wider text-cyan-400">
            Streamer, VLC &amp; Blog Snippets
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-2">
            <button
              type="button"
              onClick={async () => {
                await navigator.clipboard.writeText("https://movieradiodb.com/hart-avenue.m3u");
                setCopiedSnippet("m3u");
                setTimeout(() => setCopiedSnippet(null), 2500);
              }}
              className="text-left p-2.5 rounded-lg border border-zinc-800 bg-zinc-900/80 hover:border-cyan-500/40 transition-colors"
            >
              <div className="font-semibold text-zinc-200">
                {copiedSnippet === "m3u" ? "✓ Copied .M3U Stream URL!" : "Copy 24/7 Live .M3U (OBS / VLC)"}
              </div>
              <div className="font-mono text-[11px] text-zinc-400 truncate mt-0.5">
                https://movieradiodb.com/hart-avenue.m3u
              </div>
            </button>

            <button
              type="button"
              onClick={async () => {
                await navigator.clipboard.writeText(`https://movieradiodb.com/tuner?station=${stationSlug}`);
                setCopiedSnippet("tuner");
                setTimeout(() => setCopiedSnippet(null), 2500);
              }}
              className="text-left p-2.5 rounded-lg border border-zinc-800 bg-zinc-900/80 hover:border-cyan-500/40 transition-colors"
            >
              <div className="font-semibold text-zinc-200">
                {copiedSnippet === "tuner" ? "✓ Copied Live Tuner URL!" : "Copy Interactive Tuner Link"}
              </div>
              <div className="font-mono text-[11px] text-zinc-400 truncate mt-0.5">
                https://movieradiodb.com/tuner?station={stationSlug}
              </div>
            </button>

            <button
              type="button"
              onClick={async () => {
                const badgeHtml = `<a href="https://movieradiodb.com/station/${stationSlug}" target="_blank" rel="noopener"><img src="https://movieradiodb.com/api/og/station/${stationSlug}" alt="${stationTitle} (${gameTitle}) Tracklist" width="600" height="315" /></a>`;
                await navigator.clipboard.writeText(badgeHtml);
                setCopiedSnippet("html");
                setTimeout(() => setCopiedSnippet(null), 2500);
              }}
              className="text-left p-2.5 rounded-lg border border-zinc-800 bg-zinc-900/80 hover:border-cyan-500/40 transition-colors"
            >
              <div className="font-semibold text-zinc-200">
                {copiedSnippet === "html" ? "✓ Copied HTML Card Snippet!" : "Copy Blog / Forum HTML Card"}
              </div>
              <div className="font-mono text-[11px] text-zinc-400 truncate mt-0.5">
                &lt;a href=&quot;.../movieradiodb.com/station/{stationSlug}&quot;&gt;&lt;img ...&gt;&lt;/a&gt;
              </div>
            </button>
          </div>
        </div>
      )}

      {statusMsg && (
        <div className="text-xs text-emerald-400 flex items-center gap-2">
          <span>{statusMsg}</span>
          {playlistUrl && (
            <a
              href={playlistUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="underline font-semibold hover:text-emerald-300"
            >
              Open Playlist &rarr;
            </a>
          )}
        </div>
      )}
    </div>
  );
}
