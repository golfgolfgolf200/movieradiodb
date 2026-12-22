import Link from "next/link";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Affiliate Disclosure | MovieRadioDB",
  description: "Retail and streaming affiliate disclosure for MovieRadioDB.com.",
};

export default function LegalPage() {
  return (
    <main className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 py-12 text-zinc-300 space-y-6">
      <div>
        <Link href="/" className="text-xs font-mono uppercase tracking-wider text-amber-400 hover:underline">
          &larr; Home
        </Link>
        <h1 className="mt-2 text-3xl font-bold tracking-tight text-zinc-100">Affiliate Disclosure</h1>
      </div>
      <section className="space-y-4 leading-relaxed text-zinc-400">
        <p>
          MovieRadioDB participates in affiliate marketing programs, including the Amazon Services LLC Associates Program and licensed vinyl/music retail partner programs.
        </p>
        <p>
          When you click links to physical vinyl pressings, CD soundtracks, or official merchandise on MovieRadioDB and make a qualifying purchase, MovieRadioDB may earn a small referral commission at no additional cost to you. These commissions support hosting and database maintenance.
        </p>
      </section>
    </main>
  );
}
