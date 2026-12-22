import { NextResponse } from "next/server";

export async function GET() {
  const siteUrl = (process.env.NEXT_PUBLIC_SITE_URL || "https://movieradiodb.com").replace(/\/+$/, "");

  const body = `User-agent: *
Allow: /
Allow: /api/og/
Disallow: /api/
Disallow: /cdn-cgi/

Sitemap: ${siteUrl}/sitemap.xml
`;

  return new NextResponse(body, {
    status: 200,
    headers: {
      "Content-Type": "text/plain; charset=utf-8",
      "Cache-Control": "public, max-age=3600, s-maxage=3600",
    },
  });
}
