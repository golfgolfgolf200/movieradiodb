import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Terms of Use | MovieRadioDB & Hart Avenue",
  description: "Terms of use for MovieRadioDB.com and the Hart Avenue companion browser.",
};

export default function TermsPage() {
  return (
    <main className="mx-auto max-w-3xl px-4 py-12 text-slate-200 space-y-6">
      <h1 className="text-2xl font-bold text-cyan-300">Terms of Use</h1>
      <p className="text-sm text-slate-300">
        MovieRadioDB.com and the Hart Avenue companion browser are provided &ldquo;as is&rdquo; for informational, archival, and personal listening discovery purposes.
      </p>
      <section className="space-y-2 text-sm text-slate-300">
        <h2 className="text-base font-semibold text-cyan-200">1. Intellectual Property &amp; Third-Party Services</h2>
        <p>
          All game titles, radio station names, and soundtrack trademarks belong to their respective publishers and rights holders. No copyrighted audio files are hosted or bundled; streaming links open official third-party platforms (such as YouTube Music, Spotify, and Apple Music) subject to their respective terms.
        </p>
      </section>
      <section className="space-y-2 text-sm text-slate-300">
        <h2 className="text-base font-semibold text-cyan-200">2. Acceptable Use</h2>
        <p>
          You agree not to disrupt, scrape at abusive rates, or attempt to circumvent security controls on MovieRadioDB.com or within Hart Avenue&apos;s sandboxed WebViews.
        </p>
      </section>
      <section className="space-y-2 text-sm text-slate-300">
        <h2 className="text-base font-semibold text-cyan-200">3. Questions &amp; Contact</h2>
        <p>
          For questions, corrections, or rights inquiries, visit our <a href="/about" className="text-cyan-300 underline">About &amp; Questions</a> or <a href="/dmca" className="text-cyan-300 underline">DMCA</a> pages.
        </p>
      </section>
    </main>
  );
}
