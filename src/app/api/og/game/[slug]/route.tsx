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

  const gameRes = await pool.query(
    `SELECT id, title, release_year, developer, era
     FROM games
     WHERE slug = $1
     LIMIT 1`,
    [slug]
  );

  if (gameRes.rows.length === 0) {
    return new Response("Game not found", { status: 404 });
  }

  const game = gameRes.rows[0];

  const colsRes = await pool.query(
    `SELECT ac.title, ac.frequency_mhz, ac.collection_type, COUNT(ct.id) AS track_count
     FROM audio_collections ac
     LEFT JOIN collection_tracks ct ON ct.collection_id = ac.id
     WHERE ac.game_id = $1
     GROUP BY ac.id
     ORDER BY COUNT(ct.id) DESC, ac.title ASC`,
    [game.id]
  );

  const cols = colsRes.rows;
  const totalTracks = cols.reduce((sum, c) => sum + Number(c.track_count || 0), 0);
  const topCols = cols.slice(0, 4);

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
            "radial-gradient(circle at 80% 25%, rgba(245, 158, 11, 0.16), transparent 48%)",
          padding: "44px 54px",
          color: "#f4f4f5",
          fontFamily: "sans-serif",
          border: "2px solid rgba(251, 191, 36, 0.35)",
        }}
      >
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div style={{ display: "flex", fontSize: "24px", fontWeight: 800, letterSpacing: "1px" }}>
            <span style={{ color: "#f4f4f5" }}>MOVIERADIO</span>
            <span style={{ color: "#fbbf24" }}>DB</span>
          </div>
          <div
            style={{
              padding: "8px 18px",
              borderRadius: "999px",
              backgroundColor: "rgba(251, 191, 36, 0.14)",
              border: "1px solid rgba(251, 191, 36, 0.45)",
              color: "#fcd34d",
              fontSize: "18px",
              fontWeight: 700,
            }}
          >
            {`${cols.length} ${cols.length === 1 ? "COLLECTION" : "COLLECTIONS"} • ${totalTracks} TRACKS`}
          </div>
        </div>

        <div style={{ display: "flex", justifyContent: "space-between", gap: "36px" }}>
          <div style={{ display: "flex", flexDirection: "column", justifyContent: "center", width: "52%" }}>
            <div style={{ fontSize: "20px", color: "#fbbf24", fontWeight: 700, marginBottom: "8px" }}>
              {`${game.release_year}${game.developer ? ` • ${game.developer}` : ""}`}
            </div>
            <div
              style={{
                fontSize: game.title.length > 26 ? "44px" : "54px",
                fontWeight: 800,
                lineHeight: 1.08,
                color: "#ffffff",
                marginBottom: "16px",
              }}
            >
              {game.title}
            </div>
            <div style={{ fontSize: "21px", color: "#a1a1aa" }}>
              Complete Radio Station &amp; Soundtrack Archive
            </div>
          </div>

          <div
            style={{
              display: "flex",
              flexDirection: "column",
              justifyContent: "center",
              width: "48%",
              backgroundColor: "rgba(24, 24, 27, 0.92)",
              border: "1px solid #27272a",
              borderRadius: "16px",
              padding: "22px 26px",
              gap: "14px",
            }}
          >
            <div style={{ fontSize: "14px", fontWeight: 700, color: "#fbbf24", letterSpacing: "1.5px" }}>
              INDEXED STATIONS &amp; SCORES
            </div>
            {topCols.map((c, idx) => (
              <div
                key={idx}
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  borderBottom: idx < topCols.length - 1 ? "1px solid #27272a" : "none",
                  paddingBottom: idx < topCols.length - 1 ? "10px" : "0px",
                }}
              >
                <div style={{ fontSize: "19px", fontWeight: 700, color: "#f4f4f5" }}>
                  {c.title.length > 28 ? `${c.title.slice(0, 27)}…` : c.title}
                </div>
                <div style={{ fontSize: "15px", fontWeight: 700, color: "#fbbf24" }}>
                  {c.frequency_mhz || `${c.track_count} tracks`}
                </div>
              </div>
            ))}
          </div>
        </div>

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
          <span>movieradiodb.com/game/{slug}</span>
          <span>Radio Dials • Composer Credits • Vinyl Releases</span>
        </div>
      </div>
    ),
    { width: 1200, height: 630 }
  );
}
