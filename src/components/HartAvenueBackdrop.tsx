"use client";

import { useEffect, useState } from "react";

const SCENES = [
  { src: "/assets/scenes/synth-beach.webp", label: "Sunset Strip" },
  { src: "/assets/scenes/night1-hart-avenue.webp", label: "Neon Avenue" },
  { src: "/assets/scenes/night-hart-avenue.webp", label: "Midnight Rain" },
  { src: "/assets/scenes/morning2-hart-avenue.webp", label: "Dawn Patrol" },
  { src: "/assets/scenes/morning-hart-avenue.webp", label: "Sunrise Drive" },
  { src: "/assets/scenes/beach-hart-avenue.webp", label: "Ocean Beach" },
];

export const HART_THEMES = [
  { id: "neon-synth", label: "Neon Synth" },
  { id: "pip-amber", label: "Pip-Amber" },
  { id: "night-ops", label: "Night-Ops" },
  { id: "street-y2k", label: "Y2K Street" },
] as const;

export function HartAvenueBackdrop() {
  const [sceneIdx, setSceneIdx] = useState(0);
  const [prevIdx, setPrevIdx] = useState<number | null>(null);
  const [paused, setPaused] = useState(false);

  useEffect(() => {
    const savedTheme = localStorage.getItem("hart_theme") || "neon-synth";
    document.documentElement.setAttribute("data-theme", savedTheme);

    const savedScene = Number(localStorage.getItem("hart_scene_idx") || 0);
    if (!Number.isNaN(savedScene) && savedScene >= 0 && savedScene < SCENES.length) {
      setSceneIdx(savedScene);
    }

    const savedPaused = localStorage.getItem("hart_scene_paused") === "1";
    setPaused(savedPaused);
  }, []);

  useEffect(() => {
    if (paused) return;
    const timer = window.setInterval(() => {
      setSceneIdx((curr) => {
        const next = (curr + 1) % SCENES.length;
        setPrevIdx(curr);
        localStorage.setItem("hart_scene_idx", String(next));
        return next;
      });
    }, 75000);
    return () => window.clearInterval(timer);
  }, [paused]);

  return (
    <>
      <div className="fixed inset-0 z-0 pointer-events-none overflow-hidden bg-[var(--bg)]">
        {prevIdx !== null && (
          <div
            aria-hidden="true"
            className="absolute inset-0 bg-cover bg-bottom opacity-0 transition-opacity duration-1000"
            style={{
              backgroundImage: `url("${SCENES[prevIdx].src}")`,
              filter: "var(--backdrop-filter)",
            }}
          />
        )}
        <div
          aria-hidden="true"
          className="absolute inset-0 bg-cover bg-bottom transition-all duration-1000"
          style={{
            backgroundImage: `url("${SCENES[sceneIdx].src}")`,
            filter: "var(--backdrop-filter)",
          }}
        />
        <div
          aria-hidden="true"
          className="absolute inset-0"
          style={{
            background:
              "radial-gradient(circle at 65% 35%, rgba(244, 114, 182, 0.10), rgba(8, 6, 20, 0.76) 72%), linear-gradient(180deg, rgba(8, 6, 20, 0.62) 0%, rgba(8, 6, 20, 0.82) 100%)",
          }}
        />
        <div
          aria-hidden="true"
          className="absolute inset-0"
          style={{
            backgroundImage:
              "repeating-linear-gradient(0deg, var(--scanline) 0px, var(--scanline) 1px, transparent 1px, transparent 3px)",
          }}
        />
      </div>
    </>
  );
}

export function HartThemeBar() {
  const [theme, setTheme] = useState("neon-synth");
  const [sceneIdx, setSceneIdx] = useState(0);
  const [paused, setPaused] = useState(false);

  useEffect(() => {
    setTheme(localStorage.getItem("hart_theme") || "neon-synth");
    setSceneIdx(Number(localStorage.getItem("hart_scene_idx") || 0) % SCENES.length);
    setPaused(localStorage.getItem("hart_scene_paused") === "1");
  }, []);

  const selectTheme = (next: string) => {
    setTheme(next);
    localStorage.setItem("hart_theme", next);
    document.documentElement.setAttribute("data-theme", next);
  };

  const cycleScene = () => {
    const next = (sceneIdx + 1) % SCENES.length;
    setSceneIdx(next);
    localStorage.setItem("hart_scene_idx", String(next));
    window.dispatchEvent(new StorageEvent("storage", { key: "hart_scene_idx", newValue: String(next) }));
    window.location.reload();
  };

  const togglePause = () => {
    const next = !paused;
    setPaused(next);
    localStorage.setItem("hart_scene_paused", next ? "1" : "0");
  };

  return (
    <div className="flex flex-wrap items-center gap-1.5 text-[11px] font-mono">
      {HART_THEMES.map((t) => (
        <button
          key={t.id}
          type="button"
          onClick={() => selectTheme(t.id)}
          className={`px-2 py-0.5 rounded border transition-colors ${
            theme === t.id
              ? "border-[var(--accent)] bg-[var(--accent)]/15 text-[var(--accent)] font-semibold"
              : "border-[var(--border)] bg-[var(--card-bg)] text-[var(--muted)] hover:text-[var(--text)]"
          }`}
        >
          {t.label}
        </button>
      ))}
      <button
        type="button"
        onClick={cycleScene}
        title="Switch Hart Avenue backdrop scene"
        className="px-2 py-0.5 rounded border border-[var(--border)] bg-[var(--card-bg)] text-[var(--accent2)] hover:border-[var(--accent2)] transition-colors"
      >
        Scene {sceneIdx + 1}/6
      </button>
      <button
        type="button"
        onClick={togglePause}
        className="px-2 py-0.5 rounded border border-[var(--border)] bg-[var(--card-bg)] text-[var(--muted)] hover:text-[var(--text)] transition-colors"
      >
        {paused ? "Play" : "Pause"}
      </button>
    </div>
  );
}
