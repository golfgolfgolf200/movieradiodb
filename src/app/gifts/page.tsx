import type { Metadata } from "next";
import Link from "next/link";
import { buildCommerceLinks } from "@/lib/monetization";

export const dynamic = "force-dynamic";

export const metadata: Metadata = {
  title: "Holiday Gamer Audio & VGM Vinyl Gift Guide (2026)",
  description:
    "Curated gift guide for movie music fans: audiophile gaming headsets, starter turntables for VGM vinyl records, and deluxe soundtrack LP box sets.",
  alternates: { canonical: "https://movieradiodb.com/gifts" },
};

interface GiftItem {
  category: string;
  badge: string;
  name: string;
  searchQuery: string;
  bestFor: string;
  whyGamersLoveIt: string;
}

const GIFT_SECTIONS: Array<{
  id: string;
  title: string;
  subtitle: string;
  items: GiftItem[];
}> = [
  {
    id: "headsets",
    title: "1. Audiophile Gaming Headsets & Open-World Headphones",
    subtitle: "Engineered to bring out sub-bass synth lines, orchestral layering, and spatial in-game radio mixes.",
    items: [
      {
        category: "Wireless Planar Magnetic",
        badge: "Flagship Pick",
        name: "Audeze Maxwell Wireless Gaming Headset",
        searchQuery: "Audeze Maxwell Wireless Gaming Headset",
        bestFor: "PC, PlayStation & Xbox audiophiles",
        whyGamersLoveIt:
          "90mm planar magnetic drivers deliver studio-grade separation on complex scores like Cyberpunk 2077, DOOM, and Nier: Automata with 80+ hour battery life.",
      },
      {
        category: "Dual-Wireless + Swappable Battery",
        badge: "All-Day Comfort",
        name: "SteelSeries Arctis Nova Pro Wireless",
        searchQuery: "SteelSeries Arctis Nova Pro Wireless",
        bestFor: "Multi-console & marathon RPG sessions",
        whyGamersLoveIt:
          "Simultaneous 2.4GHz game audio + Bluetooth lets you mix custom Spotify game-radio playlists over live gameplay, backed by hot-swappable dual batteries.",
      },
      {
        category: "Open-Back Studio Reference",
        badge: "Pure Soundtrack Listening",
        name: "Sennheiser HD 560S Open-Back Headphones",
        searchQuery: "Sennheiser HD 560S Headphones",
        bestFor: "Symphonic OSTs & late-night listening",
        whyGamersLoveIt:
          "Wide, natural open-back soundstage makes acoustic scores like Skyrim, The Witcher 3, and Minecraft Volume Alpha feel live in the room.",
      },
    ],
  },
  {
    id: "turntables",
    title: "2. Turntables & Desktop Monitors for VGM Vinyl Collectors",
    subtitle: "Safe, counterweight-balanced record players that protect rare color-variant movie LPs.",
    items: [
      {
        category: "Automatic Belt-Drive Turntable",
        badge: "Best Starter Deck",
        name: "Audio-Technica AT-LP60X-BK Fully Automatic Turntable",
        searchQuery: "Audio-Technica AT-LP60X Turntable",
        bestFor: "First-time VGM vinyl collectors",
        whyGamersLoveIt:
          "Built-in switchable phono preamp plugs directly into powered desktop speakers or a PC line-in with zero receiver required.",
      },
      {
        category: "Direct-Drive Collector Turntable",
        badge: "Collector Upgrade",
        name: "Audio-Technica AT-LP120XUSB Direct-Drive Turntable",
        searchQuery: "Audio-Technica AT-LP120XUSB Turntable",
        bestFor: "Heavyweight 180g box sets & USB archiving",
        whyGamersLoveIt:
          "Adjustable counterweight, anti-skate control, and replaceable AT-VM95E cartridge keep multi-LP box sets tracking cleanly for years.",
      },
      {
        category: "Powered Bookshelf Speakers",
        badge: "Desk Setup Essential",
        name: "Edifier R1280DB Powered Bluetooth Bookshelf Speakers",
        searchQuery: "Edifier R1280DB Powered Bookshelf Speakers",
        bestFor: "Dual turntable + PC gaming desk setups",
        whyGamersLoveIt:
          "Dual RCA inputs plus optical and Bluetooth let you wire a turntable and gaming PC/console into warm wood-cabinet speakers simultaneously.",
      },
    ],
  },
  {
    id: "vinyl-box-sets",
    title: "3. Deluxe Movie Soundtrack Vinyl Box Sets",
    subtitle: "Display-worthy multi-LP pressings with custom gatefold art and liner notes.",
    items: [
      {
        category: "4xLP Fantasy Box Set",
        badge: "Iconic RPG Score",
        name: "The Elder Scrolls V: Skyrim Ultimate Edition Vinyl Box Set",
        searchQuery: "The Elder Scrolls V Skyrim Vinyl Box Set",
        bestFor: "RPG fans & orchestral collectors",
        whyGamersLoveIt:
          "Jeremy Soule's complete exploration suites and Dragonborn theme pressed across four heavyweight LPs with foil-stamped gatefold packaging.",
      },
      {
        category: "5xLP Indie Collector Edition",
        badge: "Fan Favorite",
        name: "Undertale Complete Soundtrack Vinyl Box Set",
        searchQuery: "Undertale Complete Soundtrack Vinyl Box Set",
        bestFor: "Indie & chiptune enthusiasts",
        whyGamersLoveIt:
          "Toby Fox's 101-track cult classic pressed across five color-coded discs with custom character sleeve illustrations.",
      },
      {
        category: "4xLP Big-Band Jazz Pressing",
        badge: "Audiophile Pressing",
        name: "Cuphead Original Soundtrack 4xLP Vinyl Deluxe Edition",
        searchQuery: "Cuphead Original Soundtrack Vinyl",
        bestFor: "Jazz & 1930s animation fans",
        whyGamersLoveIt:
          "Kristofer Maddigan's live 50-piece big-band jazz recording shines on warm analog vinyl with vintage 1930s sleeve artwork.",
      },
      {
        category: "Heavyweight Ambient LP",
        badge: "Study & Chill Classic",
        name: "Minecraft Volume Alpha Vinyl LP (C418)",
        searchQuery: "Minecraft Volume Alpha Vinyl LP C418",
        bestFor: "Ambient piano & desk-setup listeners",
        whyGamersLoveIt:
          "C418's tranquil Overworld piano pieces ('Sweden', 'Subwoofer Lullaby', 'Mice on Venus') are among the most spun game records ever pressed.",
      },
    ],
  },
];

export default function GiftGuidePage() {
  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-10">
      {/* Header & FTC Disclosure */}
      <div className="rounded-2xl border border-amber-500/30 bg-gradient-to-b from-zinc-900 to-zinc-950 p-6 sm:p-10 space-y-4">
        <div className="flex flex-wrap items-center gap-2">
          <span className="px-2.5 py-1 rounded bg-amber-500/15 border border-amber-500/40 font-mono text-xs font-bold text-amber-300">
            2026 HOLIDAY BUYING GUIDE
          </span>
          <Link href="/vinyl" className="text-xs font-mono text-zinc-400 hover:text-amber-400">
            Browse All 97 Physical Releases →
          </Link>
        </div>

        <h1 className="text-3xl sm:text-4xl font-extrabold tracking-tight text-zinc-100">
          Best Gifts for Movie Music &amp; Radio Fans
        </h1>
        <p className="text-zinc-400 max-w-3xl text-sm sm:text-base leading-relaxed">
          Whether you are shopping for a collector spinning multi-LP game soundtracks or a late-night gamer cruising open-world FM dials, these editor-selected headsets, turntables, and deluxe vinyl box sets deliver the best sound per dollar.
        </p>

        <p className="text-xs text-zinc-500 border-t border-zinc-800/80 pt-4">
          <strong className="text-zinc-400">Affiliate Disclosure:</strong> As an Amazon Associate and eBay Partner Network affiliate, MovieRadioDB earns from qualifying purchases made through the retail links below at no extra cost to you. See our{" "}
          <Link href="/affiliate-disclosure" className="underline hover:text-amber-400">
            Affiliate Disclosure
          </Link>
          .
        </p>
      </div>

      {/* Gift Categories */}
      {GIFT_SECTIONS.map((section) => (
        <section key={section.id} id={section.id} className="space-y-4">
          <div>
            <h2 className="text-2xl font-bold text-zinc-100">{section.title}</h2>
            <p className="text-sm text-zinc-400 mt-1">{section.subtitle}</p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
            {section.items.map((item) => {
              const links = buildCommerceLinks(
                item.searchQuery,
                section.id === "vinyl-box-sets" ? "popular" : ""
              );
              return (
                <article
                  key={item.name}
                  className="rounded-2xl border border-zinc-800 bg-zinc-900/50 hover:border-amber-500/40 transition-colors p-6 flex flex-col justify-between gap-5"
                >
                  <div className="space-y-3">
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-mono text-[11px] uppercase tracking-wider text-zinc-400">
                        {item.category}
                      </span>
                      <span className="px-2 py-0.5 rounded bg-amber-500/15 text-amber-300 font-mono text-[11px] font-semibold">
                        {item.badge}
                      </span>
                    </div>

                    <h3 className="text-lg font-bold text-zinc-100 leading-snug">{item.name}</h3>

                    <div className="text-xs font-mono text-emerald-400">
                      Best For: {item.bestFor}
                    </div>

                    <p className="text-sm text-zinc-400 leading-relaxed">{item.whyGamersLoveIt}</p>
                  </div>

                  <div className={`grid ${links.hasEbayTag ? "grid-cols-2" : "grid-cols-1"} gap-2.5 pt-3 border-t border-zinc-800/80`}>
                    <a
                      href={links.amazonUrl}
                      target="_blank"
                      rel="noopener noreferrer nofollow sponsored"
                      data-partner="amazon"
                      className="text-center px-3 py-2.5 rounded-xl bg-amber-400 hover:bg-amber-300 text-zinc-950 font-bold text-xs transition-colors"
                    >
                      Check Amazon →
                    </a>
                    {links.hasEbayTag && (
                      <a
                        href={links.ebayUrl}
                        target="_blank"
                        rel="noopener noreferrer nofollow sponsored"
                        data-partner="ebay"
                        className="text-center px-3 py-2.5 rounded-xl bg-zinc-800 hover:bg-zinc-700 border border-zinc-700 text-zinc-100 font-semibold text-xs transition-colors"
                      >
                        Compare on eBay
                      </a>
                    )}
                  </div>
                </article>
              );
            })}
          </div>
        </section>
      ))}

      {/* Cross-Link to Interactive Tools */}
      <div className="rounded-2xl border border-zinc-800 bg-zinc-900/40 p-6 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <h3 className="font-bold text-zinc-100">Test Drive Classic Game Radio Stations Live</h3>
          <p className="text-xs text-zinc-400 mt-1">
            Try out your new headphones on our interactive FM Radio Tuner across 25+ iconic movie radio stations.
          </p>
        </div>
        <Link
          href="/tuner"
          className="px-4 py-2.5 rounded-xl bg-emerald-500/15 hover:bg-emerald-500/25 border border-emerald-500/40 text-emerald-300 font-mono text-xs font-bold shrink-0 transition-colors"
        >
          Launch FM Tuner →
        </Link>
      </div>
    </div>
  );
}
