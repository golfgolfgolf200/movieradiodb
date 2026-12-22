import Link from "next/link";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Copyright & Metadata Corrections | MovieRadioDB",
  description: "Copyright safe-harbor policy and metadata correction contact information for MovieRadioDB.",
};

export default function LegalPage() {
  return (
    <main className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 py-12 text-zinc-300 space-y-6">
      <div>
        <Link href="/" className="text-xs font-mono uppercase tracking-wider text-amber-400 hover:underline">
          &larr; Home
        </Link>
        <h1 className="mt-2 text-3xl font-bold tracking-tight text-zinc-100">Copyright & Metadata Corrections</h1>
      </div>
      <section className="space-y-4 leading-relaxed text-zinc-400">
        <p>
          MovieRadioDB operates strictly as a factual metadata catalog and does not host user-uploaded files or audio streams. All game titles, station names, and trademarks belong to their respective publishers and rights holders.
        </p>
        <p>
          If you are a rights holder, composer, or publisher and wish to request a metadata correction, attribution update, or link removal, please contact <span className="font-mono text-amber-400">legal@movieradiodb.com</span> with the specific URL and details.
        </p>
      </section>
    </main>
  );
}
