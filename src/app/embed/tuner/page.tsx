import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "108.0 FM • Hart Avenue Radio — Live Embed Player",
  robots: { index: false, follow: false },
};

export default async function EmbedTunerPage({
  searchParams,
}: {
  searchParams?: Promise<{ site?: string }>;
}) {
  const sp = (await searchParams) ?? {};
  const source = sp.site === "movieradiodb" ? "MovieRadioDB" : "GameRadioDB";
  const host = source === "MovieRadioDB" ? "https://movieradiodb.com" : "https://gameradiodb.com";

  return (
    <div className="min-h-screen bg-zinc-950 text-zinc-100 p-3 flex flex-col justify-between font-sans selection:bg-amber-500/30">
      <div className="rounded-xl border border-zinc-800 bg-zinc-900/90 p-3 shadow-lg space-y-2.5">
        <div className="flex items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <span className="inline-block h-2 w-2 rounded-full bg-emerald-400 animate-pulse" />
            <span className="font-mono text-xs font-bold tracking-wider text-amber-300 uppercase">
              108.0 FM &bull; Hart Avenue Radio
            </span>
          </div>
          <a
            href={`${host}/tuner`}
            target="_blank"
            rel="noopener noreferrer"
            className="font-mono text-[11px] text-cyan-300 hover:underline"
          >
            Full FM Dial &#8599;
          </a>
        </div>

        <iframe
          title="Hart Avenue FM Live365 Stream"
          src="https://live365.com/embeds/v1/player/a33857?s=sm&m=dark&c=mp3"
          width="100%"
          height="110"
          frameBorder="0"
          allow="autoplay"
          className="rounded-lg w-full bg-zinc-950"
        />

        <div className="flex items-center justify-between text-[11px] font-mono text-zinc-400 pt-0.5">
          <span>Curated Outrun, Dreamwave &amp; Synthwave</span>
          <a
            href="https://newcityradio.com"
            target="_blank"
            rel="noopener noreferrer"
            className="text-zinc-300 hover:text-amber-300"
          >
            Rain Window &#8599;
          </a>
        </div>
      </div>
    </div>
  );
}
