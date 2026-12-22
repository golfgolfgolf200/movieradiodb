"use client";

import React from "react";

export function PlayHartAvenueButton({
  label = "▶ Stream Hart Avenue FM Live",
  className = "",
}: {
  label?: string;
  className?: string;
}) {
  const handlePlay = () => {
    window.dispatchEvent(new Event("hartavenue:play"));
  };

  return (
    <button
      type="button"
      onClick={handlePlay}
      className={`inline-flex items-center gap-1.5 rounded-md border border-emerald-400/40 bg-emerald-500/15 hover:bg-emerald-500/25 px-3 py-1.5 text-xs font-mono font-semibold text-emerald-300 transition-colors cursor-pointer ${className}`}
    >
      <span className="inline-block h-2 w-2 rounded-full bg-emerald-400 animate-pulse" />
      <span>{label}</span>
    </button>
  );
}
