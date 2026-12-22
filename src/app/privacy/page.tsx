import Link from "next/link";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Privacy Policy & Cookie Disclosure | MovieRadioDB",
  description: "How MovieRadioDB handles technical logs, privacy-first analytics, third-party streaming integrations, and advertising cookies.",
};

export default function PrivacyPage() {
  return (
    <main className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 py-12 text-zinc-300 space-y-8">
      <div>
        <Link href="/" className="text-xs font-mono uppercase tracking-wider text-amber-400 hover:underline">
          &larr; Home
        </Link>
        <h1 className="mt-2 text-3xl font-bold tracking-tight text-zinc-100">Privacy Policy</h1>
        <p className="mt-1 text-xs font-mono text-zinc-500">Last Updated: December 2026</p>
      </div>

      <section className="space-y-4 leading-relaxed text-zinc-400">
        <p>
          MovieRadioDB (&ldquo;we,&rdquo; &ldquo;our,&rdquo; or &ldquo;us&rdquo;) operates <strong className="text-zinc-200">movieradiodb.com</strong> as a public archival reference for movie radio stations and soundtracks. We design our platform to collect the minimum technical information necessary to keep the site fast, reliable, and free to browse.
        </p>

        <h2 className="text-lg font-semibold text-zinc-100 pt-3">1. Infrastructure &amp; Privacy-First Analytics</h2>
        <p>
          Our web traffic is routed through Cloudflare to protect against abuse and deliver cached pages globally. We also operate a self-hosted, cookieless aggregate telemetry endpoint (<code className="text-zinc-300">/stats</code>) that records anonymized page-view counts, referrer domains, and outbound link clicks without storing personally identifiable profiles or cross-site tracking identifiers.
        </p>

        <h2 className="text-lg font-semibold text-zinc-100 pt-3">2. Optional Streaming &amp; Playlist Export Integrations</h2>
        <p>
          When you choose to export a station tracklist to Spotify or Apple Music, authentication occurs directly with those providers using official OAuth 2.0 or MusicKit authorization flows. MovieRadioDB only receives temporary, scoped permission to create the requested playlist and never stores your streaming account password.
        </p>

        <h2 className="text-lg font-semibold text-zinc-100 pt-3">3. Advertising Partners &amp; Cookies (Google AdSense)</h2>
        <p>
          To fund ongoing database research and server hosting, MovieRadioDB displays advertisements served by third-party vendors, including <strong className="text-zinc-200">Google AdSense</strong>. Third-party vendors, including Google, use cookies or local storage identifiers to serve ads based on a user&apos;s prior visits to this website or other websites on the internet.
        </p>
        <p>
          Google&apos;s use of advertising cookies enables it and its partners to serve ads to visitors based on their browsing activity. You may opt out of personalized advertising at any time by visiting{" "}
          <a href="https://myadcenter.google.com/" target="_blank" rel="noopener noreferrer" className="text-amber-400 hover:underline">
            Google Ad Settings
          </a>{" "}
          or{" "}
          <a href="https://www.aboutads.info/choices/" target="_blank" rel="noopener noreferrer" className="text-amber-400 hover:underline">
            aboutads.info
          </a>.
        </p>

        <h2 className="text-lg font-semibold text-zinc-100 pt-3">4. Affiliate Links &amp; Retail Partners</h2>
        <p>
          Some pages include outbound links to physical vinyl releases, CDs, and gaming audio gear via retail partners such as Amazon and Discogs. Clicking an affiliate link may set a referral cookie on the merchant&apos;s domain so the merchant can attribute qualifying purchases. MovieRadioDB does not sell personal information to data brokers.
        </p>

        <h2 className="text-lg font-semibold text-zinc-100 pt-3">5. Contact</h2>
        <p>
          For privacy inquiries or data questions, contact{" "}
          <a href="mailto:editorial@movieradiodb.com" className="text-amber-400 hover:underline">
            editorial@movieradiodb.com
          </a>.
        </p>
      </section>
    </main>
  );
}
