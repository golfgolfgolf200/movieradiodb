import Script from "next/script";
import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";
import { GlobalFooterAndCompliance } from "@/components/GlobalFooterAndCompliance";
import { HeaderSearch } from "@/components/HeaderSearch";
import { HartAvenueBackdrop, HartThemeBar } from "@/components/HartAvenueBackdrop";
import { OSAnnouncementBubble } from "@/components/OSAnnouncementBubble";
import { StickyLive365Dock } from "@/components/StickyLive365Dock";

export const metadata: Metadata = {
  title: {
    default: "MovieRadioDB — Movie Radio Stations, Film Soundtracks & Cinema Score Archive",
    template: "%s | MovieRadioDB",
  },
  description:
    "Searchable metadata database of movie radio stations, fictional DJs, needle-drop soundtracks, original film scores, and vinyl releases with instant Spotify and Apple Music playlist export.",
  metadataBase: new URL(process.env.NEXT_PUBLIC_SITE_URL || "https://movieradiodb.com"),
  alternates: {
    types: {
      "application/rss+xml": [
        { url: "https://movieradiodb.com/feed.xml", title: "MovieRadioDB — New Movie Radio Stations, Film Scores & Vinyl Drops" },
      ],
    },
  },
  icons: {
    icon: [
      { url: "/favicon.ico?v=3", sizes: "16x16 32x32 48x48" },
      { url: "/favicon-96x96.png?v=3", sizes: "96x96", type: "image/png" },
      { url: "/icon.png?v=3", sizes: "192x192", type: "image/png" },
      { url: "/icon-512.png?v=3", sizes: "512x512", type: "image/png" },
    ],
    shortcut: "/favicon.ico?v=3",
    apple: [{ url: "/apple-icon.png?v=3", sizes: "180x180", type: "image/png" }],
  },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark" data-theme="neon-synth">
      <head>
        <script
          async
          src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-7404108808146866"
          crossOrigin="anonymous"
        />
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{
            __html: JSON.stringify({
              "@context": "https://schema.org",
              "@graph": [
                {
                  "@type": "WebSite",
                  "@id": "https://movieradiodb.com/#website",
                  "url": "https://movieradiodb.com",
                  "name": "MovieRadioDB",
                  "description": "Searchable metadata archive of movie radio stations, fictional film DJs, needle-drop soundtracks, and original motion picture scores.",
                  "potentialAction": {
                    "@type": "SearchAction",
                    "target": "https://movieradiodb.com/?q={search_term_string}",
                    "query-input": "required name=search_term_string"
                  }
                },
                {
                  "@type": "Organization",
                  "@id": "https://movieradiodb.com/#organization",
                  "name": "MovieRadioDB",
                  "url": "https://movieradiodb.com",
                  "logo": "https://movieradiodb.com/icon-512.png",
                  "sameAs": [
                    "https://gameradiodb.com",
                    "https://hartavenue.tech",
                    "https://hartavenuebrowser.tech"
                  ]
                }
              ]
            }),
          }}
        />
      </head>
      <body className="min-h-screen flex flex-col bg-[var(--bg)] text-[var(--text)] antialiased selection:bg-[var(--accent2)]/30 selection:text-[var(--text)] relative">
        <HartAvenueBackdrop />
        <header className="sticky top-0 z-40 border-b border-zinc-800/90 bg-zinc-950/90 backdrop-blur">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-4">
            <Link href="/" className="flex items-center gap-3 group shrink-0">
              <img src="/icon.png?v=3" alt="Hart Avenue" width={28} height={28} className="rounded-md object-cover shadow-sm shadow-pink-500/30" />
              <span className="font-mono text-lg font-bold tracking-tight text-zinc-100 group-hover:text-amber-400 transition-colors">
                MOVIERADIO<span className="text-amber-400">DB</span>
              </span>
            </Link>

            <HeaderSearch />

            <nav className="hidden lg:flex items-center gap-5 text-sm text-zinc-400 shrink-0">
              <Link href="/#games-directory" className="hover:text-amber-400 transition-colors">
                All Movies
              </Link>
              <Link href="/tuner" className="text-emerald-400 hover:text-emerald-300 font-medium transition-colors flex items-center gap-1.5">
                <span className="inline-block w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
                FM Tuner
              </Link>
              <Link href="/?type=radio_station" className="hover:text-amber-400 transition-colors">
                Radio Stations
              </Link>
              <Link href="/?type=ost" className="hover:text-amber-400 transition-colors">
                Soundtracks
              </Link>
              <Link href="/moments" className="hover:text-amber-400 transition-colors">
                Scene Finder
              </Link>
              <Link href="/passport" className="hover:text-amber-400 transition-colors">
                Audio Passport
              </Link>
              <Link href="/vinyl" className="text-amber-400/90 hover:text-amber-300 font-medium transition-colors">
                Vinyl &amp; CDs
              </Link>
              <Link href="/browser" className="text-cyan-400 hover:text-cyan-300 font-medium transition-colors">
                Browser
              </Link>
              <Link href="/news" className="text-fuchsia-400 hover:text-fuchsia-300 font-medium transition-colors">
                Tech News
              </Link>
            </nav>
          </div>
        </header>

        <div className="relative z-10 border-b border-[var(--border)] bg-[var(--panel)]/90 backdrop-blur px-4 py-1.5">
          <div className="max-w-7xl mx-auto flex flex-wrap items-center justify-between gap-2">
            <div className="flex flex-wrap items-center gap-3"><span className="text-[11px] font-mono uppercase tracking-wider text-[var(--accent2)]">Hart Avenue Visual Engine · 75s Scenic Deck</span><OSAnnouncementBubble href="/os" /></div>
            <HartThemeBar />
          </div>
        </div>
        <main className="relative z-10 flex-1">{children}</main>

        <div className="relative z-10 pb-14"><GlobalFooterAndCompliance /></div>
        <StickyLive365Dock />
              <Script src="/stats/script.js" data-host-url="/stats" data-website-id="a61214d8-a9b9-4faa-8338-c474bf8c83ac" strategy="afterInteractive" />
      </body>
    </html>
  );
}
