import crypto from "crypto";
import { NextRequest, NextResponse } from "next/server";

export async function GET(req: NextRequest) {
  const clientId = (process.env.SPOTIFY_CLIENT_ID || "").trim();
  const siteUrl = (process.env.NEXT_PUBLIC_SITE_URL || "https://movieradiodb.com").replace(/\/$/, "");
  const returnTo = req.nextUrl.searchParams.get("returnTo") || "/";

  if (!clientId || clientId.startsWith("your_")) {
    return NextResponse.json(
      { error: "Spotify OAuth is not configured on this server yet." },
      { status: 503 }
    );
  }

  const state = crypto.randomBytes(16).toString("hex");
  const safeReturn = returnTo.startsWith("/") && !returnTo.startsWith("//") ? returnTo : "/";

  const params = new URLSearchParams({
    response_type: "code",
    client_id: clientId,
    scope: "playlist-modify-public playlist-modify-private ugc-image-upload",
    redirect_uri: `${siteUrl}/api/spotify/callback`,
    state,
  });

  const res = NextResponse.redirect(`https://accounts.spotify.com/authorize?${params.toString()}`);
  res.cookies.set("sp_oauth_state", state, {
    httpOnly: true,
    secure: true,
    sameSite: "lax",
    path: "/",
    maxAge: 600,
  });
  res.cookies.set("sp_return_to", safeReturn, {
    httpOnly: true,
    secure: true,
    sameSite: "lax",
    path: "/",
    maxAge: 600,
  });
  return res;
}
