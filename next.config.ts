import type { NextConfig } from "next";

const cspHeader = [
  "default-src 'self'",
  "script-src 'self' 'unsafe-inline' https://js-cdn.music.apple.com https://pagead2.googlesyndication.com https://partner.googleadservices.com https://tpc.googlesyndication.com https://www.googletagservices.com https://adservice.google.com https://*.adtrafficquality.google",
  "style-src 'self' 'unsafe-inline'",
  "img-src 'self' data: https://i.scdn.co https://is1-ssl.mzstatic.com https://pagead2.googlesyndication.com https://googleads.g.doubleclick.net https://tpc.googlesyndication.com https://*.adtrafficquality.google https://www.google.com",
  "font-src 'self' data:",
  "connect-src 'self' https://api.spotify.com https://accounts.spotify.com https://api.music.apple.com https://itunes.apple.com https://streaming.live365.com https://*.live365.com https://*.cdnstream.com https://*.cdnstream1.com https://pagead2.googlesyndication.com https://googleads.g.doubleclick.net https://*.adtrafficquality.google",
  "media-src 'self' https://audio-ssl.itunes.apple.com https://streaming.live365.com https://*.live365.com https://*.cdnstream.com https://*.cdnstream1.com",
  "frame-src https://live365.com https://open.spotify.com https://embed.music.apple.com https://www.youtube.com https://www.youtube-nocookie.com https://googleads.g.doubleclick.net https://tpc.googlesyndication.com https://www.google.com https://*.adtrafficquality.google",
  "base-uri 'self'",
  "form-action 'self'",
  "frame-ancestors 'none'",
  "upgrade-insecure-requests"
].join("; ");

const nextConfig: NextConfig = {
  poweredByHeader: false,
  async redirects() {
    return [
      { source: "/artist/ruslana", destination: "/dj/ruslana", permanent: true },
      { source: "/dj/ruslana-lyzhychko", destination: "/artist/ruslana-lyzhychko", permanent: true },
      { source: "/artist/kevin-gill", destination: "/dj/kevin-gill", permanent: true },
      { source: "/artist/adam-first", destination: "/dj/adam-first", permanent: true },
    ];
  },
  async headers() {
    return [
      {
        source: "/embed/:path*",
        headers: [
          { key: "Content-Security-Policy", value: cspHeader.replace("frame-ancestors 'none'", "frame-ancestors *") },
          { key: "Strict-Transport-Security", value: "max-age=63072000; includeSubDomains; preload" },
          { key: "X-Content-Type-Options", value: "nosniff" },
          { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
        ],
      },
      {
        source: "/((?!embed/).*)", 
        headers: [
          { key: "Content-Security-Policy", value: cspHeader },
          { key: "Strict-Transport-Security", value: "max-age=63072000; includeSubDomains; preload" },
          { key: "X-Frame-Options", value: "DENY" },
          { key: "X-Content-Type-Options", value: "nosniff" },
          { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
          { key: "Permissions-Policy", value: "camera=(), microphone=(), geolocation=(), payment=()" },
        ],
      },
    ];
  },
};

export default nextConfig;
