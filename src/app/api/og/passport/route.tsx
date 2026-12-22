import { ImageResponse } from "next/og";
import { NextRequest } from "next/server";
import { pool } from "@/lib/db";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

interface OgCollection {
  slug: string;
  title: string;
  collection_type: string;
  frequency_mhz: string | null;
  game_title: string;
  genre_tags: string[] | null;
  track_count: number;
}

function derivePersona(selected: OgCollection[]): { title: string; subtitle: string } {
  if (selected.length === 0) {
    return {
      title: "Eclectic Broadcast Collector",
      subtitle: "Cross-genre crate digger spanning open-world radio dials and original scores",
    };
  }

  const tags = selected.flatMap((s) => (Array.isArray(s.genre_tags) ? s.genre_tags : []).map((t) => t.toLowerCase()));
  const types = selected.map((s) => s.collection_type);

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

export async function GET(req: NextRequest) {
  const { searchParams } = new URL(req.url);
  const rawName = (searchParams.get("name") || "PLAYER ONE").trim();
  const callsign = (rawName || "PLAYER ONE").toUpperCase().slice(0, 24);

  const requestedSlugs = (searchParams.get("picks") || "")
    .split(",")
    .map((s) => s.trim().toLowerCase())
    .filter((s) => /^[a-z0-9-]+$/.test(s))
    .slice(0, 5);

  const defaultSlugs = [
    "k-dst-san-andreas",
    "galaxy-news-radio-fallout-3",
    "body-heat-radio-cyberpunk-2077",
    "flash-fm-vice-city",
    "skyrim-original-game-soundtrack",
  ];

  const lookupSlugs = requestedSlugs.length > 0 ? requestedSlugs : defaultSlugs;

  let selected: OgCollection[] = [];
  try {
    const res = await pool.query<OgCollection>(
      `
      SELECT
        ac.slug,
        ac.title,
        ac.collection_type,
        ac.frequency_mhz,
        g.title AS game_title,
        ac.genre_tags,
        COUNT(ct.track_id)::int AS track_count
      FROM audio_collections ac
      JOIN games g ON g.id = ac.game_id
      LEFT JOIN collection_tracks ct ON ct.collection_id = ac.id
      WHERE ac.slug = ANY($1::text[])
      GROUP BY ac.id, g.id
      `,
      [lookupSlugs]
    );

    const bySlug = new Map(res.rows.map((r) => [r.slug, r]));
    selected = lookupSlugs
      .map((s) => bySlug.get(s))
      .filter((r): r is OgCollection => Boolean(r))
      .slice(0, 5);

    if (selected.length === 0) {
      const fallbackRes = await pool.query<OgCollection>(`
        SELECT
          ac.slug,
          ac.title,
          ac.collection_type,
          ac.frequency_mhz,
          g.title AS game_title,
          ac.genre_tags,
          COUNT(ct.track_id)::int AS track_count
        FROM audio_collections ac
        JOIN games g ON g.id = ac.game_id
        LEFT JOIN collection_tracks ct ON ct.collection_id = ac.id
        GROUP BY ac.id, g.id
        HAVING COUNT(ct.track_id) > 0
        ORDER BY g.release_year DESC NULLS LAST, ac.title ASC
        LIMIT 5
      `);
      selected = fallbackRes.rows;
    }
  } catch {
    selected = [];
  }

  const persona = derivePersona(selected);
  const totalTracks = selected.reduce((sum, item) => sum + (item.track_count || 0), 0);

  const tagCounts = new Map<string, number>();
  for (const item of selected) {
    for (const tag of Array.isArray(item.genre_tags) ? item.genre_tags : []) {
      tagCounts.set(tag, (tagCounts.get(tag) || 0) + 1);
    }
  }
  const topGenres = Array.from(tagCounts.entries())
    .sort((a, b) => b[1] - a[1])
    .slice(0, 4)
    .map(([tag]) => tag);

  return new ImageResponse(
    (
      <div
        style={{
          width: "1200px",
          height: "630px",
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
          backgroundColor: "#09090b",
          backgroundImage:
            "radial-gradient(circle at 15% 15%, rgba(251, 191, 36, 0.14), transparent 45%), radial-gradient(circle at 85% 85%, rgba(16, 185, 129, 0.10), transparent 45%)",
          padding: "24px",
          fontFamily: "sans-serif",
          color: "#f4f4f5",
        }}
      >
        <div
          style={{
            display: "flex",
            flexDirection: "column",
            justifyContent: "space-between",
            width: "100%",
            height: "100%",
            border: "2px solid rgba(251, 191, 36, 0.45)",
            borderRadius: "20px",
            padding: "28px 34px",
            backgroundColor: "rgba(17, 17, 21, 0.85)",
          }}
        >
          {/* Top Header Bar */}
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <div style={{ display: "flex", alignItems: "center", gap: "12px" }}>
              <div
                style={{
                  width: "36px",
                  height: "28px",
                  border: "2.5px solid #fbbf24",
                  borderRadius: "6px",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  color: "#fbbf24",
                  fontSize: "14px",
                  fontWeight: 700,
                }}
              >
                FM
              </div>
              <div style={{ display: "flex", fontSize: "24px", fontWeight: 800, letterSpacing: "0.05em" }}>
                <span>MOVIERADIO</span>
                <span style={{ color: "#fbbf24" }}>DB</span>
              </div>
            </div>

            <div
              style={{
                display: "flex",
                padding: "8px 16px",
                borderRadius: "8px",
                backgroundColor: "rgba(251, 191, 36, 0.12)",
                border: "1.5px solid rgba(251, 191, 36, 0.4)",
                color: "#fcd34d",
                fontSize: "14px",
                fontWeight: 700,
                letterSpacing: "0.06em",
              }}
            >
              OFFICIAL AUDIO PASSPORT • 2026
            </div>
          </div>

          {/* Middle Two-Column Body */}
          <div style={{ display: "flex", justifyContent: "space-between", gap: "32px", flex: 1, marginTop: "22px" }}>
            {/* Left Column: Callsign, Persona, Genres, Stats */}
            <div style={{ display: "flex", flexDirection: "column", justifyContent: "space-between", width: "440px" }}>
              <div style={{ display: "flex", flexDirection: "column" }}>
                <div style={{ fontSize: "13px", fontWeight: 700, color: "#a1a1aa", letterSpacing: "0.08em" }}>
                  LISTENER CALLSIGN
                </div>
                <div style={{ fontSize: "38px", fontWeight: 800, color: "#ffffff", marginTop: "4px" }}>
                  {callsign}
                </div>

                <div
                  style={{
                    fontSize: "13px",
                    fontWeight: 700,
                    color: "#fbbf24",
                    letterSpacing: "0.08em",
                    marginTop: "18px",
                  }}
                >
                  BROADCAST ARCHETYPE
                </div>
                <div style={{ fontSize: "25px", fontWeight: 800, color: "#fde68a", marginTop: "4px" }}>
                  {persona.title}
                </div>
                <div style={{ fontSize: "15px", color: "#a1a1aa", marginTop: "6px", lineHeight: 1.4 }}>
                  {persona.subtitle}
                </div>
              </div>

              <div style={{ display: "flex", flexDirection: "column", gap: "14px" }}>
                <div style={{ display: "flex", flexWrap: "wrap", gap: "8px" }}>
                  {topGenres.map((tag) => (
                    <div
                      key={tag}
                      style={{
                        display: "flex",
                        padding: "5px 12px",
                        borderRadius: "999px",
                        backgroundColor: "#27272a",
                        border: "1px solid #52525b",
                        color: "#e4e4e7",
                        fontSize: "13px",
                        fontWeight: 600,
                      }}
                    >
                      {tag}
                    </div>
                  ))}
                </div>

                <div
                  style={{
                    display: "flex",
                    flexDirection: "column",
                    padding: "12px 16px",
                    borderRadius: "12px",
                    backgroundColor: "#18181b",
                    border: "1px solid #3f3f46",
                  }}
                >
                  <div style={{ fontSize: "11px", fontWeight: 700, color: "#a1a1aa", letterSpacing: "0.08em" }}>
                    CURATED ROTATION
                  </div>
                  <div style={{ fontSize: "17px", fontWeight: 800, color: "#34d399", marginTop: "3px" }}>
                    {`${selected.length} STATIONS / OSTS • ${totalTracks} INDEXED TRACKS`}
                  </div>
                </div>
              </div>
            </div>

            {/* Right Column: Top 5 Selected Broadcast Presets */}
            <div style={{ display: "flex", flexDirection: "column", flex: 1, gap: "10px" }}>
              <div style={{ fontSize: "13px", fontWeight: 700, color: "#fbbf24", letterSpacing: "0.08em" }}>
                TOP BROADCAST PRESETS
              </div>

              {selected.map((item, idx) => {
                const badge =
                  item.collection_type === "radio_station"
                    ? "FM DIAL"
                    : item.collection_type === "chiptune"
                      ? "CHIPTUNE"
                      : "OST";
                const sub = `${item.game_title}${item.frequency_mhz ? ` • ${item.frequency_mhz}` : ""}`;
                return (
                  <div
                    key={item.slug}
                    style={{
                      display: "flex",
                      alignItems: "center",
                      justifyContent: "space-between",
                      padding: "11px 16px",
                      borderRadius: "12px",
                      backgroundColor: "#18181b",
                      border: idx === 0 ? "1.5px solid rgba(251, 191, 36, 0.55)" : "1px solid #3f3f46",
                    }}
                  >
                    <div style={{ display: "flex", alignItems: "center", gap: "14px", overflow: "hidden" }}>
                      <div
                        style={{
                          fontSize: "18px",
                          fontWeight: 800,
                          color: idx === 0 ? "#fbbf24" : "#71717a",
                          width: "30px",
                        }}
                      >
                        {`0${idx + 1}`}
                      </div>
                      <div style={{ display: "flex", flexDirection: "column" }}>
                        <div style={{ fontSize: "18px", fontWeight: 700, color: "#f4f4f5" }}>
                          {item.title.length > 36 ? `${item.title.slice(0, 35)}…` : item.title}
                        </div>
                        <div style={{ fontSize: "13px", color: "#a1a1aa", marginTop: "2px" }}>
                          {sub.length > 52 ? `${sub.slice(0, 51)}…` : sub}
                        </div>
                      </div>
                    </div>

                    <div
                      style={{
                        fontSize: "11px",
                        fontWeight: 800,
                        color: "#fbbf24",
                        letterSpacing: "0.06em",
                      }}
                    >
                      {badge}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Footer Attribution */}
          <div style={{ display: "flex", justifyContent: "space-between", fontSize: "12px", color: "#71717a", marginTop: "14px" }}>
            <span>movieradiodb.com/passport • Mint your own Cinema Audio Passport</span>
            <span>Game &amp; station trademarks belong to their respective owners</span>
          </div>
        </div>
      </div>
    ),
    {
      width: 1200,
      height: 630,
      headers: {
        "Cache-Control": "public, max-age=3600, s-maxage=86400, stale-while-revalidate=604800",
      },
    }
  );
}
