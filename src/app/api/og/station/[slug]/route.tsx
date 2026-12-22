import { ImageResponse } from "next/og";
import { NextRequest } from "next/server";
import { pool } from "@/lib/db";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function GET(
  _req: NextRequest,
  { params }: { params: Promise<{ slug: string }> }
) {
  const { slug } = await params;
  if (!/^[a-z0-9-]+$/.test(slug)) {
    return new Response("Invalid slug", { status: 400 });
  }

  const colRes = await pool.query(
    `SELECT ac.id, ac.title, ac.collection_type, ac.frequency_mhz, ac.genre_tags,
            g.title AS game_title, g.release_year
     FROM audio_collections ac
     JOIN games g ON g.id = ac.game_id
     WHERE ac.slug = $1
     LIMIT 1`,
    [slug]
  );

  if (colRes.rows.length === 0) {
    return new Response("Station not found", { status: 404 });
  }

  const st = colRes.rows[0];

  const [hostsRes, tracksRes] = await Promise.all([
    pool.query(
      `SELECT dj.name AS dj_name, va.name AS va_name
       FROM collection_hosts ch
       JOIN entities dj ON dj.id = ch.dj_entity_id
       LEFT JOIN entities va ON va.id = ch.voiced_by_entity_id
       WHERE ch.collection_id = $1
       LIMIT 2`,
      [st.id]
    ),
    pool.query(
      `SELECT ct.track_order, t.title, e.name AS artist_name
       FROM collection_tracks ct
       JOIN tracks t ON t.id = ct.track_id
       LEFT JOIN entities e ON e.id = t.primary_artist_id
       WHERE ct.collection_id = $1
       ORDER BY ct.track_order ASC, t.id ASC`,
      [st.id]
    ),
  ]);

  const tracks = tracksRes.rows;
  const topTracks = tracks.slice(0, 4);
  const hostLine =
    hostsRes.rows.length > 0
      ? hostsRes.rows
          .map((h) => (h.va_name ? `${h.dj_name} (${h.va_name})` : h.dj_name))
          .join(" • ")
      : null;
  const genres: string[] = Array.isArray(st.genre_tags) ? st.genre_tags.slice(0, 3) : [];
  const badgeText =
    st.frequency_mhz || (st.collection_type === "chiptune" ? "CHIPTUNE OST" : "OFFICIAL SOUNDTRACK");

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
            "radial-gradient(circle at 85% 20%, rgba(245, 158, 11, 0.16), transparent 45%), radial-gradient(circle at 15% 85%, rgba(16, 185, 129, 0.08), transparent 45%)",
          padding: "44px 54px",
          color: "#f4f4f5",
          fontFamily: "sans-serif",
          border: "2px solid rgba(251, 191, 36, 0.35)",
        }}
      >
        {/* Top Bar */}
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div style={{ display: "flex", alignItems: "center", gap: "12px" }}>
            <div
              style={{
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                width: "38px",
                height: "38px",
                borderRadius: "8px",
                border: "2px solid #fbbf24",
                color: "#fbbf24",
                fontSize: "20px",
                fontWeight: 800,
              }}
            >
              FM
            </div>
            <div style={{ display: "flex", fontSize: "24px", fontWeight: 800, letterSpacing: "1px" }}>
              <span style={{ color: "#f4f4f5" }}>MOVIERADIO</span>
              <span style={{ color: "#fbbf24" }}>DB</span>
            </div>
          </div>

          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: "12px",
              padding: "8px 18px",
              borderRadius: "999px",
              backgroundColor: "rgba(251, 191, 36, 0.14)",
              border: "1px solid rgba(251, 191, 36, 0.45)",
              color: "#fcd34d",
              fontSize: "18px",
              fontWeight: 700,
            }}
          >
            {`${badgeText} • ${tracks.length} TRACKS`}
          </div>
        </div>

        {/* Main Content Split */}
        <div style={{ display: "flex", justifyContent: "space-between", gap: "36px", marginTop: "12px" }}>
          {/* Left Column */}
          <div style={{ display: "flex", flexDirection: "column", justifyContent: "center", width: "54%" }}>
            <div style={{ fontSize: "22px", color: "#fbbf24", fontWeight: 700, marginBottom: "8px" }}>
              {`${st.game_title} (${st.release_year})`}
            </div>
            <div
              style={{
                fontSize: st.title.length > 28 ? "44px" : "54px",
                fontWeight: 800,
                lineHeight: 1.08,
                color: "#ffffff",
                marginBottom: "16px",
              }}
            >
              {st.title}
            </div>
            {hostLine && (
              <div style={{ display: "flex", alignItems: "center", gap: "6px", fontSize: "20px", color: "#d4d4d8", marginBottom: "18px" }}>
                <span style={{ marginRight: "6px" }}>Hosted by</span><span style={{ color: "#fde68a", fontWeight: 700 }}>{hostLine}</span>
              </div>
            )}
            {genres.length > 0 && (
              <div style={{ display: "flex", flexWrap: "wrap", gap: "10px" }}>
                {genres.map((g) => (
                  <div
                    key={g}
                    style={{
                      padding: "6px 14px",
                      borderRadius: "8px",
                      backgroundColor: "#18181b",
                      border: "1px solid #3f3f46",
                      color: "#e4e4e7",
                      fontSize: "16px",
                      fontWeight: 600,
                    }}
                  >
                    {`#${g}`}
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Right Column: Featured Tracklist */}
          <div
            style={{
              display: "flex",
              flexDirection: "column",
              justifyContent: "center",
              width: "46%",
              backgroundColor: "rgba(24, 24, 27, 0.92)",
              border: "1px solid #27272a",
              borderRadius: "16px",
              padding: "22px 26px",
              gap: "14px",
            }}
          >
            <div style={{ fontSize: "14px", fontWeight: 700, color: "#fbbf24", letterSpacing: "1.5px" }}>
              FEATURED TRACKLIST
            </div>
            {topTracks.map((t, idx) => (
              <div
                key={idx}
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: "12px",
                  borderBottom: idx < topTracks.length - 1 ? "1px solid #27272a" : "none",
                  paddingBottom: idx < topTracks.length - 1 ? "10px" : "0px",
                }}
              >
                <div style={{ fontSize: "16px", fontWeight: 700, color: "#71717a", width: "26px" }}>
                  {String(t.track_order || idx + 1).padStart(2, "0")}
                </div>
                <div style={{ display: "flex", flexDirection: "column", overflow: "hidden" }}>
                  <div style={{ fontSize: "19px", fontWeight: 700, color: "#f4f4f5" }}>
                    {t.title.length > 30 ? `${t.title.slice(0, 29)}…` : t.title}
                  </div>
                  <div style={{ fontSize: "15px", color: "#a1a1aa" }}>
                    {(t.artist_name || "Original Score").slice(0, 34)}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Footer */}
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            borderTop: "1px solid #27272a",
            paddingTop: "14px",
            fontSize: "16px",
            color: "#71717a",
          }}
        >
          <span>movieradiodb.com/station/{slug}</span>
          <span>Complete Tracklist • DJ Lore • Audio Previews</span>
        </div>
      </div>
    ),
    { width: 1200, height: 630 }
  );
}
