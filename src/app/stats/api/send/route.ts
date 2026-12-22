import { NextRequest, NextResponse } from "next/server";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

const MAX_PAYLOAD_BYTES = 8192;

export async function POST(req: NextRequest) {
  const contentType = (req.headers.get("content-type") || "").toLowerCase();
  if (!contentType.includes("application/json")) {
    return NextResponse.json({ error: "Unsupported Media Type" }, { status: 415 });
  }

  const declaredLen = Number(req.headers.get("content-length") || "0");
  if (declaredLen > MAX_PAYLOAD_BYTES) {
    return NextResponse.json({ error: "Payload Too Large" }, { status: 413 });
  }

  let rawBody: string;
  try {
    rawBody = await req.text();
  } catch {
    return NextResponse.json({ error: "Invalid body" }, { status: 400 });
  }

  if (Buffer.byteLength(rawBody, "utf8") > MAX_PAYLOAD_BYTES) {
    return NextResponse.json({ error: "Payload Too Large" }, { status: 413 });
  }

  const clientIp =
    req.headers.get("cf-connecting-ip")?.split(",")[0]?.trim() ||
    req.headers.get("true-client-ip")?.split(",")[0]?.trim() ||
    req.headers.get("x-real-ip")?.trim() ||
    req.headers.get("x-forwarded-for")?.split(",")[0]?.trim() ||
    "0.0.0.0";
  const userAgent = (req.headers.get("user-agent") || "").slice(0, 512);

  try {
    const upstream = await fetch("http://127.0.0.1:3007/api/send", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "CF-Connecting-IP": clientIp,
        "User-Agent": userAgent,
      },
      body: rawBody,
      signal: AbortSignal.timeout(3000),
    });
    const text = await upstream.text();
    return new NextResponse(text, {
      status: upstream.status,
      headers: {
        "Content-Type": "application/json; charset=utf-8",
        "Cache-Control": "no-store",
      },
    });
  } catch {
    return NextResponse.json({ ok: false }, { status: 202 });
  }
}
