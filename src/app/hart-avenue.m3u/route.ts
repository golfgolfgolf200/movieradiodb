import { NextResponse } from "next/server";

export const dynamic = "force-static";

export async function GET() {
  const body = [
    "#EXTM3U",
    "#EXTINF:-1,Hart Avenue FM (128kbps Live Stream)",
    "https://streaming.live365.com/a33857",
    "",
  ].join("\r\n");

  return new NextResponse(body, {
    status: 200,
    headers: {
      "Content-Type": "audio/x-mpegurl; charset=utf-8",
      "Content-Disposition": 'attachment; filename="hart-avenue.m3u"',
      "Cache-Control": "public, max-age=3600",
    },
  });
}
