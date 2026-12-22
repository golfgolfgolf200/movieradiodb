import { NextRequest, NextResponse } from "next/server";
import { appendFile } from "node:fs/promises";
import { timingSafeEqual } from "node:crypto";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

const LOG_PATH = "/var/log/movieradiodb/access.log";

function sanitizeField(val: unknown, maxLen: number): string {
  if (typeof val !== "string") return "-";
  const cleaned = val.replace(/[\x00-\x1f\x7f"\\]/g, " ").trim();
  return cleaned ? cleaned.slice(0, maxLen) : "-";
}

function formatClfDate(d: Date): string {
  const months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  const pad = (n: number) => String(n).padStart(2, "0");
  return `${pad(d.getUTCDate())}/${months[d.getUTCMonth()]}/${d.getUTCFullYear()}:${pad(d.getUTCHours())}:${pad(d.getUTCMinutes())}:${pad(d.getUTCSeconds())} +0000`;
}

export async function POST(req: NextRequest) {
  const expected = process.env.INTERNAL_LOG_TOKEN || "";
  const provided = req.headers.get("x-internal-log-token") || "";
  if (!expected || expected.length !== provided.length) {
    return new NextResponse(null, { status: 404 });
  }
  if (!timingSafeEqual(Buffer.from(expected), Buffer.from(provided))) {
    return new NextResponse(null, { status: 404 });
  }

  try {
    const data = await req.json();
    const method = sanitizeField(data.method, 12);
    const path = sanitizeField(data.path, 256);
    const referer = sanitizeField(data.referer, 256);
    const ua = sanitizeField(data.ua, 384);
    const rawStatus = Number(data.status);
    const status = Number.isInteger(rawStatus) && rawStatus >= 100 && rawStatus <= 599 ? rawStatus : 200;
    const line = `0.0.0.0 - - [${formatClfDate(new Date())}] "${method} ${path} HTTP/1.1" ${status} 0 "${referer}" "${ua}"\n`;
    await appendFile(LOG_PATH, line, { encoding: "utf8", mode: 0o640 });
  } catch {
    // Non-blocking best-effort telemetry
  }
  return new NextResponse(null, { status: 204 });
}
