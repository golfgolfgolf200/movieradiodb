import Link from "next/link";
import { buildCommerceLinks, buildDiscogsReleaseUrl, tagExistingAffiliateUrl } from "@/lib/monetization";

export interface PhysicalReleaseItem {
  id?: number;
  format: string;
  label?: string | null;
  catalog_number?: string | null;
  release_year?: number | null;
  amazon_asin?: string | null;
  discogs_release_id?: number | null;
  affiliate_url?: string | null;
}

interface CollectorBuyCardProps {
  title: string;
  subtitle?: string;
  searchQuery: string;
  gameQuery?: string;
  releases?: PhysicalReleaseItem[];
  compact?: boolean;
}

export function CollectorBuyCard({
  title,
  subtitle,
  searchQuery,
  gameQuery,
  releases = [],
  compact = false,
}: CollectorBuyCardProps) {
  const links = buildCommerceLinks(searchQuery, "popular");
  const gameLinks = gameQuery ? buildCommerceLinks(`${gameQuery} 4K Blu-ray`, "movies-tv") : null;
  const supporterUrl = (process.env.NEXT_PUBLIC_STRIPE_SUPPORTER_URL || "").trim();
  const sponsorUrl = (process.env.NEXT_PUBLIC_STRIPE_INDIE_SPONSOR_URL || "").trim();

  return (
    <section
      aria-label="Collector Editions & Soundtrack Links"
      className={`rounded-2xl border border-amber-500/25 bg-gradient-to-br from-zinc-900/90 via-zinc-900/75 to-amber-950/20 ${
        compact ? "p-4" : "p-5 sm:p-6"
      } shadow-lg shadow-black/30`}
    >
      <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <div className="flex items-center gap-2">
            <span className="inline-flex items-center rounded-full border border-amber-400/30 bg-amber-500/10 px-2.5 py-0.5 text-[11px] font-semibold uppercase tracking-wider text-amber-300">
              Collector &amp; Physical Media
            </span>
            <Link
              href="/affiliate-disclosure"
              className="text-[11px] text-zinc-400 underline decoration-zinc-600 hover:text-zinc-200"
            >
              Affiliate Disclosure
            </Link>
          </div>
          <h2 className="mt-2 text-lg font-bold text-white">{title}</h2>
          {subtitle && <p className="mt-1 text-xs sm:text-sm text-zinc-300">{subtitle}</p>}
        </div>

        <div className="flex flex-wrap gap-2">
          <a
            href={links.amazonUrl}
            target="_blank"
            rel="noopener noreferrer nofollow sponsored"
            className="inline-flex items-center gap-1.5 rounded-xl bg-amber-500 px-3.5 py-2 text-xs font-bold text-zinc-950 transition hover:bg-amber-400"
          >
            <span>Amazon Vinyl &amp; CD</span>
            <span aria-hidden="true">↗</span>
          </a>
          <a
            href={links.discogsUrl}
            target="_blank"
            rel="noopener noreferrer nofollow sponsored"
            className="inline-flex items-center gap-1.5 rounded-xl border border-emerald-400/35 bg-emerald-500/10 px-3.5 py-2 text-xs font-semibold text-emerald-200 transition hover:bg-emerald-500/20"
          >
            <span>Discogs Pressings</span>
            <span aria-hidden="true">↗</span>
          </a>
          {gameLinks && (
            <a
              href={gameLinks.amazonGameUrl}
              target="_blank"
              rel="noopener noreferrer nofollow sponsored"
              className="inline-flex items-center gap-1.5 rounded-xl border border-zinc-700 bg-zinc-800/80 px-3.5 py-2 text-xs font-semibold text-zinc-200 transition hover:border-zinc-500 hover:text-white"
            >
              <span>Buy Film (4K / Blu-ray)</span>
              <span aria-hidden="true">↗</span>
            </a>
          )}
        </div>
      </div>

      {releases.length > 0 && (
        <div className="mt-4 grid gap-2.5 sm:grid-cols-2">
          {releases.map((rel, idx) => {
            const primaryHref = rel.affiliate_url
              ? tagExistingAffiliateUrl(rel.affiliate_url, searchQuery)
              : rel.amazon_asin
              ? tagExistingAffiliateUrl(`https://www.amazon.com/dp/${rel.amazon_asin}`, searchQuery)
              : links.amazonUrl;
            const discogsHref = buildDiscogsReleaseUrl(rel.discogs_release_id, searchQuery);

            return (
              <div
                key={rel.id ?? `${rel.format}-${idx}`}
                className="flex items-center justify-between gap-3 rounded-xl border border-zinc-800 bg-zinc-950/70 px-3.5 py-2.5"
              >
                <div className="min-w-0">
                  <div className="truncate text-xs font-semibold text-white">
                    {rel.format}
                    {rel.release_year ? ` (${rel.release_year})` : ""}
                  </div>
                  <div className="truncate text-[11px] text-zinc-400">
                    {[rel.label, rel.catalog_number].filter(Boolean).join(" • ") || "Verified Pressing"}
                  </div>
                </div>
                <div className="flex shrink-0 items-center gap-1.5">
                  <a
                    href={primaryHref}
                    target="_blank"
                    rel="noopener noreferrer nofollow sponsored"
                    className="rounded-lg bg-amber-500/20 px-2.5 py-1 text-[11px] font-semibold text-amber-200 hover:bg-amber-500/30"
                  >
                    Buy
                  </a>
                  <a
                    href={discogsHref}
                    target="_blank"
                    rel="noopener noreferrer nofollow sponsored"
                    className="rounded-lg border border-zinc-700 px-2.5 py-1 text-[11px] font-medium text-zinc-300 hover:border-emerald-400/50 hover:text-emerald-200"
                  >
                    Discogs
                  </a>
                </div>
              </div>
            );
          })}
        </div>
      )}

      {(supporterUrl || sponsorUrl) && (
        <div className="mt-4 flex flex-wrap items-center justify-between gap-2 border-t border-zinc-800/80 pt-3 text-[11px] text-zinc-400">
          <span>Zero-tracking archive maintained for film soundtrack preservationists.</span>
          <div className="flex flex-wrap items-center gap-3">
            {supporterUrl && (
              <a
                href={supporterUrl}
                target="_blank"
                rel="noopener noreferrer"
                className="font-semibold text-pink-300 hover:text-pink-200"
              >
                Tip / Supporter Pass ↗
              </a>
            )}
            {sponsorUrl && (
              <a
                href={sponsorUrl}
                target="_blank"
                rel="noopener noreferrer"
                className="font-semibold text-cyan-300 hover:text-cyan-200"
              >
                Sponsor a Station ↗
              </a>
            )}
          </div>
        </div>
      )}
    </section>
  );
}
