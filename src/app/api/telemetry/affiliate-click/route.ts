import { NextRequest, NextResponse } from "next/server";
import { pool } from "@/lib/db";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

const ALLOWED_PARTNERS = new Set(["amazon", "ebay", "apple_music", "discogs", "stripe"]);

export async function POST(req: NextRequest) {
  let body: Record<string, unknown>;
  try {
    body = await req.json();
  } catch {
    return NextResponse.json({ error: "Invalid JSON" }, { status: 400 });
  }

  const partner = typeof body.partner === "string" ? body.partner.trim() : "";
  if (!ALLOWED_PARTNERS.has(partner)) {
    return NextResponse.json({ error: "Invalid partner" }, { status: 400 });
  }

  const sourcePath = (typeof body.path === "string" ? body.path : "/").slice(0, 255);
  const label = (typeof body.label === "string" ? body.label : "").slice(0, 120);
  const destination = (typeof body.destination === "string" ? body.destination : "").slice(0, 500);

  try {
    await pool.query(
      `INSERT INTO affiliate_clicks (partner, source_path, link_label, destination_url)
       VALUES ($1, $2, $3, $4)`,
      [partner, sourcePath, label, destination]
    );
  } catch {
    // Non-blocking telemetry
  }

  return NextResponse.json({ ok: true }, { status: 202 });
}
