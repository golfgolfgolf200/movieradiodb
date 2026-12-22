import { NextResponse } from "next/server";

export const dynamic = "force-static";

export async function GET() {
  const body = [
    "[playlist]",
    "NumberOfEntries=1",
    "File1=https://streaming.live365.com/a33857",
    "Title1=Hart Avenue FM (128kbps Live Stream)",
    "Length1=-1",
    "Version=2",
    "",
  ].join("\r\n");

  return new NextResponse(body, {
    status: 200,
    headers: {
      "Content-Type": "audio/x-scpls; charset=utf-8",
      "Content-Disposition": 'attachment; filename="hart-avenue.pls"',
      "Cache-Control": "public, max-age=3600",
    },
  });
}
