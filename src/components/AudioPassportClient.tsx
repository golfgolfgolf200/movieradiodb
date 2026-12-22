"use client";

import React, { useState, useMemo, useRef, useEffect, useCallback } from "react";
import Link from "next/link";

export interface PassportCollection {
  id: number;
  slug: string;
  title: string;
  collectionType: string;
  frequencyMhz: string | null;
  gameTitle: string;
  gameSlug: string;
  releaseYear: number | null;
  genreTags: string[];
  trackCount: number;
}

function deriveAudioPersona(selected: PassportCollection[]): { title: string; subtitle: string } {
  if (selected.length === 0) {
    return {
      title: "Unassigned Listener",
      subtitle: "Select 1 to 5 stations or soundtracks to decode your broadcast persona",
    };
  }

  const tags = selected.flatMap((s) => s.genreTags.map((t) => t.toLowerCase()));
  const types = selected.map((s) => s.collectionType);

  const hasChiptune = types.includes("chiptune") || tags.some((t) => t.includes("chiptune") || t.includes("16-bit") || t.includes("spc700"));
  const hasSynth = tags.some((t) => t.includes("synth") || t.includes("1980s") || t.includes("new wave") || t.includes("cyberpunk"));
  const hasSwing = tags.some((t) => t.includes("swing") || t.includes("1940s") || t.includes("1950s") || t.includes("jazz"));
  const hasMetal = tags.some((t) => t.includes("metal") || t.includes("punk") || t.includes("industrial") || t.includes("rock"));
  const hasOrchestral = tags.some((t) => t.includes("orchestral") || t.includes("fantasy") || t.includes("choral"));

  if (hasSwing && hasMetal) {
    return {
      title: "Wasteland Chrome Nomad",
      subtitle: "Equally at home tuned to pre-war atomic swing and high-voltage highway rock",
    };
  }
  if (hasChiptune) {
    return {
      title: "Sound-Chip Archaeologist",
      subtitle: "Dedicated curator of classic hardware synthesizers and iconic boss leitmotifs",
    };
  }
  if (hasSynth) {
    return {
      title: "Midnight Neon Cruiser",
      subtitle: "Locked onto 1980s FM frequencies, synthwave highways, and Night City airwaves",
    };
  }
  if (hasSwing) {
    return {
      title: "Atomic Dial Wanderer",
      subtitle: "Tuned to mid-century jazz, swing broadcasts, and post-apocalyptic radio towers",
    };
  }
  if (hasMetal) {
    return {
      title: "High-Octane Arena Headbanger",
      subtitle: "Fueled by skate-punk dials, chrome rock, and boss-fight industrial riffs",
    };
  }
  if (hasOrchestral) {
    return {
      title: "Symphonic Realm Explorer",
      subtitle: "Guided by sweeping orchestral suites, choral themes, and atmospheric world scores",
    };
  }
  return {
    title: "Eclectic Broadcast Collector",
    subtitle: "Cross-genre crate digger spanning open-world radio dials and original scores",
  };
}

function drawRoundedRect(
  ctx: CanvasRenderingContext2D,
  x: number,
  y: number,
  w: number,
  h: number,
  r: number
) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.lineTo(x + w - r, y);
  ctx.quadraticCurveTo(x + w, y, x + w, y + r);
  ctx.lineTo(x + w, y + h - r);
  ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  ctx.lineTo(x + r, y + h);
  ctx.quadraticCurveTo(x, y + h, x, y + h - r);
  ctx.lineTo(x, y + r);
  ctx.quadraticCurveTo(x, y, x + r, y);
  ctx.closePath();
}

export function AudioPassportClient({
  collections,
  initialName,
  initialSlugs,
}: {
  collections: PassportCollection[];
  initialName: string;
  initialSlugs: string[];
}) {
  const [callsign, setCallsign] = useState(initialName || "PLAYER ONE");
  const [selectedSlugs, setSelectedSlugs] = useState<string[]>(() => {
    const valid = initialSlugs.filter((slug) => collections.some((c) => c.slug === slug)).slice(0, 5);
    if (valid.length > 0) return valid;
    const defaults = [
      "k-dst-san-andreas",
      "galaxy-news-radio-fallout-3",
      "body-heat-radio-cyberpunk-2077",
      "flash-fm-vice-city",
      "skyrim-original-game-soundtrack",
    ].filter((slug) => collections.some((c) => c.slug === slug));
    return defaults.length > 0 ? defaults : collections.slice(0, 4).map((c) => c.slug);
  });
  const [search, setSearch] = useState("");
  const [typeFilter, setTypeFilter] = useState<"all" | "radio_station" | "ost" | "chiptune">("all");
  const [copied, setCopied] = useState(false);
  const [challenged, setChallenged] = useState(false);

  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  const selectedCollections = useMemo(
    () =>
      selectedSlugs
        .map((slug) => collections.find((c) => c.slug === slug))
        .filter((c): c is PassportCollection => Boolean(c)),
    [selectedSlugs, collections]
  );

  const persona = useMemo(() => deriveAudioPersona(selectedCollections), [selectedCollections]);

  const topGenres = useMemo(() => {
    const counts = new Map<string, number>();
    for (const item of selectedCollections) {
      for (const tag of item.genreTags) {
        counts.set(tag, (counts.get(tag) || 0) + 1);
      }
    }
    return Array.from(counts.entries())
      .sort((a, b) => b[1] - a[1])
      .slice(0, 4)
      .map(([tag]) => tag);
  }, [selectedCollections]);

  const filteredCollections = useMemo(() => {
    const q = search.trim().toLowerCase();
    return collections.filter((c) => {
      if (typeFilter !== "all" && c.collectionType !== typeFilter) return false;
      if (!q) return true;
      return (
        c.title.toLowerCase().includes(q) ||
        c.gameTitle.toLowerCase().includes(q) ||
        c.genreTags.some((t) => t.toLowerCase().includes(q))
      );
    });
  }, [collections, search, typeFilter]);

  const toggleSlug = (slug: string) => {
    setSelectedSlugs((prev) => {
      if (prev.includes(slug)) {
        return prev.filter((s) => s !== slug);
      }
      if (prev.length >= 5) {
        return [...prev.slice(1), slug];
      }
      return [...prev, slug];
    });
  };

  // Sync URL query parameters cleanly without full page reload
  useEffect(() => {
    if (typeof window === "undefined") return;
    const params = new URLSearchParams();
    const cleanName = callsign.trim();
    if (cleanName && cleanName !== "PLAYER ONE") {
      params.set("name", cleanName.slice(0, 28));
    }
    if (selectedSlugs.length > 0) {
      params.set("picks", selectedSlugs.join(","));
    }
    const qs = params.toString();
    const nextUrl = qs ? `${window.location.pathname}?${qs}` : window.location.pathname;
    window.history.replaceState(null, "", nextUrl);
  }, [callsign, selectedSlugs]);

  // Render crisp 1200x630 PNG Passport Card on HTML5 Canvas
  const renderCanvas = useCallback(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const W = 1200;
    const H = 630;
    canvas.width = W;
    canvas.height = H;

    // Background gradient
    const bgGrad = ctx.createLinearGradient(0, 0, W, H);
    bgGrad.addColorStop(0, "#09090b");
    bgGrad.addColorStop(0.5, "#111115");
    bgGrad.addColorStop(1, "#09090b");
    ctx.fillStyle = bgGrad;
    ctx.fillRect(0, 0, W, H);

    // Subtle grid lines
    ctx.strokeStyle = "rgba(251, 191, 36, 0.05)";
    ctx.lineWidth = 1;
    for (let x = 40; x < W; x += 40) {
      ctx.beginPath();
      ctx.moveTo(x, 0);
      ctx.lineTo(x, H);
      ctx.stroke();
    }
    for (let y = 40; y < H; y += 40) {
      ctx.beginPath();
      ctx.moveTo(0, y);
      ctx.lineTo(W, y);
      ctx.stroke();
    }

    // Outer metallic amber border
    drawRoundedRect(ctx, 24, 24, W - 48, H - 48, 20);
    ctx.strokeStyle = "rgba(251, 191, 36, 0.45)";
    ctx.lineWidth = 2;
    ctx.stroke();

    // Header Radio Icon
    drawRoundedRect(ctx, 56, 52, 42, 34, 6);
    ctx.strokeStyle = "#fbbf24";
    ctx.lineWidth = 2.5;
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(70, 69, 6, 0, Math.PI * 2);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(83, 62);
    ctx.lineTo(90, 62);
    ctx.moveTo(83, 69);
    ctx.lineTo(90, 69);
    ctx.moveTo(83, 76);
    ctx.lineTo(90, 76);
    ctx.stroke();

    // Brand Wordmark
    ctx.font = "bold 24px monospace";
    ctx.fillStyle = "#f4f4f5";
    ctx.fillText("GAMERADIO", 112, 77);
    ctx.fillStyle = "#fbbf24";
    ctx.fillText("DB", 256, 77);

    // Passport Stamp Badge (top-right)
    drawRoundedRect(ctx, W - 340, 50, 284, 38, 8);
    ctx.fillStyle = "rgba(251, 191, 36, 0.12)";
    ctx.fill();
    ctx.strokeStyle = "rgba(251, 191, 36, 0.4)";
    ctx.lineWidth = 1.5;
    ctx.stroke();
    ctx.font = "bold 14px monospace";
    ctx.fillStyle = "#fcd34d";
    ctx.fillText("OFFICIAL AUDIO PASSPORT • 2026", W - 322, 74);

    // Left Column: Listener Callsign & Persona
    ctx.font = "bold 13px monospace";
    ctx.fillStyle = "#a1a1aa";
    ctx.fillText("LISTENER CALLSIGN", 56, 134);

    const displayCallsign = (callsign.trim() || "PLAYER ONE").toUpperCase().slice(0, 24);
    ctx.font = "bold 40px sans-serif";
    ctx.fillStyle = "#ffffff";
    ctx.fillText(displayCallsign, 56, 178);

    ctx.font = "bold 13px monospace";
    ctx.fillStyle = "#fbbf24";
    ctx.fillText("BROADCAST ARCHETYPE", 56, 224);

    ctx.font = "bold 26px sans-serif";
    ctx.fillStyle = "#fde68a";
    ctx.fillText(persona.title, 56, 258);

    // Wrap persona subtitle
    ctx.font = "16px sans-serif";
    ctx.fillStyle = "#a1a1aa";
    const words = persona.subtitle.split(" ");
    let line = "";
    let lineY = 288;
    for (const word of words) {
      const test = line ? `${line} ${word}` : word;
      if (ctx.measureText(test).width > 430) {
        ctx.fillText(line, 56, lineY);
        line = word;
        lineY += 24;
      } else {
        line = test;
      }
    }
    if (line) ctx.fillText(line, 56, lineY);

    // Genre Pills on Left
    ctx.font = "bold 13px monospace";
    ctx.fillStyle = "#a1a1aa";
    ctx.fillText("SIGNATURE FREQUENCIES & GENRES", 56, 376);

    let pillX = 56;
    let pillY = 394;
    ctx.font = "bold 14px monospace";
    for (const tag of topGenres) {
      const w = ctx.measureText(tag).width + 24;
      if (pillX + w > 490) {
        pillX = 56;
        pillY += 38;
      }
      drawRoundedRect(ctx, pillX, pillY, w, 30, 15);
      ctx.fillStyle = "rgba(39, 39, 42, 0.9)";
      ctx.fill();
      ctx.strokeStyle = "rgba(113, 113, 122, 0.6)";
      ctx.lineWidth = 1;
      ctx.stroke();
      ctx.fillStyle = "#e4e4e7";
      ctx.fillText(tag, pillX + 12, pillY + 20);
      pillX += w + 10;
    }

    // Track total stat box
    const totalTracks = selectedCollections.reduce((sum, c) => sum + c.trackCount, 0);
    drawRoundedRect(ctx, 56, 486, 430, 64, 12);
    ctx.fillStyle = "rgba(24, 24, 27, 0.95)";
    ctx.fill();
    ctx.strokeStyle = "rgba(63, 63, 70, 0.8)";
    ctx.stroke();

    ctx.font = "bold 13px monospace";
    ctx.fillStyle = "#a1a1aa";
    ctx.fillText("CURATED ROTATION", 76, 512);
    ctx.font = "bold 18px monospace";
    ctx.fillStyle = "#34d399";
    ctx.fillText(`${selectedCollections.length} STATIONS / OSTS  •  ${totalTracks} INDEXED TRACKS`, 76, 536);

    // Right Column: Top 5 Selected Stations / OSTs
    ctx.font = "bold 13px monospace";
    ctx.fillStyle = "#fbbf24";
    ctx.fillText("TOP BROADCAST PRESETS", 530, 134);

    selectedCollections.slice(0, 5).forEach((item, idx) => {
      const cardY = 152 + idx * 80;
      drawRoundedRect(ctx, 530, cardY, 614, 68, 12);
      ctx.fillStyle = "rgba(24, 24, 27, 0.92)";
      ctx.fill();
      ctx.strokeStyle = idx === 0 ? "rgba(251, 191, 36, 0.55)" : "rgba(63, 63, 70, 0.8)";
      ctx.lineWidth = idx === 0 ? 1.5 : 1;
      ctx.stroke();

      // Rank badge
      ctx.font = "bold 18px monospace";
      ctx.fillStyle = idx === 0 ? "#fbbf24" : "#71717a";
      ctx.fillText(`0${idx + 1}`, 550, cardY + 40);

      // Station / OST Title
      ctx.font = "bold 19px sans-serif";
      ctx.fillStyle = "#f4f4f5";
      const titleText = item.title.length > 36 ? `${item.title.slice(0, 35)}…` : item.title;
      ctx.fillText(titleText, 594, cardY + 30);

      // Game & Frequency Subtitle
      ctx.font = "14px sans-serif";
      ctx.fillStyle = "#a1a1aa";
      const sub = `${item.gameTitle}${item.frequencyMhz ? ` • ${item.frequencyMhz}` : ""}`;
      const subText = sub.length > 52 ? `${sub.slice(0, 51)}…` : sub;
      ctx.fillText(subText, 594, cardY + 52);

      // Right pill
      const badgeLabel = item.collectionType === "radio_station" ? "FM DIAL" : item.collectionType === "chiptune" ? "CHIPTUNE" : "OST";
      ctx.font = "bold 11px monospace";
      ctx.fillStyle = "#fbbf24";
      ctx.fillText(badgeLabel, 1072, cardY + 38);
    });

    // Footer Attribution & Fair-Use Line
    ctx.font = "12px monospace";
    ctx.fillStyle = "#71717a";
    ctx.fillText(
      "movieradiodb.com/passport  •  Editorial metadata archive; game & station names belong to their respective owners.",
      56,
      H - 38
    );
  }, [callsign, persona, topGenres, selectedCollections]);

  useEffect(() => {
    renderCanvas();
  }, [renderCanvas]);

  const handleDownloadPng = () => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    renderCanvas();
    const link = document.createElement("a");
    const safeName = (callsign.trim() || "gamer").toLowerCase().replace(/[^a-z0-9]+/g, "-");
    link.download = `movieradiodb-passport-${safeName}.png`;
    link.href = canvas.toDataURL("image/png");
    link.click();
  };

  const handleCopyShareLink = async () => {
    if (typeof window === "undefined") return;
    const topNames = selectedCollections.slice(0, 3).map((c) => c.title).join(" • ");
    const postText = topNames
      ? `My ${callsign.trim() || "PLAYER ONE"} MovieRadioDB Audio Passport (${persona.title}): ${topNames} — ${window.location.href}`
      : `Build your shareable MovieRadioDB Audio Passport card: ${window.location.href}`;
    if (typeof navigator !== "undefined" && navigator.share) {
      try {
        await navigator.share({
          title: `${callsign.trim() || "PLAYER ONE"}'s MovieRadioDB Audio Passport`,
          text: postText,
          url: window.location.href,
        });
        return;
      } catch {
        // Fall through to clipboard copy
      }
    }
    try {
      await navigator.clipboard.writeText(postText);
      setCopied(true);
      setTimeout(() => setCopied(false), 2500);
    } catch {
      // Fallback ignored
    }
  };

  const handleChallengeFriend = async () => {
    if (typeof window === "undefined") return;
    const topNames = selectedCollections.slice(0, 3).map((c) => c.title).join(", ");
    const challengeMsg = `My MovieRadioDB Broadcast Archetype is "${persona.title}" (${topNames}). Pick your Top 5 game radio stations & compare: ${window.location.href}`;
    try {
      await navigator.clipboard.writeText(challengeMsg);
      setChallenged(true);
      setTimeout(() => setChallenged(false), 3000);
    } catch {
      // Fallback ignored
    }
  };

  return (
    <div className="space-y-8">
      {/* Live PNG Card Preview & Actions */}
      <div className="rounded-2xl border border-zinc-800 bg-zinc-900/60 p-5 sm:p-6 space-y-5">
        <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
          <div className="space-y-1.5 flex-1 max-w-md">
            <label htmlFor="passport-callsign" className="block font-mono text-xs uppercase tracking-wider text-zinc-400">
              Your Gamer Tag / Listener Callsign
            </label>
            <input
              id="passport-callsign"
              type="text"
              maxLength={24}
              value={callsign}
              onChange={(e) => setCallsign(e.target.value)}
              placeholder="PLAYER ONE"
              className="w-full px-3.5 py-2 rounded-lg bg-zinc-950 border border-zinc-700 text-zinc-100 font-mono text-sm focus:outline-none focus:border-amber-400"
            />
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <button
              type="button"
              onClick={handleDownloadPng}
              disabled={selectedCollections.length === 0}
              className="px-4 py-2.5 rounded-lg bg-amber-500 hover:bg-amber-400 text-zinc-950 font-bold text-sm transition-colors disabled:opacity-50"
            >
              Download PNG Card (1200×630)
            </button>
            <button
              type="button"
              onClick={handleCopyShareLink}
              className="px-4 py-2.5 rounded-lg bg-zinc-800 hover:bg-zinc-700 border border-zinc-700 text-zinc-100 font-medium text-sm transition-colors"
            >
              {copied ? "✓ Social Card Post Copied!" : "Share Passport Card"}
            </button>
            <button
              type="button"
              onClick={handleChallengeFriend}
              disabled={selectedCollections.length === 0}
              className="px-4 py-2.5 rounded-lg bg-emerald-600/20 hover:bg-emerald-600/30 border border-emerald-500/40 text-emerald-300 font-semibold text-sm transition-colors disabled:opacity-50"
            >
              {challenged ? "✓ Challenge Prompt Copied!" : "Challenge a Friend"}
            </button>
          </div>
        </div>

        {/* Responsive Canvas Wrapper */}
        <div className="rounded-xl overflow-hidden border border-zinc-800 bg-zinc-950 shadow-2xl">
          <canvas ref={canvasRef} className="w-full h-auto block" />
        </div>

        {/* Selected Picks Quick Links */}
        {selectedCollections.length > 0 && (
          <div className="flex flex-wrap items-center gap-2 pt-1">
            <span className="text-xs font-mono text-zinc-500">Explore Selected Archives:</span>
            {selectedCollections.map((item) => (
              <Link
                key={item.slug}
                href={`/station/${item.slug}`}
                className="px-2.5 py-1 rounded-md bg-zinc-800/90 hover:bg-zinc-700 text-xs text-amber-300 transition-colors"
              >
                {item.title} ({item.gameTitle})
              </Link>
            ))}
          </div>
        )}
      </div>

      {/* Station & Soundtrack Selector */}
      <div className="space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h2 className="text-xl font-bold text-zinc-100">
              Choose Up to 5 Stations or Soundtracks ({selectedSlugs.length}/5 Selected)
            </h2>
            <p className="text-xs text-zinc-400">
              Selecting a 6th station automatically rotates out your oldest pick.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Filter games, stations, genres..."
              className="px-3 py-1.5 rounded-lg bg-zinc-900 border border-zinc-700 text-sm text-zinc-100 focus:outline-none focus:border-amber-400"
            />
            {(["all", "radio_station", "ost", "chiptune"] as const).map((t) => (
              <button
                key={t}
                type="button"
                onClick={() => setTypeFilter(t)}
                className={`px-2.5 py-1.5 rounded-lg text-xs font-mono transition-colors ${
                  typeFilter === t
                    ? "bg-amber-500 text-zinc-950 font-bold"
                    : "bg-zinc-900 text-zinc-400 border border-zinc-800 hover:text-zinc-200"
                }`}
              >
                {t === "all" ? "All" : t === "radio_station" ? "FM Dials" : t === "ost" ? "OSTs" : "Chiptunes"}
              </button>
            ))}
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3 max-h-[540px] overflow-y-auto pr-1">
          {filteredCollections.map((item) => {
            const rank = selectedSlugs.indexOf(item.slug);
            const isSelected = rank !== -1;
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => toggleSlug(item.slug)}
                className={`text-left p-4 rounded-xl border transition-all ${
                  isSelected
                    ? "border-amber-400 bg-amber-500/10"
                    : "border-zinc-800/90 bg-zinc-900/50 hover:border-zinc-700 hover:bg-zinc-900"
                }`}
              >
                <div className="flex items-center justify-between gap-2 mb-1">
                  <span className="font-mono text-xs text-amber-400">
                    {isSelected ? `★ SLOT #${rank + 1}` : item.frequencyMhz || item.collectionType.toUpperCase()}
                  </span>
                  <span className="font-mono text-[11px] text-zinc-500">{item.trackCount} tracks</span>
                </div>
                <div className="font-semibold text-zinc-100 truncate">{item.title}</div>
                <div className="text-xs text-zinc-400 truncate mt-0.5">{item.gameTitle}</div>
              </button>
            );
          })}
        </div>
      </div>

      {/* Nominative Trademark & Fair Use Footer */}
      <div className="rounded-xl border border-zinc-800/80 bg-zinc-950/80 p-4 text-xs text-zinc-500 leading-relaxed">
        <strong className="text-zinc-400">Trademark &amp; Fair-Use Attribution:</strong> Generated Audio Passport cards display factual metadata and user-selected favorites from MovieRadioDB&apos;s archival index. All movie titles, radio station names, and soundtrack titles remain the trademarks and copyrights of their respective publishers. MovieRadioDB hosts zero copyrighted audio files.
      </div>
    </div>
  );
}
