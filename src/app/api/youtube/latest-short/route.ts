import { NextResponse } from "next/server";

export const revalidate = 300;

export async function GET() {
  try {
    const res = await fetch("https://www.youtube.com/@HartAvenue/shorts", {
      headers: {
        "User-Agent":
          "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36",
      },
      next: { revalidate: 300 },
    });
    const html = await res.text();
    const match = html.match(/\/shorts\/([a-zA-Z0-9_-]{11})/);
    const videoId = match ? match[1] : "8oBvbDjPqX8";
    return NextResponse.json({ videoId });
  } catch {
    return NextResponse.json({ videoId: "8oBvbDjPqX8" });
  }
}
