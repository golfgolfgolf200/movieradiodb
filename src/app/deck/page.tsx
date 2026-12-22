"use client";

import { Suspense, useState } from "react";
import { useSearchParams } from "next/navigation";

const PLAYLISTS = [
  { id: "PLSC_5y3qYJCLaW8FU9WZkLBY1sb0yQv2v", label: "Mix I", title: "Josh's Favorites — Playlist I" },
  { id: "PLSC_5y3qYJCLlSoVfvHwBA1WQGpTyVcGX", label: "Mix II", title: "Josh's Favorites — Playlist II" },
  { id: "PLYUNSnm_CxY8", label: "Liked Music", title: "Josh's Favorites — Liked Music" },
];

function DeckPlayer() {
  const params = useSearchParams();
  const initial = params.get("list") || PLAYLISTS[0].id;
  const [activeId, setActiveId] = useState(initial);
  const current = PLAYLISTS.find((p) => p.id === activeId) || PLAYLISTS[0];

  return (
    <div className="fixed inset-0 z-50 flex flex-col bg-[#0b0719] text-slate-200 font-mono">
      <header className="flex items-center justify-between gap-2 border-b border-sky-400/25 bg-[#130d2b] px-4 py-2 text-xs">
        <span className="font-semibold text-sky-200">{current.title}</span>
        <div className="flex items-center gap-1.5">
          {PLAYLISTS.map((pl) => (
            <button
              key={pl.id}
              type="button"
              onClick={() => setActiveId(pl.id)}
              className={`rounded-full border px-2.5 py-1 text-[11px] font-bold transition ${
                activeId === pl.id
                  ? "border-sky-400 bg-sky-400 text-[#090616]"
                  : "border-sky-400/35 bg-sky-400/10 text-sky-300 hover:bg-sky-400 hover:text-[#090616]"
              }`}
            >
              {pl.label}
            </button>
          ))}
        </div>
      </header>
      <iframe
        key={activeId}
        src={`https://www.youtube.com/embed/videoseries?list=${encodeURIComponent(activeId)}&autoplay=1&rel=0`}
        title={current.title}
        allow="autoplay; encrypted-media; fullscreen; picture-in-picture"
        referrerPolicy="strict-origin-when-cross-origin"
        allowFullScreen
        className="h-full w-full flex-1 border-0 bg-black"
      />
    </div>
  );
}

export default function DeckPage() {
  return (
    <Suspense fallback={<div className="fixed inset-0 bg-[#0b0719]" />}>
      <DeckPlayer />
    </Suspense>
  );
}
