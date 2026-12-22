import { NextResponse } from "next/server";
import { pool } from "@/lib/db";

export const dynamic = "force-dynamic";

export async function GET() {
  try {
    await pool.query("SELECT 1");
    return NextResponse.json({ status: "healthy", service: "movieradiodb", db: "connected" }, { status: 200 });
  } catch {
    return NextResponse.json({ status: "degraded", service: "movieradiodb", db: "unreachable" }, { status: 503 });
  }
}
