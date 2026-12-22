import type { Metadata } from "next";
import Link from "next/link";
import { pool } from "@/lib/db";

export const dynamic = "force-dynamic";

export const metadata: Metadata = {
  title: "Advertise & Sponsor MovieRadioDB — B2B Media Kit",
  description:
    "Partner with MovieRadioDB to reach movie soundtrack collectors, open-world gamers, and VGM vinyl buyers through native FM Tuner and archive sponsorships.",
  alternates: { canonical: "https://movieradiodb.com/advertise" },
};

export default async function AdvertisePage() {
  let stats = {
    games: 61,
    collections: 81,
    tracks: 909,
    releases: 97,
  };

  try {
    const res = await pool.query(`
      SELECT
        (SELECT COUNT(*)::int FROM games) AS games,
        (SELECT COUNT(*)::int FROM audio_collections) AS collections,
        (SELECT COUNT(*)::int FROM tracks) AS tracks,
        (SELECT COUNT(*)::int FROM physical_releases) AS releases
    `);
    if (res.rows[0]) {
      stats = res.rows[0];
    }
  } catch {
    // Use fallback counts if DB query fails
  }

  const packages = [
    {
      tier: "Slot 00 • Self-Serve Indie Tier",
      name: "Indie VGM & Bandcamp Spotlight",
      price: "$49 / month",
      idealFor: "Indie composers, synthwave artists & boutique cassette/vinyl runs",
      deliverables: [
        "Pinned 'Featured Release' card on 1 matching /genre/[slug] or /station/[slug] page",
        "Direct Bandcamp, Steam, or Qrates purchase button with zero platform fee",
        "Instant activation via self-serve checkout or direct invoice",
      ],
    },
    {
      tier: "Slot 01 • High-Engagement Placement",
      name: "FM Radio Tuner Presenting Sponsor",
      price: "$750 / month",
      idealFor: "Indie game launches, soundtrack composers, gaming headsets & streaming apps",
      deliverables: [
        "Dedicated 'Presented By' badge & custom callout inside the /tuner receiver deck",
        "Featured preset station slot or custom soundtrack spotlight link",
        "Homepage interactive strip attribution across all desktop & mobile sessions",
      ],
    },
    {
      tier: "Slot 02 • High-Intent Collector Placement",
      name: "Vinyl & Collector Archive Presenting Sponsor",
      price: "$650 / month",
      idealFor: "VGM vinyl labels (iam8bit, Laced, Mondo, Fangamer) & turntable brands",
      deliverables: [
        "Top-of-page featured pressing banner on /vinyl and /gifts",
        "Direct 'Pre-Order / Shop Pressing' CTA buttons on matching game & OST pages",
        "Included in weekly New Pressings index updates",
      ],
    },
    {
      tier: "Slot 03 • Full-Site Launch Spotlight",
      name: "Game Launch & Soundtrack Takeover",
      price: "$1,000 / month",
      idealFor: "AAA & AA game releases featuring licensed radio stations or original scores",
      deliverables: [
        "Priority indexing & custom Scene Finder (/moments) cue breakdown for your game",
        "Featured placement across /, /tuner, /passport, and /stations",
        "Dedicated tracklist landing pages with Spotify & Apple Music deep links",
      ],
    },
  ];

  const mailtoSubject = encodeURIComponent("MovieRadioDB Sponsorship Inquiry (Q4 2026 / Q1 2027)");
  const mailtoBody = encodeURIComponent(
    "Hi MovieRadioDB team,\n\nWe're interested in sponsoring MovieRadioDB.\n\n- Brand / Label / Game:\n- Preferred Package (FM Tuner / Vinyl Archive / Full Takeover):\n- Target Launch Dates:\n- Website URL:\n\nBest,"
  );

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-10">
      {/* Media Kit Hero */}
      <div className="rounded-2xl border border-amber-500/30 bg-gradient-to-b from-zinc-900 to-zinc-950 p-6 sm:p-10 space-y-5">
        <p className="font-mono text-xs uppercase tracking-widest text-amber-400">
          Partnerships &amp; Sponsorships
        </p>
        <h1 className="text-3xl sm:text-4xl font-extrabold tracking-tight text-zinc-100">
          Reach High-Intent Movie Music Fans &amp; Vinyl Collectors
        </h1>
        <p className="text-zinc-400 max-w-3xl text-sm sm:text-base leading-relaxed">
          MovieRadioDB is the dedicated archival index and interactive FM radio simulator for open-world soundtracks, in-universe DJs, and collector vinyl pressings. Partner directly with us for clean, ad-blocker-proof native sponsorships.
        </p>

        {/* Live Database Metrics */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 pt-3">
          <div className="rounded-xl border border-zinc-800 bg-zinc-950/90 p-4">
            <div className="font-mono text-2xl font-extrabold text-amber-400">{stats.tracks.toLocaleString()}+</div>
            <div className="text-xs text-zinc-400 mt-1">Indexed Soundtrack Tracks</div>
          </div>
          <div className="rounded-xl border border-zinc-800 bg-zinc-950/90 p-4">
            <div className="font-mono text-2xl font-extrabold text-emerald-400">{stats.collections}</div>
            <div className="text-xs text-zinc-400 mt-1">Radio Stations &amp; OSTs</div>
          </div>
          <div className="rounded-xl border border-zinc-800 bg-zinc-950/90 p-4">
            <div className="font-mono text-2xl font-extrabold text-sky-400">{stats.releases}</div>
            <div className="text-xs text-zinc-400 mt-1">Vinyl &amp; CD Editions</div>
          </div>
          <div className="rounded-xl border border-zinc-800 bg-zinc-950/90 p-4">
            <div className="font-mono text-2xl font-extrabold text-zinc-100">1,560+</div>
            <div className="text-xs text-zinc-400 mt-1">Indexed Search Pages</div>
          </div>
        </div>
      </div>

      {/* Sponsorship Packages */}
      <section className="space-y-4">
        <h2 className="text-2xl font-bold text-zinc-100">Available Sponsorship Slots</h2>
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {packages.map((pkg) => (
            <div
              key={pkg.name}
              className="rounded-2xl border border-zinc-800 bg-zinc-900/50 p-6 flex flex-col justify-between gap-6"
            >
              <div className="space-y-4">
                <div className="font-mono text-xs text-amber-400">{pkg.tier}</div>
                <div>
                  <h3 className="text-xl font-bold text-zinc-100">{pkg.name}</h3>
                  <div className="font-mono text-2xl font-extrabold text-emerald-400 mt-2">{pkg.price}</div>
                </div>
                <p className="text-xs text-zinc-400">
                  <strong className="text-zinc-300">Ideal for:</strong> {pkg.idealFor}
                </p>
                <ul className="space-y-2.5 text-sm text-zinc-300 border-t border-zinc-800/80 pt-4">
                  {pkg.deliverables.map((d) => (
                    <li key={d} className="flex items-start gap-2">
                      <span className="text-amber-400 font-bold">✓</span>
                      <span>{d}</span>
                    </li>
                  ))}
                </ul>
              </div>

              <a
                href={pkg.price.includes("$49") && process.env.NEXT_PUBLIC_STRIPE_INDIE_SPONSOR_URL ? process.env.NEXT_PUBLIC_STRIPE_INDIE_SPONSOR_URL : `mailto:partners@movieradiodb.com?subject=${mailtoSubject}&body=${mailtoBody}`}
                className="block text-center px-4 py-3 rounded-xl bg-amber-400 hover:bg-amber-300 text-zinc-950 font-bold text-sm transition-colors"
              >
                Reserve This Slot →
              </a>
            </div>
          ))}
        </div>
      </section>

      {/* Editorial & Brand Safety Standards */}
      <div className="rounded-2xl border border-zinc-800 bg-zinc-900/40 p-6 space-y-2 text-xs text-zinc-400 leading-relaxed">
        <h3 className="font-bold text-sm text-zinc-200">Brand Safety &amp; Compliance Standards</h3>
        <p>
          All sponsorships are clearly labeled as &ldquo;Sponsored&rdquo; or &ldquo;Presented By&rdquo; in compliance with FTC endorsement guidelines. MovieRadioDB maintains strict copyright and trademark compliance (zero hosted audio files; official Spotify, Apple Music, and licensed retail links only). Review our{" "}
          <Link href="/about" className="text-amber-400 hover:underline">
            About &amp; Metadata Policy
          </Link>{" "}
          and{" "}
          <Link href="/privacy" className="text-amber-400 hover:underline">
            Privacy Policy
          </Link>
          .
        </p>
      </div>
    </div>
  );
}
