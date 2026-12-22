import { NextRequest, NextResponse } from "next/server";

export async function GET(req: NextRequest) {
  const siteUrl = (process.env.NEXT_PUBLIC_SITE_URL || "https://movieradiodb.com").replace(/\/$/, "");
  const code = req.nextUrl.searchParams.get("code");
  const state = req.nextUrl.searchParams.get("state");
  const savedState = req.cookies.get("sp_oauth_state")?.value;
  const returnTo = req.cookies.get("sp_return_to")?.value || "/";

  if (!code || !state || !savedState || state !== savedState) {
    return NextResponse.redirect(`${siteUrl}${returnTo}?spotify=auth_error`);
  }

  const clientId = (process.env.SPOTIFY_CLIENT_ID || "").trim();
  const clientSecret = (process.env.SPOTIFY_CLIENT_SECRET || "").trim();
  const basicAuth = Buffer.from(`${clientId}:${clientSecret}`).toString("base64");

  const tokenRes = await fetch("https://accounts.spotify.com/api/token", {
    method: "POST",
    headers: {
      Authorization: `Basic ${basicAuth}`,
      "Content-Type": "application/x-www-form-urlencoded",
    },
    body: new URLSearchParams({
      grant_type: "authorization_code",
      code,
      redirect_uri: `${siteUrl}/api/spotify/callback`,
    }),
  });

  if (!tokenRes.ok) {
    return NextResponse.redirect(`${siteUrl}${returnTo}?spotify=token_error`);
  }

  const tokenData = (await tokenRes.json()) as { access_token: string; expires_in: number };
  const res = NextResponse.redirect(`${siteUrl}${returnTo}?spotify=connected`);
  res.cookies.set("sp_access_token", tokenData.access_token, {
    httpOnly: true,
    secure: true,
    sameSite: "lax",
    path: "/",
    maxAge: Math.min(tokenData.expires_in || 3600, 3600),
  });
  res.cookies.delete("sp_oauth_state");
  res.cookies.delete("sp_return_to");
  return res;
}
