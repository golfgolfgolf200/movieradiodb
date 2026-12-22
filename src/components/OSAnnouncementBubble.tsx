import React from "react";

export function OSAnnouncementBubble({ href = "/os" }: { href?: string }) {
  return (
    <div className="inline-flex flex-wrap items-center gap-2">
      <a
        href="https://hartavenue.tech/?utm_source=movieradiodb&utm_medium=ecosystem_bar&utm_campaign=live_radio"
        target="_blank"
        rel="noopener noreferrer"
        className="group inline-flex items-center gap-1.5 px-3 py-1 rounded-full border border-amber-400/60 bg-amber-500/15 hover:bg-amber-500/25 text-amber-200 text-[11px] font-bold tracking-wider uppercase shadow-[0_0_15px_rgba(251,191,36,0.2)] transition"
      >
        <span className="h-2 w-2 rounded-full bg-amber-400 animate-pulse" />
        <span>24/7 Live Radio: Hart Avenue FM</span>
        <span className="text-amber-300 group-hover:translate-x-0.5 transition-transform">→</span>
      </a>
      <a
        href="https://hartavenuebrowser.tech/?utm_source=movieradiodb&utm_medium=ecosystem_bar&utm_campaign=desktop_hud"
        target="_blank"
        rel="noopener noreferrer"
        className="group inline-flex items-center gap-1.5 px-3 py-1 rounded-full border border-sky-400/60 bg-sky-500/15 hover:bg-sky-500/25 text-sky-200 text-[11px] font-bold tracking-wider uppercase shadow-[0_0_15px_rgba(56,189,248,0.2)] transition"
      >
        <span>Private Spaces + Radio HUD: Hart Avenue Browser</span>
        <span className="text-sky-300 group-hover:translate-x-0.5 transition-transform">→</span>
      </a>
      <a
        href={href}
        className="group inline-flex items-center gap-1.5 px-3 py-1 rounded-full border border-emerald-400/60 bg-emerald-500/15 hover:bg-emerald-500/25 text-emerald-200 text-[11px] font-bold tracking-wider uppercase shadow-[0_0_15px_rgba(52,211,153,0.2)] transition"
      >
        <span>Hart Avenue OS</span>
        <span className="text-emerald-300 group-hover:translate-x-0.5 transition-transform">→</span>
      </a>
    </div>
  );
}
