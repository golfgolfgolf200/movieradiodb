import { NextResponse } from "next/server";
import fs from "node:fs";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

const CACHE_FILE = "/var/lib/movieradiodb/live_news.json";

export async function GET() {
  try {
    if (fs.existsSync(CACHE_FILE)) {
      const raw = fs.readFileSync(CACHE_FILE, "utf-8");
      const parsed = JSON.parse(raw);
      return NextResponse.json(parsed, {
        headers: {
          "Access-Control-Allow-Origin": "*",
          "Access-Control-Allow-Methods": "GET, OPTIONS",
          "Cache-Control": "public, max-age=180",
        },
      });
    }
  } catch {
    // Fall through to fallback payload
  }

  return NextResponse.json(
    {
      feed: "Hart Avenue & MovieRadioDB Live Security & Tech Intelligence",
      updated_at: new Date().toISOString(),
      sources: [
        "Vitalik Buterin",
        "Sundar Pichai",
        "Sergey Brin / Google AI",
        "Matthew Prince / Cloudflare",
        "OpenSSH",
        "Node.js",
        "FBI Cyber / IC3",
        "Official CVE / CISA KEV",
      ],
      articles: [],
    },
    {
      headers: {
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Methods": "GET, OPTIONS",
        "Cache-Control": "public, max-age=60",
      },
    }
  );
}
