import { NextResponse } from "next/server";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function GET() {
  try {
    const upstream = await fetch("http://127.0.0.1:3007/script.js", {
      signal: AbortSignal.timeout(3000),
      cache: "no-store",
    });
    if (!upstream.ok) {
      return new NextResponse("// unavailable", { status: 502 });
    }
    const body = await upstream.text();
    return new NextResponse(body, {
      status: 200,
      headers: {
        "Content-Type": "application/javascript; charset=utf-8",
        "Cache-Control": "public, max-age=86400, s-maxage=86400",
        "X-Content-Type-Options": "nosniff",
      },
    });
  } catch {
    return new NextResponse("// timeout", { status: 504 });
  }
}
