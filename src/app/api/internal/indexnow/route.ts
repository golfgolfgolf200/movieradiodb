import { NextRequest, NextResponse } from "next/server";
import { timingSafeEqual } from "node:crypto";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

const ALLOWED_HOST = "movieradiodb.com";
const ALLOWED_PATH_RE = /^\/(?:$|(?:sitemap|feed)\.xml$|(?:stations|soundtracks|scores|movies|vinyl|tuner|moments|passport|hubs|(?:movie|game|station|artist|song|dj|genre|platform|hub)\/[a-z0-9-]+)$)$/;
const MAX_URLS = 500;

function verifyBearerToken(req: NextRequest): boolean {
  const expected = process.env.INDEXNOW_ADMIN_TOKEN || "";
  const auth = req.headers.get("authorization") || "";
  if (!expected || !auth.startsWith("Bearer ")) return false;
  const provided = auth.slice(7).trim();
  if (expected.length !== provided.length) return false;
  return timingSafeEqual(Buffer.from(expected), Buffer.from(provided));
}

export async function POST(req: NextRequest) {
  if (!verifyBearerToken(req)) {
    return new NextResponse(null, { status: 404 });
  }

  const indexNowKey = (process.env.INDEXNOW_KEY || "").trim();
  if (!/^[a-f0-9]{32}$/.test(indexNowKey)) {
    return NextResponse.json({ error: "IndexNow key not configured." }, { status: 500 });
  }

  let body: { urls?: unknown };
  try {
    body = await req.json();
  } catch {
    return NextResponse.json({ error: "Invalid JSON body." }, { status: 400 });
  }

  if (!Array.isArray(body.urls) || body.urls.length === 0) {
    return NextResponse.json({ error: "Provide a non-empty 'urls' array." }, { status: 400 });
  }
  if (body.urls.length > MAX_URLS) {
    return NextResponse.json({ error: `Maximum ${MAX_URLS} URLs per batch.` }, { status: 413 });
  }

  const validatedUrls: string[] = [];
  for (const raw of body.urls) {
    if (typeof raw !== "string") {
      return NextResponse.json({ error: "All entries in 'urls' must be strings." }, { status: 400 });
    }
    let parsed: URL;
    try {
      parsed = raw.startsWith("/") ? new URL(raw, `https://${ALLOWED_HOST}`) : new URL(raw);
    } catch {
      return NextResponse.json({ error: `Malformed URL: ${raw}` }, { status: 400 });
    }
    if (parsed.protocol !== "https:" || parsed.hostname !== ALLOWED_HOST || parsed.search || parsed.hash) {
      return NextResponse.json({ error: `Disallowed URL host/query: ${raw}` }, { status: 400 });
    }
    if (!ALLOWED_PATH_RE.test(parsed.pathname)) {
      return NextResponse.json({ error: `Disallowed URL path: ${parsed.pathname}` }, { status: 400 });
    }
    validatedUrls.push(`https://${ALLOWED_HOST}${parsed.pathname}`);
  }

  const uniqueUrls = Array.from(new Set(validatedUrls));

  try {
    const upstream = await fetch("https://api.indexnow.org/indexnow", {
      method: "POST",
      headers: { "Content-Type": "application/json; charset=utf-8" },
      body: JSON.stringify({
        host: ALLOWED_HOST,
        key: indexNowKey,
        keyLocation: `https://${ALLOWED_HOST}/${indexNowKey}.txt`,
        urlList: uniqueUrls,
      }),
      signal: AbortSignal.timeout(5000),
    });

    const responseText = await upstream.text();
    return NextResponse.json(
      {
        submitted: uniqueUrls.length,
        upstreamStatus: upstream.status,
        detail: responseText || "Accepted",
      },
      { status: upstream.ok ? 200 : 502 }
    );
  } catch {
    return NextResponse.json({ error: "Upstream IndexNow timeout or network error." }, { status: 504 });
  }
}
