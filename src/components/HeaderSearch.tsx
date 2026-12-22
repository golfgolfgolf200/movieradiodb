"use client";

import { useState, useEffect, useRef } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { trackUmamiEvent } from "@/lib/umami";

interface SearchHit {
  type: string;
  title: string;
  subtitle: string;
  href: string;
}

export function HeaderSearch() {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<SearchHit[]>([]);
  const [open, setOpen] = useState(false);
  const [loading, setLoading] = useState(false);
  const containerRef = useRef<HTMLDivElement>(null);
  const lastTrackedRef = useRef<string>("");
  const router = useRouter();

  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (containerRef.current && !containerRef.current.contains(e.target as Node)) {
        setOpen(false);
      }
    };
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  useEffect(() => {
    const trimmed = query.trim();
    if (trimmed.length < 2) {
      setResults([]);
      setOpen(false);
      return;
    }

    const controller = new AbortController();
    const timer = setTimeout(async () => {
      setLoading(true);
      try {
        const res = await fetch(`/api/search?q=${encodeURIComponent(trimmed)}`, {
          signal: controller.signal,
        });
        if (res.ok) {
          const data = await res.json();
          const hits: SearchHit[] = data.results || [];
          setResults(hits);
          setOpen(true);
          const norm = trimmed.toLowerCase();
          if (norm.length >= 3 && lastTrackedRef.current !== norm) {
            lastTrackedRef.current = norm;
            trackUmamiEvent("site_search", {
              query: trimmed.slice(0, 80),
              result_count: hits.length,
              mode: "instant",
            });
          }
        }
      } catch {
        // Ignore aborted requests
      } finally {
        setLoading(false);
      }
    }, 180);

    return () => {
      clearTimeout(timer);
      controller.abort();
    };
  }, [query]);

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    const trimmed = query.trim();
    if (!trimmed) return;
    trackUmamiEvent("site_search", {
      query: trimmed.slice(0, 80),
      result_count: results.length,
      mode: "submit",
    });
    setOpen(false);
    router.push(`/?q=${encodeURIComponent(trimmed)}`);
  }

  return (
    <div ref={containerRef} className="relative flex-1 max-w-md">
      <form onSubmit={handleSubmit}>
        <input
          type="search"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onFocus={() => results.length > 0 && setOpen(true)}
          placeholder="Instant search movies, stations, songs, DJs..."
          aria-label="Search MovieRadioDB"
          className="w-full rounded-lg border border-zinc-800 bg-zinc-900/90 px-3.5 py-1.5 text-xs sm:text-sm text-zinc-100 placeholder-zinc-500 focus:border-amber-400 focus:outline-none"
        />
      </form>

      {open && (
        <div className="absolute right-0 left-0 mt-2 rounded-xl border border-zinc-800 bg-zinc-950 shadow-2xl overflow-hidden z-50">
          {loading ? (
            <div className="px-4 py-3 text-xs font-mono text-zinc-500">Searching archive...</div>
          ) : results.length === 0 ? (
            <div className="px-4 py-3 text-xs text-zinc-400">
              No instant matches. Press Enter to run a full archive search.
            </div>
          ) : (
            <ul className="divide-y divide-zinc-800/80 max-h-96 overflow-y-auto">
              {results.map((hit, idx) => (
                <li key={`${hit.href}-${idx}`}>
                  <Link
                    href={hit.href}
                    onClick={() => {
                      trackUmamiEvent("site_search_select", {
                        query: query.trim().slice(0, 80),
                        hit_type: hit.type,
                        hit_title: hit.title.slice(0, 80),
                      });
                      setOpen(false);
                    }}
                    className="flex items-center justify-between gap-3 px-4 py-2.5 hover:bg-zinc-900 transition-colors"
                  >
                    <div className="min-w-0">
                      <div className="text-sm font-medium text-zinc-100 truncate">{hit.title}</div>
                      <div className="text-xs text-zinc-400 truncate">{hit.subtitle}</div>
                    </div>
                    <span className="shrink-0 rounded bg-amber-400/10 px-2 py-0.5 font-mono text-[10px] uppercase text-amber-400">
                      {hit.type}
                    </span>
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </div>
      )}
    </div>
  );
}
