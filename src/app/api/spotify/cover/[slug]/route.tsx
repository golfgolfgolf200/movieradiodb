import { ImageResponse } from "next/og";
import { NextRequest } from "next/server";
import { execFile } from "child_process";
import { promisify } from "util";
import fs from "fs/promises";
import os from "os";
import path from "path";
import crypto from "crypto";
import { pool } from "@/lib/db";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

const execFileAsync = promisify(execFile);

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
  const [hostsRes, countRes] = await Promise.all([
    pool.query(
      `SELECT dj.name AS dj_name
       FROM collection_hosts ch
       JOIN entities dj ON dj.id = ch.dj_entity_id
       WHERE ch.collection_id = $1
       LIMIT 2`,
      [st.id]
    ),
    pool.query(
      `SELECT COUNT(*)::int AS cnt FROM collection_tracks WHERE collection_id = $1`,
      [st.id]
    ),
  ]);

  const trackCount = countRes.rows[0]?.cnt || 0;
  const hostLine = hostsRes.rows.map((h) => h.dj_name).join(" • ");
  const genres: string[] = Array.isArray(st.genre_tags) ? st.genre_tags.slice(0, 2) : [];
  const badgeText =
    st.frequency_mhz || (st.collection_type === "chiptune" ? "CHIPTUNE OST" : "ORIGINAL OST");

  const imgRes = new ImageResponse(
    (
      <div
        style={{
          width: "640px",
          height: "640px",
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
          backgroundColor: "#09090b",
          backgroundImage:
            "radial-gradient(circle at 82% 18%, rgba(245, 158, 11, 0.24), transparent 52%), radial-gradient(circle at 18% 85%, rgba(16, 185, 129, 0.14), transparent 50%)",
          padding: "42px",
          color: "#f4f4f5",
          fontFamily: "sans-serif",
          border: "4px solid rgba(251, 191, 36, 0.45)",
        }}
      >
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div
            style={{
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              padding: "8px 16px",
              borderRadius: "999px",
              backgroundColor: "rgba(251, 191, 36, 0.16)",
              border: "1px solid rgba(251, 191, 36, 0.55)",
              color: "#fcd34d",
              fontSize: "18px",
              fontWeight: 800,
              letterSpacing: "1px",
            }}
          >
            {badgeText}
          </div>
          <div style={{ fontSize: "17px", fontWeight: 700, color: "#a1a1aa" }}>
            {`${trackCount} TRACKS`}
          </div>
        </div>

        <div style={{ display: "flex", flexDirection: "column", gap: "14px" }}>
          <div style={{ fontSize: "22px", fontWeight: 700, color: "#fbbf24" }}>
            {`${st.game_title}${st.release_year ? ` (${st.release_year})` : ""}`}
          </div>
          <div
            style={{
              fontSize: st.title.length > 24 ? "44px" : "54px",
              fontWeight: 900,
              lineHeight: 1.06,
              color: "#ffffff",
            }}
          >
            {st.title}
          </div>
          {hostLine && (
            <div style={{ fontSize: "20px", color: "#d4d4d8", fontWeight: 600 }}>
              {`Hosted by ${hostLine}`}
            </div>
          )}
          {genres.length > 0 && (
            <div style={{ display: "flex", gap: "10px", marginTop: "4px" }}>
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
                    fontWeight: 700,
                  }}
                >
                  {`#${g}`}
                </div>
              ))}
            </div>
          )}
        </div>

        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            borderTop: "1px solid #27272a",
            paddingTop: "18px",
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: "10px" }}>
            <div
              style={{
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                width: "34px",
                height: "34px",
                borderRadius: "8px",
                border: "2px solid #fbbf24",
                color: "#fbbf24",
                fontSize: "16px",
                fontWeight: 900,
              }}
            >
              FM
            </div>
            <div style={{ display: "flex", fontSize: "22px", fontWeight: 900, letterSpacing: "0.8px" }}>
              <span style={{ color: "#ffffff" }}>MOVIERADIO</span>
              <span style={{ color: "#fbbf24" }}>DB.COM</span>
            </div>
          </div>
          <div style={{ fontSize: "14px", fontWeight: 700, color: "#34d399" }}>
            VERIFIED ARCHIVE
          </div>
        </div>
      </div>
    ),
    { width: 640, height: 640 }
  );

  const pngBuf = Buffer.from(await imgRes.arrayBuffer());
  const id = crypto.randomBytes(8).toString("hex");
  const pngPath = path.join(os.tmpdir(), `mrdb-cover-${id}.png`);
  const jpgPath = path.join(os.tmpdir(), `mrdb-cover-${id}.jpg`);

  try {
    await fs.writeFile(pngPath, pngBuf);
    await execFileAsync("convert", [pngPath, "-quality", "86", jpgPath]);
    const jpgBuf = await fs.readFile(jpgPath);
    return new Response(jpgBuf, {
      headers: {
        "Content-Type": "image/jpeg",
        "Cache-Control": "public, max-age=3600",
      },
    });
  } finally {
    await fs.unlink(pngPath).catch(() => {});
    await fs.unlink(jpgPath).catch(() => {});
  }
}
