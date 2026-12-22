"use client";

import React, { useState, useEffect, useRef, useCallback } from "react";
import Link from "next/link";
import { buildCommerceLinks } from "@/lib/monetization";
import { trackUmamiEvent } from "@/lib/umami";

export interface TunerTrack {
  id: number;
  slug: string;
  trackOrder: number;
  title: string;
  artistName: string;
  artistSlug: string | null;
  inGameContext: string | null;
  spotifyTrackId: string | null;
  appleMusicTrackId: string | null;
  appleSearchUrl: string;
}

export interface TunerStation {
  id: number;
  slug: string;
  title: string;
  frequencyMhz: string;
  dialNumber: number;
  gameTitle: string;
  gameSlug: string;
  releaseYear: number | null;
  genreTags: string[];
  inUniverseLocation: string | null;
  loreDescription: string | null;
  djName: string | null;
  djSlug: string | null;
  vaName: string | null;
  liveStreamUrl?: string | null;
  tracks: TunerTrack[];
}

export function RadioTunerClient({
  stations,
  siteName = "GameRadioDB",
  mediaLabel = "In-Game Context",
  entityBasePath = "/game",
  trademarkSubject = "Video game titles",
}: {
  stations: TunerStation[];
  siteName?: string;
  mediaLabel?: string;
  entityBasePath?: string;
  trademarkSubject?: string;
}) {
  const defaultIdx = Math.max(
    0,
    stations.findIndex((s) => s.slug === "hart-avenue-fm")
  );

  const [selectedIndex, setSelectedIndex] = useState(defaultIdx);
  const [trackIndex, setTrackIndex] = useState(0);
  const [isPlaying, setIsPlaying] = useState(false);
  const [tunerShared, setTunerShared] = useState(false);
  const [autoAdvance, setAutoAdvance] = useState(true);
  const [autoRadioShuffle, setAutoRadioShuffle] = useState(true);
  const [staticEnabled, setStaticEnabled] = useState(true);
  const consecutiveSkipsRef = useRef(0);
  const [previewUrl, setPreviewUrl] = useState<string | null>(
    () => stations[defaultIdx]?.liveStreamUrl || null
  );
  const [artworkUrl, setArtworkUrl] = useState<string | null>(null);
  const [statusText, setStatusText] = useState(() => {
    const initial = stations[defaultIdx] || stations[0];
    return initial
      ? `Locked • ${initial.frequencyMhz} (${initial.title}) — Press ▶ Tune to Listen`
      : "Standby — Select a frequency or press Tune & Play";
  });
  const [loadingPreview, setLoadingPreview] = useState(false);

  const audioRef = useRef<HTMLAudioElement | null>(null);
  const audioCtxRef = useRef<AudioContext | null>(null);
  const playStartedAtRef = useRef<number | null>(null);

  const currentStation = stations[selectedIndex] || stations[0];
  const currentTrack = currentStation?.tracks[trackIndex] || currentStation?.tracks[0];

  const playTuningStatic = useCallback(() => {
    if (!staticEnabled || typeof window === "undefined") return;
    try {
      const AudioCtx =
        window.AudioContext ||
        (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext;
      if (!AudioCtx) return;
      if (!audioCtxRef.current) {
        audioCtxRef.current = new AudioCtx();
      }
      const ctx = audioCtxRef.current;
      if (ctx.state === "suspended") {
        ctx.resume();
      }

      const duration = 0.28;
      const bufferSize = Math.floor(ctx.sampleRate * duration);
      const buffer = ctx.createBuffer(1, bufferSize, ctx.sampleRate);
      const data = buffer.getChannelData(0);
      for (let i = 0; i < bufferSize; i++) {
        const env = Math.sin((i / bufferSize) * Math.PI);
        data[i] = (Math.random() * 2 - 1) * env * 0.22;
      }

      const noise = ctx.createBufferSource();
      noise.buffer = buffer;

      const filter = ctx.createBiquadFilter();
      filter.type = "bandpass";
      filter.frequency.value = 1650;
      filter.Q.value = 1.4;

      const gain = ctx.createGain();
      gain.gain.value = 0.18;

      noise.connect(filter);
      filter.connect(gain);
      gain.connect(ctx.destination);
      noise.start();
    } catch {
      // Ignore Web Audio autoplay restrictions before interaction
    }
  }, [staticEnabled]);

  const handleShuffleHop = useCallback(() => {
    if (stations.length === 0) return;
    playTuningStatic();
    const nextStationIdx =
      stations.length > 1
        ? (selectedIndex + 1 + Math.floor(Math.random() * (stations.length - 1))) % stations.length
        : 0;
    const targetSt = stations[nextStationIdx];
    const nextTrackIdx =
      targetSt && !targetSt.liveStreamUrl && targetSt.tracks.length > 0
        ? Math.floor(Math.random() * targetSt.tracks.length)
        : 0;
    setSelectedIndex(nextStationIdx);
    setTrackIndex(nextTrackIdx);
    setIsPlaying(true);
    if (targetSt) {
      setStatusText(`SHUFFLE ON AIR • ${targetSt.frequencyMhz} ${targetSt.title}`);
    }
  }, [stations, selectedIndex, playTuningStatic]);

  const handleNextTrack = useCallback(() => {
    if (autoRadioShuffle) {
      handleShuffleHop();
      return;
    }
    if (!currentStation || currentStation.tracks.length === 0) return;
    playTuningStatic();
    setTrackIndex((prev) => (prev + 1) % currentStation.tracks.length);
  }, [autoRadioShuffle, handleShuffleHop, currentStation, playTuningStatic]);

  const handlePrevTrack = useCallback(() => {
    if (!currentStation || currentStation.tracks.length === 0) return;
    playTuningStatic();
    setTrackIndex((prev) => (prev - 1 + currentStation.tracks.length) % currentStation.tracks.length);
  }, [currentStation, playTuningStatic]);

  useEffect(() => {
    if (!currentStation) return;

    if (currentStation.liveStreamUrl) {
      setLoadingPreview(false);
      setPreviewUrl(currentStation.liveStreamUrl);
      setArtworkUrl(null);
      setStatusText(
        isPlaying
          ? `LIVE ON AIR • ${currentStation.frequencyMhz} ${currentStation.title}`
          : `Locked • ${currentStation.frequencyMhz} (${currentStation.title})`
      );
      return;
    }

    if (!currentTrack) return;
    let cancelled = false;
    setLoadingPreview(true);
    setPreviewUrl(null);
    setArtworkUrl(null);

    const query = encodeURIComponent(`${currentTrack.artistName} ${currentTrack.title}`.trim());
    fetch(`https://itunes.apple.com/search?term=${query}&media=music&entity=song&limit=3`)
      .then((res) => (res.ok ? res.json() : { results: [] }))
      .then((data) => {
        if (cancelled) return;
        const match = (data.results || []).find((item: { previewUrl?: string }) => Boolean(item.previewUrl));
        if (match) {
          consecutiveSkipsRef.current = 0;
          setPreviewUrl(match.previewUrl);
          setArtworkUrl(match.artworkUrl100 || null);
          setStatusText(
            isPlaying
              ? `${autoRadioShuffle ? "SHUFFLE ON AIR" : "ON AIR"} • ${currentStation.frequencyMhz} ${currentStation.title}`
              : `Locked • ${currentStation.frequencyMhz} (${currentTrack.title})`
          );
        } else {
          setPreviewUrl(null);
          if (isPlaying && (autoRadioShuffle || autoAdvance) && consecutiveSkipsRef.current < 5) {
            consecutiveSkipsRef.current += 1;
            setStatusText("Scanning next frequency with live preview...");
            setTimeout(() => {
              if (!cancelled) handleNextTrack();
            }, 900);
          } else {
            consecutiveSkipsRef.current = 0;
            setStatusText("No 30s preview available — use Spotify or Apple Music link below");
          }
        }
      })
      .catch(() => {
        if (!cancelled) {
          setPreviewUrl(null);
          setStatusText("Preview lookup unavailable — open full track on Spotify or Apple Music");
        }
      })
      .finally(() => {
        if (!cancelled) setLoadingPreview(false);
      });

    return () => {
      cancelled = true;
    };
  }, [currentTrack, currentStation, isPlaying, autoRadioShuffle, autoAdvance, handleNextTrack]);

  useEffect(() => {
    const el = audioRef.current;
    if (!el) return;
    if (isPlaying && previewUrl) {
      if (el.src !== previewUrl) {
        el.src = previewUrl;
      }
      el.play().catch(() => {
        setIsPlaying(false);
        setStatusText(`Locked • ${currentStation?.frequencyMhz || "108.0 FM"} — Click ▶ Tune to start audio`);
      });
    } else {
      el.pause();
    }
  }, [isPlaying, previewUrl, currentStation]);

  useEffect(() => {
    if (typeof window === "undefined" || stations.length === 0) return;
    const requested = new URLSearchParams(window.location.search).get("station");
    if (!requested) return;
    const foundIdx = stations.findIndex((s) => s.slug === requested);
    if (foundIdx >= 0) {
      setSelectedIndex(foundIdx);
      setTrackIndex(0);
    }
  }, [stations]);

  const selectStation = useCallback(
    (idx: number) => {
      playTuningStatic();
      setSelectedIndex(idx);
      const st = stations[idx];
      if (st && typeof window !== "undefined") {
        const url = new URL(window.location.href);
        url.searchParams.set("station", st.slug);
        window.history.replaceState({}, "", url.toString());
      }
      const randomStart =
        st && !st.liveStreamUrl && st.tracks.length > 0
          ? Math.floor(Math.random() * st.tracks.length)
          : 0;
      setTrackIndex(randomStart);
      setIsPlaying(true);
    },
    [playTuningStatic, stations]
  );

  const handleShareTunedStation = useCallback(async () => {
    if (!currentStation || typeof window === "undefined") return;
    const shareUrl = `${window.location.origin}/tuner?station=${encodeURIComponent(currentStation.slug)}`;
    const shareText = `Tuned into ${currentStation.frequencyMhz} ${currentStation.title} (${currentStation.gameTitle}) on ${siteName}: ${shareUrl}`;
    if (typeof navigator !== "undefined" && navigator.share) {
      try {
        await navigator.share({
          title: `${currentStation.title} — ${siteName} Live Tuner`,
          text: shareText,
          url: shareUrl,
        });
        return;
      } catch {
        // Fall through to clipboard copy
      }
    }
    try {
      await navigator.clipboard.writeText(shareText);
      setTunerShared(true);
      setTimeout(() => setTunerShared(false), 2500);
    } catch {
      // Fallback ignored
    }
  }, [currentStation, siteName]);

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      const tag = (e.target as HTMLElement | null)?.tagName;
      if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
      if (e.code === "Space") {
        e.preventDefault();
        setIsPlaying((p) => {
          if (!p) playTuningStatic();
          return !p;
        });
      } else if (e.key === "ArrowRight") {
        e.preventDefault();
        selectStation((selectedIndex + 1) % stations.length);
      } else if (e.key === "ArrowLeft") {
        e.preventDefault();
        selectStation((selectedIndex - 1 + stations.length) % stations.length);
      } else if (e.key === "ArrowDown") {
        e.preventDefault();
        handleNextTrack();
      } else if (e.key === "ArrowUp") {
        e.preventDefault();
        handlePrevTrack();
      } else if (e.key.toLowerCase() === "s") {
        setAutoRadioShuffle((prev) => {
          const next = !prev;
          if (next) handleShuffleHop();
          return next;
        });
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [stations.length, selectedIndex, selectStation, handleNextTrack, handlePrevTrack, handleShuffleHop, playTuningStatic]);

  useEffect(() => {
    if (!isPlaying || !currentStation) {
      playStartedAtRef.current = null;
      return;
    }
    if (!playStartedAtRef.current) {
      playStartedAtRef.current = Date.now();
    }
    const hb = setInterval(() => {
      if (document.visibilityState === "visible" && playStartedAtRef.current) {
        const elapsed = Math.round((Date.now() - playStartedAtRef.current) / 1000);
        trackUmamiEvent("listener_heartbeat", {
          player: "fm_tuner",
          station: currentStation.title,
          media: currentStation.gameTitle,
          elapsed_sec: elapsed,
        });
      }
    }, 30000);
    return () => clearInterval(hb);
  }, [isPlaying, currentStation]);

  if (!currentStation) {
    return (
      <div className="p-8 rounded-2xl border border-zinc-800 bg-zinc-900/60 text-zinc-400">
        No radio stations indexed yet.
      </div>
    );
  }

  const dialPercent = Math.min(100, Math.max(0, ((currentStation.dialNumber - 88.0) / 20.0) * 100));
  const isLiveBroadcast = Boolean(currentStation.liveStreamUrl);

  return (
    <div className="space-y-8">
      <audio
        ref={audioRef}
        onPlay={() => {
          trackUmamiEvent("stream_play", {
            player: "fm_tuner",
            station: currentStation.title,
            media: currentStation.gameTitle,
            track: currentTrack?.title || "Live 24/7 Stream",
          });
        }}
        onEnded={() => {
          if (isLiveBroadcast) return;
          if (autoAdvance) {
            handleNextTrack();
          } else {
            setIsPlaying(false);
          }
        }}
      />

      {/* Analog / Digital Receiver Chassis */}
      <div className="rounded-2xl border border-amber-500/30 bg-gradient-to-b from-zinc-900 via-zinc-950 to-zinc-900 p-6 sm:p-8 shadow-2xl shadow-amber-950/20">
        <div className="flex flex-wrap items-center justify-between gap-4 pb-6 border-b border-zinc-800/80">
          <div className="flex items-center gap-3">
            <span
              className={`inline-block w-3 h-3 rounded-full ${
                isPlaying ? "bg-emerald-400 shadow-[0_0_12px_#34d399]" : "bg-amber-500/60"
              }`}
            />
            <span className="font-mono text-xs uppercase tracking-widest text-amber-400">
              {statusText}
            </span>
          </div>

          <div className="flex flex-wrap items-center gap-4 text-xs font-mono text-zinc-400">
            <label className="flex items-center gap-2 cursor-pointer select-none">
              <input
                type="checkbox"
                checked={staticEnabled}
                onChange={(e) => setStaticEnabled(e.target.checked)}
                className="accent-amber-400"
              />
              FM Static FX
            </label>
            <label className="flex items-center gap-2 cursor-pointer select-none">
              <input
                type="checkbox"
                checked={autoAdvance}
                onChange={(e) => setAutoAdvance(e.target.checked)}
                className="accent-amber-400"
              />
              Auto-Scan
            </label>
            <label className="flex items-center gap-2 cursor-pointer select-none text-emerald-300">
              <input
                type="checkbox"
                checked={autoRadioShuffle}
                onChange={(e) => {
                  setAutoRadioShuffle(e.target.checked);
                  if (e.target.checked) handleShuffleHop();
                }}
                className="accent-emerald-400"
              />
              Auto-Radio Shuffle
            </label>
            <button
              type="button"
              onClick={handleShuffleHop}
              className="px-2.5 py-1 rounded-md bg-emerald-500/15 hover:bg-emerald-500/25 border border-emerald-500/40 text-emerald-300 font-semibold transition-colors"
              title="Jump to a random station and track (Shortcut: S)"
            >
              ⇄ Shuffle Dial
            </button>
            <button
              type="button"
              onClick={() => void handleShareTunedStation()}
              className="px-2.5 py-1 rounded-md bg-amber-500/15 hover:bg-amber-500/25 border border-amber-500/40 text-amber-300 font-semibold transition-colors"
              title="Share direct link to this tuned frequency"
            >
              {tunerShared ? "✓ Dial Link Copied!" : "Share Station"}
            </button>
          </div>
        </div>

        {/* Glowing Frequency Dial Scale */}
        <div className="my-6 p-4 rounded-xl bg-black/70 border border-zinc-800 relative overflow-hidden">
          <div className="flex justify-between font-mono text-[11px] text-zinc-500 mb-2">
            <span>88.0</span>
            <span>92.0</span>
            <span>96.0</span>
            <span>100.0</span>
            <span>104.0</span>
            <span className="text-cyan-400 font-semibold">108.0 MHz</span>
          </div>
          <div className="relative h-8 flex items-center">
            <div className="w-full h-1.5 bg-zinc-800 rounded-full relative">
              {stations.map((st, idx) => {
                const pos = Math.min(100, Math.max(0, ((st.dialNumber - 88.0) / 20.0) * 100));
                const active = idx === selectedIndex;
                const isFlagship = Boolean(st.liveStreamUrl);
                return (
                  <button
                    key={st.id}
                    type="button"
                    onClick={() => selectStation(idx)}
                    title={`${st.frequencyMhz} — ${st.title} (${st.gameTitle})`}
                    style={{ left: `${pos}%` }}
                    className={`-translate-x-1/2 -translate-y-1/2 top-1/2 absolute w-3 h-3 rounded-full transition-transform ${
                      active
                        ? isFlagship
                          ? "bg-cyan-400 scale-150 ring-4 ring-cyan-400/35 z-20"
                          : "bg-amber-400 scale-150 ring-4 ring-amber-400/30 z-20"
                        : isFlagship
                        ? "bg-cyan-500 hover:bg-cyan-300 z-10"
                        : "bg-zinc-600 hover:bg-amber-300 z-10"
                    }`}
                  />
                );
              })}
            </div>
            {/* Tuning Needle */}
            <div
              style={{ left: `${dialPercent}%` }}
              className="absolute top-0 bottom-0 w-0.5 bg-red-500 shadow-[0_0_10px_#ef4444] transition-all duration-300 pointer-events-none"
            />
          </div>
        </div>

        {/* Active Station & Now Playing Readout */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-center">
          <div className="lg:col-span-7 space-y-3">
            <div className="flex flex-wrap items-center gap-2.5">
              <span
                className={`px-2.5 py-1 rounded font-mono text-sm font-bold border ${
                  isLiveBroadcast
                    ? "bg-cyan-500/15 border-cyan-500/40 text-cyan-300"
                    : "bg-amber-500/15 border-amber-500/40 text-amber-300"
                }`}
              >
                {currentStation.frequencyMhz}
              </span>
              {isLiveBroadcast ? (
                <span className="text-sm font-medium text-cyan-300">
                  {currentStation.gameTitle}
                </span>
              ) : (
                <Link
                  href={`${entityBasePath}/${currentStation.gameSlug}`}
                  className="text-sm font-medium text-zinc-400 hover:text-amber-400 transition-colors"
                >
                  {currentStation.gameTitle} {currentStation.releaseYear ? `(${currentStation.releaseYear})` : ""}
                </Link>
              )}
            </div>

            <h2 className="text-2xl sm:text-3xl font-bold text-zinc-100">
              {isLiveBroadcast ? (
                <span>{currentStation.title}</span>
              ) : (
                <Link href={`/station/${currentStation.slug}`} className="hover:text-amber-400 transition-colors">
                  {currentStation.title}
                </Link>
              )}
            </h2>

            {currentStation.djName && (
              <p className="text-sm text-zinc-400">
                Hosted by{" "}
                {currentStation.djSlug ? (
                  <Link href={`/dj/${currentStation.djSlug}`} className="text-amber-300 hover:underline font-medium">
                    {currentStation.djName}
                  </Link>
                ) : (
                  <span className="text-cyan-300 font-medium">{currentStation.djName}</span>
                )}
                {currentStation.vaName && currentStation.vaName !== currentStation.djName
                  ? ` (voiced by ${currentStation.vaName})`
                  : ""}
              </p>
            )}

            {currentStation.loreDescription && (
              <p className="text-sm text-zinc-400 leading-relaxed">{currentStation.loreDescription}</p>
            )}

            <div className="flex flex-wrap gap-2 pt-1">
              {currentStation.genreTags.map((tag) => (
                <span
                  key={tag}
                  className="px-2.5 py-0.5 rounded-full text-xs bg-zinc-800/90 text-zinc-300 border border-zinc-700/70"
                >
                  {tag}
                </span>
              ))}
            </div>
          </div>

          {/* Now Playing Track Card & Transport Controls */}
          <div className="lg:col-span-5 rounded-xl border border-zinc-800 bg-zinc-900/90 p-5 space-y-4">
            <div className="flex items-center gap-4">
              {artworkUrl ? (
                <img
                  src={artworkUrl}
                  alt={currentTrack?.title || "Album art"}
                  className="w-16 h-16 rounded-lg object-cover border border-zinc-700 shrink-0"
                />
              ) : (
                <div
                  className={`w-16 h-16 rounded-lg border flex items-center justify-center font-mono text-xs shrink-0 ${
                    isLiveBroadcast
                      ? "bg-cyan-950/60 border-cyan-500/40 text-cyan-300 font-bold"
                      : "bg-zinc-800 border-zinc-700 text-amber-400"
                  }`}
                >
                  {isLiveBroadcast ? "108.0" : "FM"}
                </div>
              )}

              <div className="min-w-0 flex-1">
                <div className="font-mono text-[11px] uppercase tracking-wider text-zinc-500">
                  {isLiveBroadcast
                    ? "Live365 Station A33857 • 24/7 Broadcast"
                    : `Track ${trackIndex + 1} of ${currentStation.tracks.length}`}
                </div>
                {isLiveBroadcast ? (
                  <>
                    <div className="font-semibold text-cyan-300 truncate">
                      Hart Avenue FM — Live 24/7 Stream
                    </div>
                    <p className="text-sm text-zinc-400 truncate">Coastal Synthwave, Indie Electronic &amp; Night Drive</p>
                  </>
                ) : currentTrack ? (
                  <>
                    <Link
                      href={`/song/${currentTrack.slug}`}
                      className="block font-semibold text-zinc-100 hover:text-amber-400 truncate transition-colors"
                    >
                      {currentTrack.title}
                    </Link>
                    <p className="text-sm text-zinc-400 truncate">{currentTrack.artistName}</p>
                  </>
                ) : (
                  <p className="text-sm text-zinc-400">No tracks listed</p>
                )}
              </div>
            </div>

            {currentTrack?.inGameContext && (
              <p
                className={`text-xs rounded-lg px-3 py-2 border ${
                  isLiveBroadcast
                    ? "text-cyan-200/90 bg-cyan-500/10 border-cyan-500/20"
                    : "text-amber-300/90 bg-amber-500/10 border-amber-500/20"
                }`}
              >
                {isLiveBroadcast ? currentTrack.inGameContext : `${mediaLabel}: ${currentTrack.inGameContext}`}
              </p>
            )}

            {/* Transport Buttons */}
            <div className="grid grid-cols-4 gap-2">
              <button
                type="button"
                onClick={() => selectStation((selectedIndex - 1 + stations.length) % stations.length)}
                className="px-2.5 py-2 rounded-lg bg-zinc-800 hover:bg-zinc-700 text-xs font-mono text-zinc-200 transition-colors"
              >
                ◀ Dial
              </button>
              <button
                type="button"
                onClick={handlePrevTrack}
                className="px-2.5 py-2 rounded-lg bg-zinc-800 hover:bg-zinc-700 text-xs font-mono text-zinc-200 transition-colors"
              >
                ⏮ Prev
              </button>
              <button
                type="button"
                onClick={() => {
                  const next = !isPlaying;
                  if (next) {
                    playTuningStatic();
                    const el = audioRef.current;
                    const src = currentStation.liveStreamUrl || previewUrl;
                    if (el && src) {
                      if (el.src !== src) el.src = src;
                      el.play().catch(() => {});
                    }
                  } else if (audioRef.current) {
                    audioRef.current.pause();
                  }
                  setIsPlaying(next);
                }}
                disabled={loadingPreview}
                className={`px-2.5 py-2 rounded-lg font-bold text-xs font-mono transition-colors disabled:opacity-50 ${
                  isLiveBroadcast
                    ? "bg-cyan-400 hover:bg-cyan-300 text-zinc-950"
                    : "bg-amber-500 hover:bg-amber-400 text-zinc-950"
                }`}
              >
                {loadingPreview ? "..." : isPlaying ? "❚❚ Pause" : "▶ Tune"}
              </button>
              <button
                type="button"
                onClick={handleNextTrack}
                className="px-2.5 py-2 rounded-lg bg-zinc-800 hover:bg-zinc-700 text-xs font-mono text-zinc-200 transition-colors"
              >
                Next ⏭
              </button>
            </div>

            {/* External Streaming & Collector Links (Archive tracks only) */}
            {!isLiveBroadcast &&
              currentTrack &&
              (() => {
                const trackCommerce = buildCommerceLinks(`${currentTrack.artistName} ${currentTrack.title}`);
                const ostCommerce = buildCommerceLinks(`${currentStation.gameTitle} soundtrack vinyl`);
                return (
                  <div className="space-y-2 pt-1">
                    <div className="flex items-center gap-2">
                      <a
                        href={
                          currentTrack.spotifyTrackId
                            ? `https://open.spotify.com/track/${currentTrack.spotifyTrackId}`
                            : `https://open.spotify.com/search/${encodeURIComponent(`${currentTrack.artistName} ${currentTrack.title}`)}`
                        }
                        target="_blank"
                        rel="noopener noreferrer"
                        className="flex-1 text-center px-3 py-2 rounded-lg bg-emerald-500/15 hover:bg-emerald-500/25 border border-emerald-500/30 text-xs font-medium text-emerald-300 transition-colors"
                      >
                        Open in Spotify
                      </a>
                      <a
                        href={currentTrack.appleSearchUrl}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="flex-1 text-center px-3 py-2 rounded-lg bg-pink-500/15 hover:bg-pink-500/25 border border-pink-500/30 text-xs font-medium text-pink-300 transition-colors"
                      >
                        Apple Music
                      </a>
                    </div>
                    <div className="flex items-center gap-2">
                      <a
                        href={ostCommerce.amazonUrl}
                        target="_blank"
                        rel="noopener noreferrer nofollow sponsored"
                        className="flex-1 text-center px-2.5 py-1.5 rounded-lg bg-amber-500/15 hover:bg-amber-500/25 border border-amber-500/30 text-[11px] font-semibold text-amber-300 transition-colors"
                      >
                        OST Vinyl on Amazon ↗
                      </a>
                      <a
                        href={trackCommerce.discogsUrl}
                        target="_blank"
                        rel="noopener noreferrer nofollow sponsored"
                        className="flex-1 text-center px-2.5 py-1.5 rounded-lg bg-cyan-500/15 hover:bg-cyan-500/25 border border-cyan-500/30 text-[11px] font-semibold text-cyan-300 transition-colors"
                      >
                        Track on Discogs ↗
                      </a>
                    </div>
                  </div>
                );
              })()}
          </div>
        </div>
      </div>

      {/* Station Presets Grid */}
      <section className="space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-lg font-bold text-zinc-100">FM Station Presets ({stations.length} Dials)</h3>
          <span className="text-xs font-mono text-zinc-500">Keys: ←/→ Dial • ↑/↓ Track • Space Play • S Shuffle</span>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
          {stations.map((st, idx) => {
            const active = idx === selectedIndex;
            const isFlagship = Boolean(st.liveStreamUrl);
            return (
              <button
                key={st.id}
                type="button"
                onClick={() => selectStation(idx)}
                className={`text-left p-4 rounded-xl border transition-all ${
                  active
                    ? isFlagship
                      ? "border-cyan-400 bg-cyan-500/10 shadow-lg shadow-cyan-950/20"
                      : "border-amber-400 bg-amber-500/10 shadow-lg shadow-amber-950/20"
                    : isFlagship
                    ? "border-cyan-500/40 bg-cyan-950/20 hover:border-cyan-400"
                    : "border-zinc-800/90 bg-zinc-900/50 hover:border-zinc-700 hover:bg-zinc-900"
                }`}
              >
                <div className="flex items-center justify-between gap-2 mb-1">
                  <span className={`font-mono text-xs font-bold ${isFlagship ? "text-cyan-300" : "text-amber-400"}`}>
                    {st.frequencyMhz}
                  </span>
                  <span className="font-mono text-[11px] text-zinc-500">
                    {isFlagship ? "LIVE 24/7" : `${st.tracks.length} tracks`}
                  </span>
                </div>
                <div className="font-semibold text-zinc-100 truncate">{st.title}</div>
                <div className="text-xs text-zinc-400 truncate mt-0.5">{st.gameTitle}</div>
              </button>
            );
          })}
        </div>
      </section>

      {/* Active Station Full Tracklist (Archive stations) */}
      {!isLiveBroadcast && (
        <section className="rounded-2xl border border-zinc-800/90 bg-zinc-900/40 overflow-hidden">
          <div className="px-6 py-4 border-b border-zinc-800 flex items-center justify-between">
            <h3 className="font-bold text-zinc-100">
              {currentStation.title} — Broadcast Playlist
            </h3>
            <Link
              href={`/station/${currentStation.slug}`}
              className="text-xs text-amber-400 hover:underline font-mono"
            >
              Full Station Archive →
            </Link>
          </div>
          <div className="divide-y divide-zinc-800/70">
            {currentStation.tracks.map((tr, idx) => {
              const active = idx === trackIndex;
              return (
                <div
                  key={tr.id}
                  className={`px-6 py-3 flex items-center justify-between gap-4 ${
                    active ? "bg-amber-500/10" : "hover:bg-zinc-800/40"
                  }`}
                >
                  <button
                    type="button"
                    onClick={() => {
                      playTuningStatic();
                      setTrackIndex(idx);
                      setIsPlaying(true);
                    }}
                    className="flex items-center gap-3 text-left min-w-0 flex-1"
                  >
                    <span className="font-mono text-xs text-zinc-500 w-6 shrink-0">
                      {active && isPlaying ? "▶" : String(tr.trackOrder).padStart(2, "0")}
                    </span>
                    <div className="min-w-0">
                      <div className={`text-sm font-medium truncate ${active ? "text-amber-300" : "text-zinc-100"}`}>
                        {tr.title}
                      </div>
                      <div className="text-xs text-zinc-400 truncate">{tr.artistName}</div>
                    </div>
                  </button>
                  <Link
                    href={`/song/${tr.slug}`}
                    className="text-xs font-mono text-zinc-500 hover:text-amber-400 shrink-0"
                  >
                    Metadata
                  </Link>
                </div>
              );
            })}
          </div>
        </section>
      )}

      {/* Trademark & Copyright Nominative Fair Use Notice */}
      <div className="rounded-xl border border-zinc-800/80 bg-zinc-950/80 p-4 text-xs text-zinc-500 leading-relaxed">
        <strong className="text-zinc-400">Trademark &amp; Copyright Notice:</strong> {trademarkSubject}, radio station names, call signs, and fictional DJ characters are trademarks and copyrights of their respective publishers and studios, referenced here strictly for editorial and archival identification. {siteName} hosts zero copyrighted audio files; 30-second song previews stream directly from Apple&apos;s official iTunes Preview CDN with outbound links to licensed streaming services. See our{" "}
        <Link href="/dmca" className="text-zinc-400 underline hover:text-amber-400">
          DMCA &amp; Metadata Policy
        </Link>{" "}
        and{" "}
        <Link href="/affiliate-disclosure" className="text-zinc-400 underline hover:text-amber-400">
          Affiliate Disclosure
        </Link>
        .
      </div>
    </div>
  );
}
