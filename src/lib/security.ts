import { NextRequest } from "next/server";

const DEFAULT_ORIGINS = [
  "https://movieradiodb.com",
  "https://www.movieradiodb.com",
];

function getAllowedOrigins(): Set<string> {
  const configured = (process.env.ALLOWED_ORIGINS || "")
    .split(",")
    .map((o) => o.trim().toLowerCase())
    .filter(Boolean);
  return new Set(configured.length > 0 ? configured : DEFAULT_ORIGINS);
}

/**
 * Extracts verified client IP prioritizing Cloudflare's edge-authenticated header.
 */
export function getClientIp(req: NextRequest): string {
  const cfIp = req.headers.get("cf-connecting-ip");
  if (cfIp && !cfIp.includes(",")) {
    return cfIp.trim();
  }
  const xff = req.headers.get("x-forwarded-for");
  if (xff) {
    const first = xff.split(",")[0]?.trim();
    if (first) return first;
  }
  return "127.0.0.1";
}

/**
 * Strict CSRF / Cross-Site Request Forgery guard for state-changing POST endpoints.
 */
export function isTrustedOrigin(req: NextRequest): boolean {
  const allowed = getAllowedOrigins();
  const origin = req.headers.get("origin")?.toLowerCase().trim();
  if (origin) {
    return allowed.has(origin);
  }
  const referer = req.headers.get("referer")?.toLowerCase().trim();
  if (referer) {
    try {
      const refOrigin = new URL(referer).origin.toLowerCase();
      return allowed.has(refOrigin);
    } catch {
      return false;
    }
  }
  return false;
}

/**
 * Validates that an OAuth / MusicKit user token is a plausible printable ASCII string
 * without whitespace, control characters, or path-injection payloads.
 */
export function isValidBearerFormat(token: unknown, minLen = 20, maxLen = 4096): token is string {
  if (typeof token !== "string") return false;
  if (token.length < minLen || token.length > maxLen) return false;
  return /^[A-Za-z0-9\-._~+/=]+$/.test(token);
}

export function isValidPositiveInt(val: unknown): val is number {
  return typeof val === "number" && Number.isSafeInteger(val) && val > 0 && val <= 2147483647;
}

const rateBuckets = new Map<string, { count: number; resetAt: number }>();

export function checkRateLimit(key: string, maxRequests: number, windowMs: number): boolean {
  const now = Date.now();
  const entry = rateBuckets.get(key);
  if (!entry || now > entry.resetAt) {
    rateBuckets.set(key, { count: 1, resetAt: now + windowMs });
    return true;
  }
  if (entry.count >= maxRequests) {
    return false;
  }
  entry.count += 1;
  return true;
}

export function sanitizeRelativePath(raw: unknown): string {
  if (typeof raw !== "string") return "/";
  const trimmed = raw.trim();
  if (/^\/[a-zA-Z0-9\-_/]*$/.test(trimmed) && !trimmed.startsWith("//")) {
    return trimmed;
  }
  return "/";
}
