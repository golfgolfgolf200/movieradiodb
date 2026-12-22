import type { Metadata } from "next";
import Link from "next/link";
import fs from "node:fs";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export const metadata: Metadata = {
  title: "Tech & Cyber Intelligence — Vitalik, Google, Cloudflare, OpenSSH, Node.js, FBI & CVEs | MovieRadioDB",
  description:
    "Live engineering and cybersecurity feed aggregating Vitalik Buterin, Sundar Pichai, Sergey Brin (Google AI), Matthew Prince (Cloudflare), OpenSSH, Node.js, FBI IC3 cyber alerts, and official CISA KEV CVEs.",
  alternates: {
    canonical: "https://movieradiodb.com/news",
  },
};

interface NewsArticle {
  id: string;
  category: string;
  badge: string;
  date: string;
  source: string;
  url?: string;
  title: string;
  summary: string;
  impact: string;
  tags: string[];
}

interface NewsFeedPayload {
  feed: string;
  updated_at: string;
  sources?: string[];
  articles: NewsArticle[];
}

const CACHE_FILE = "/var/lib/movieradiodb/live_news.json";

function loadFeed(): NewsFeedPayload {
  try {
    if (fs.existsSync(CACHE_FILE)) {
      return JSON.parse(fs.readFileSync(CACHE_FILE, "utf-8")) as NewsFeedPayload;
    }
  } catch {
    // Fallback below
  }
  return {
    feed: "Hart Avenue & MovieRadioDB Live Security & Tech Intelligence",
    updated_at: "2026-12-08T00:00:00Z",
    sources: [
      "Vitalik Buterin",
      "Sundar Pichai",
      "Sergey Brin / Google AI",
      "Matthew Prince / Cloudflare",
      "OpenSSH",
      "Node.js",
      "FBI Cyber / IC3",
      "Official CVE / CISA KEV",
    ],
    articles: [],
  };
}

export default async function TechNewsPage({
  searchParams,
}: {
  searchParams: Promise<{ cat?: string }>;
}) {
  const params = await searchParams;
  const activeCategory = (params.cat || "all").trim();
  const payload = loadFeed();

  const categories = [
    "all",
    "CVE & FBI Cyber",
    "Crypto",
    "Artificial Intelligence",
    "Google & Cloudflare",
    "OpenSSH & Node.js",
    "Quantum & PQC",
  ];

  const filteredArticles =
    activeCategory === "all"
      ? payload.articles
      : payload.articles.filter((a) => a.category === activeCategory);

  return (
    <main className="mx-auto max-w-5xl px-4 py-10 text-slate-100">
      <div className="mb-8 rounded-2xl border border-cyan-500/30 bg-slate-900/90 p-6 shadow-xl">
        <div className="mb-3 flex flex-wrap items-center gap-2 text-xs font-bold uppercase tracking-wider">
          <span className="rounded border border-cyan-500/40 bg-cyan-500/15 px-2.5 py-1 text-cyan-300">
            Live Multi-Source Intelligence
          </span>
          <span className="rounded border border-emerald-500/40 bg-emerald-500/15 px-2.5 py-1 text-emerald-300">
            Synced {payload.updated_at.replace("T", " ").replace("Z", " UTC")}
          </span>
          <span className="rounded border border-fuchsia-500/40 bg-fuchsia-500/15 px-2.5 py-1 text-fuchsia-300">
            {payload.articles.length} Live Dispatches
          </span>
        </div>

        <h1 className="text-3xl font-extrabold tracking-tight text-white sm:text-4xl">
          Tech, Crypto &amp; Cyber Security Wire
        </h1>
        <p className="mt-3 max-w-3xl text-base leading-relaxed text-slate-300">
          Automated 15-minute intelligence wire aggregating dispatches from{" "}
          <strong className="text-cyan-300">Vitalik Buterin</strong>,{" "}
          <strong className="text-amber-300">Sundar Pichai &amp; Sergey Brin (Google AI)</strong>,{" "}
          <strong className="text-orange-300">Matthew Prince (Cloudflare)</strong>,{" "}
          <strong className="text-emerald-300">OpenSSH &amp; Node.js</strong>,{" "}
          <strong className="text-rose-300">FBI Cyber / IC3</strong>, and{" "}
          <strong className="text-fuchsia-300">Official CISA KEV CVEs</strong>.
        </p>

        <div className="mt-5 flex flex-wrap gap-2">
          {categories.map((cat) => {
            const isSelected = activeCategory === cat;
            return (
              <Link
                key={cat}
                href={cat === "all" ? "/news" : `/news?cat=${encodeURIComponent(cat)}`}
                className={`rounded-lg border px-3 py-1.5 text-xs font-semibold transition ${
                  isSelected
                    ? "border-cyan-400 bg-cyan-500/20 text-cyan-200"
                    : "border-slate-700 bg-slate-950/80 text-slate-300 hover:border-slate-500 hover:text-white"
                }`}
              >
                {cat === "all" ? `All Feeds (${payload.articles.length})` : cat}
              </Link>
            );
          })}
        </div>

        <div className="mt-5 flex flex-wrap items-center justify-between gap-3 border-t border-slate-800 pt-4 text-xs text-slate-400">
          <span>
            Public JSON Feed:{" "}
            <a href="/api/news/latest.json" className="text-cyan-300 underline">
              /api/news/latest.json
            </a>
          </span>
          <div className="flex flex-wrap gap-4">
            <Link href="/browser" className="font-semibold text-cyan-300 hover:underline">
              Hart Avenue Browser v0.4.6 →
            </Link>
            <Link href="/os" className="font-semibold text-emerald-300 hover:underline">
              Hart Avenue OS (CNSA 2.0) →
            </Link>
          </div>
        </div>
      </div>

      <div className="space-y-5">
        {filteredArticles.map((item) => (
          <article
            key={item.id}
            className="rounded-2xl border border-slate-800 bg-slate-900/85 p-6 shadow-lg transition hover:border-cyan-500/40"
          >
            <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
              <div className="flex flex-wrap items-center gap-2">
                <span className="rounded border border-cyan-500/40 bg-cyan-500/15 px-2.5 py-0.5 font-bold uppercase text-cyan-300">
                  {item.category}
                </span>
                <span className="rounded border border-amber-500/40 bg-amber-500/15 px-2.5 py-0.5 font-bold uppercase text-amber-300">
                  {item.badge}
                </span>
              </div>
              <span className="font-mono text-slate-400">
                {item.date} • {item.source}
              </span>
            </div>

            <h2 className="mt-3 text-xl font-bold text-white">
              {item.url ? (
                <a
                  href={item.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="hover:text-cyan-300 hover:underline"
                >
                  {item.title} ↗
                </a>
              ) : (
                item.title
              )}
            </h2>
            <p className="mt-2 text-sm leading-relaxed text-slate-300">{item.summary}</p>

            <div className="mt-4 rounded-xl border border-emerald-500/25 bg-slate-950/90 p-3.5 text-xs text-emerald-200">
              <strong className="uppercase tracking-wider text-emerald-400">
                Engineering / Security Note:{" "}
              </strong>
              {item.impact}
            </div>

            <div className="mt-4 flex flex-wrap gap-2">
              {item.tags.map((tag) => (
                <span
                  key={tag}
                  className="rounded-md border border-slate-700 bg-slate-950 px-2.5 py-1 font-mono text-[11px] text-slate-300"
                >
                  #{tag}
                </span>
              ))}
            </div>
          </article>
        ))}
      </div>
    </main>
  );
}
