import React from "react";

interface CrossAppearanceItem {
  songTitle?: string;
  songUrl?: string;
  stationTitle: string;
  stationUrl: string;
  frequency: string | null;
  mediaTitle: string;
  mediaYear: number | null;
  mediaUrl: string;
  context?: string | null;
}

interface CrossMatch {
  kind: "song" | "artist";
  url: string;
  name: string;
  totalAppearances: number;
  appearances: CrossAppearanceItem[];
}

export async function AlsoHeardInNetwork({
  type, slug, title, artist, isrc,
}: {
  type: "song" | "artist";
  slug: string;
  title: string;
  artist?: string | null;
  isrc?: string | null;
}) {
  const params = new URLSearchParams({ type, slug, title });
  if (artist) params.set("artist", artist);
  if (isrc) params.set("isrc", isrc);

  let match: CrossMatch | null = null;
  try {
    const res = await fetch(`http://127.0.0.1:3010/api/cross-appearances?${params.toString()}`, {
      next: { revalidate: 3600 },
      signal: AbortSignal.timeout(1500),
    });
    if (res.ok) {
      const data = await res.json();
      match = data?.match ?? null;
    }
  } catch {
    return null;
  }

  if (!match || match.appearances.length === 0) return null;

  return (
    <section aria-label="Also Heard in Video Games on GameRadioDB" className="mt-8 rounded-2xl border border-cyan-500/30 bg-gradient-to-br from-zinc-900/90 via-zinc-900/70 to-cyan-950/25 p-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <div>
          <div className="font-mono text-xs uppercase tracking-wider text-cyan-400 font-semibold">
            Cross-Network Archive &bull; GameRadioDB
          </div>
          <h2 className="mt-1 text-lg sm:text-xl font-bold text-zinc-100">
            Also Heard in Video Games ({match.totalAppearances})
          </h2>
        </div>
        <a href={match.url} target="_blank" rel="noopener noreferrer" className="inline-flex items-center gap-1.5 rounded-lg border border-cyan-400/50 bg-cyan-400/10 hover:bg-cyan-400/20 px-3.5 py-2 text-xs font-mono font-semibold text-cyan-300 transition-colors shrink-0">
          View Full Profile on GameRadioDB &#8599;
        </a>
      </div>
      <div className="mt-4 grid grid-cols-1 sm:grid-cols-2 gap-3">
        {match.appearances.map((item, idx) => (
          <div key={idx} className="rounded-xl border border-zinc-800/90 bg-zinc-950/90 p-4 flex flex-col justify-between gap-2">
            <div>
              <div className="text-[11px] font-mono text-cyan-400">{item.frequency || "SOUNDTRACK"}</div>
              {item.songTitle && item.songUrl && (
                <a href={item.songUrl} target="_blank" rel="noopener noreferrer" className="mt-0.5 block text-sm font-bold text-zinc-100 hover:text-cyan-300">
                  {item.songTitle}
                </a>
              )}
              <a href={item.stationUrl} target="_blank" rel="noopener noreferrer" className="mt-0.5 block text-sm font-semibold text-amber-300 hover:underline">
                {item.stationTitle}
              </a>
              <a href={item.mediaUrl} target="_blank" rel="noopener noreferrer" className="text-xs text-zinc-400 hover:text-zinc-200">
                {item.mediaTitle}{item.mediaYear ? ` (${item.mediaYear})` : ""}
              </a>
              {item.context && <p className="mt-1.5 text-xs text-zinc-400 line-clamp-2">{item.context}</p>}
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}
