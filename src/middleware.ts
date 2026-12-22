import { NextRequest, NextResponse } from "next/server";

interface Bucket {
  count: number;
  resetAt: number;
}

const ipBuckets = new Map<string, Bucket>();
const MAX_BUCKETS = 10_000;
let lastPrune = Date.now();

function extractClientIp(req: NextRequest): string {
  const cfIp = req.headers.get("cf-connecting-ip");
  if (cfIp && !cfIp.includes(",")) return cfIp.trim();
  const trueClient = req.headers.get("true-client-ip");
  if (trueClient && !trueClient.includes(",")) return trueClient.trim();
  const realIp = req.headers.get("x-real-ip");
  if (realIp && !realIp.includes(",")) return realIp.trim();
  const xff = req.headers.get("x-forwarded-for");
  if (xff) {
    const first = xff.split(",")[0]?.trim();
    if (first && first !== "127.0.0.1" && first !== "::1") return first;
  }
  const ua = (req.headers.get("user-agent") || "anon").slice(0, 48);
  return `local:${ua}`;
}

export function middleware(req: NextRequest) {
  const pathname = req.nextUrl.pathname;
  if (pathname.startsWith("/api/internal/")) {
    return NextResponse.next();
  }

  const uaRaw = req.headers.get("user-agent") || "";
  const ua = uaRaw.toLowerCase();
  if (ua.includes("sqlmap") || ua.includes("nikto") || ua.includes("masscan") || ua.includes("zgrab")) {
    return NextResponse.json({ error: "Forbidden" }, { status: 403 });
  }

  // Block fake Chrome spoofers (Chrome >= 155 without legitimate Meta/Google/Bing crawler tag),
  // Puppeteer/Playwright iOS 13.2.3 preset, aggressive spoofed scrapers, and WP/env probes
  const isLegitBot =
    ua.includes("googlebot") ||
    ua.includes("bingbot") ||
    ua.includes("meta-webindexer") ||
    ua.includes("meta-externalagent") ||
    ua.includes("facebookexternalhit") ||
    ua.includes("gptbot") ||
    ua.includes("oai-searchbot") ||
    ua.includes("ahrefsbot") ||
    ua.includes("exasearchbot");

  const chromeMatch = uaRaw.match(/Chrome\/(\d+)\./);
  const chromeMajor = chromeMatch ? Number(chromeMatch[1]) : 0;
  const isFakeChrome = chromeMajor >= 155 && !isLegitBot;
  const isPuppeteerMobile = uaRaw.includes("iPhone OS 13_2_3") && uaRaw.includes("Version/13.0.3");
  const isBlockedScraper =
    ua.includes("epochal-search") ||
    ua.includes("reflectionbot") ||
    ua.includes("headlesschrome") ||
    ua.includes("python-requests") ||
    ua.includes("go-http-client");
  const isProbePath =
    pathname.startsWith("/wp-") ||
    pathname === "/xmlrpc.php" ||
    pathname.startsWith("/.env");

  if (isFakeChrome || isPuppeteerMobile || isBlockedScraper || isProbePath) {
    const logToken = process.env.INTERNAL_LOG_TOKEN;
    if (logToken) {
      fetch("http://127.0.0.1:3015/api/internal/crawl-log", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "x-internal-log-token": logToken,
        },
        body: JSON.stringify({
          method: req.method,
          path: pathname,
          status: 403,
          referer: req.headers.get("referer") || "-",
          ua: uaRaw,
        }),
      }).catch(() => {});
    }
    return new NextResponse("Forbidden", { status: 403 });
  }

  const isStatsSend = pathname === "/stats/api/send";
  const isApi = pathname.startsWith("/api/") || isStatsSend;
  if (isApi) {
    const maxBytes = isStatsSend ? 8192 : 4096;
    const contentLength = Number(req.headers.get("content-length") || "0");
    if (contentLength > maxBytes) {
      return NextResponse.json({ error: "Payload exceeds limit." }, { status: 413 });
    }
  }

  const isPrefetch =
    req.headers.get("next-router-prefetch") === "1" ||
    req.headers.get("purpose") === "prefetch";

  const now = Date.now();
  if (now - lastPrune > 60_000 || ipBuckets.size > MAX_BUCKETS) {
    for (const [k, v] of ipBuckets.entries()) {
      if (now > v.resetAt) ipBuckets.delete(k);
    }
    if (ipBuckets.size > MAX_BUCKETS) {
      ipBuckets.clear();
    }
    lastPrune = now;
  }

  if (!isPrefetch) {
    const ip = extractClientIp(req);
    const bucketPrefix = isStatsSend ? "stats" : isApi ? "api" : "ssr";
    const limit = isStatsSend ? 60 : isApi ? 120 : 120;
    const key = `${bucketPrefix}:${ip}`;
    const windowMs = 60_000;

    const bucket = ipBuckets.get(key);
    if (!bucket || now > bucket.resetAt) {
      ipBuckets.set(key, { count: 1, resetAt: now + windowMs });
    } else if (bucket.count >= limit) {
      const retryAfter = Math.max(1, Math.ceil((bucket.resetAt - now) / 1000));
      return new NextResponse("Too Many Requests", {
        status: 429,
        headers: {
          "Retry-After": String(retryAfter),
          "RateLimit-Limit": String(limit),
          "RateLimit-Remaining": "0",
        },
      });
    } else {
      bucket.count += 1;
    }
  }

  const logToken = process.env.INTERNAL_LOG_TOKEN;
  if (logToken && req.method !== "OPTIONS" && !isApi && !isPrefetch && !pathname.startsWith("/stats/")) {
    fetch("http://127.0.0.1:3015/api/internal/crawl-log", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "x-internal-log-token": logToken,
      },
      body: JSON.stringify({
        method: req.method,
        path: pathname,
        referer: req.headers.get("referer") || "-",
        ua: uaRaw,
      }),
    }).catch(() => {});
  }

  return NextResponse.next();
}

export const config = {
  matcher: [
    "/",
    "/tuner",
    "/passport",
    "/moments",
    "/gifts",
    "/advertise",
    "/vinyl",
    "/stations",
    "/soundtracks",
    "/chiptunes",
    "/sitemap.xml",
    "/robots.txt",
    "/stats/api/send",
    "/api/:path*",
    "/station/:path*",
    "/game/:path*",
    "/artist/:path*",
    "/song/:path*",
    "/dj/:path*",
    "/genre/:path*",
    "/platform/:path*",
  ],
};
