import { ListenOutsideBrowserBar } from "./ListenOutsideBrowserBar";
import { AffiliateClickTracker } from "./AffiliateClickTracker";
import Link from "next/link";

export function GlobalFooterAndCompliance() {
  const currentYear = new Date().getFullYear();

  return (
    <>
      <AffiliateClickTracker />
    <div className="mt-16">
      <ListenOutsideBrowserBar />
    <footer className="border-t border-zinc-800 bg-zinc-950 text-zinc-400 text-sm">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8 pb-8 border-b border-zinc-800/80">
          <div className="col-span-1 md:col-span-1">
            <span className="font-mono text-base font-bold tracking-tight text-amber-400">
              MOVIERADIODB
            </span>
            <p className="mt-3 text-zinc-400 leading-relaxed">
              The searchable metadata archive of movie radio stations, fictional film DJs,
              needle-drop soundtracks, and original motion picture scores.
            </p>
          </div>

          <div>
            <h3 className="text-xs font-semibold uppercase tracking-wider text-zinc-200">
              Film Archives
            </h3>
            <ul className="mt-3 space-y-2">
              <li><Link href="/stations" className="hover:text-amber-400">Movie Radio Stations</Link></li>
              <li><Link href="/soundtracks" className="hover:text-amber-400">Original Motion Picture OSTs</Link></li>
              <li><Link href="/moments" className="hover:text-amber-400">Movie Scene Finder</Link></li>
              <li><Link href="/vinyl" className="hover:text-amber-400">Vinyl &amp; Physical Soundtracks</Link></li>
              <li><Link href="/hubs" className="hover:text-amber-400">Era &amp; Mood Hubs</Link></li>
              <li><a href="/feed.xml" className="text-amber-400/90 hover:text-amber-300">RSS Digest Feed (/feed.xml)</a></li>
              <li><Link href="/questions" className="hover:text-amber-400">Soundtrack &amp; Licensing FAQ</Link></li>
              <li><Link href="/advertise" className="hover:text-amber-400">Advertise &amp; Sponsor</Link></li>
            </ul>
          </div>

          <div>
            <h3 className="text-xs font-semibold uppercase tracking-wider text-zinc-200">
              Hart Avenue Network
            </h3>
            <ul className="mt-3 space-y-2">
              <li><a href="https://gameradiodb.com" target="_blank" rel="noopener noreferrer" className="hover:text-amber-400">GameRadioDB — Video Game Radio &amp; OSTs</a></li>
              <li><a href="https://hartavenue.tech" target="_blank" rel="noopener noreferrer" className="text-fuchsia-400 hover:text-fuchsia-300">Hart Avenue Radio &amp; OS</a></li>
              <li><a href="https://hartavenuebrowser.tech" target="_blank" rel="noopener noreferrer" className="text-cyan-400 hover:text-cyan-300">Hart Avenue Browser</a></li>
              <li><Link href="/tuner" className="text-emerald-400 hover:text-emerald-300">Live FM Tuner</Link></li>
            </ul>
          </div>

          <div>
            <h3 className="text-xs font-semibold uppercase tracking-wider text-zinc-200">
              Legal &amp; Data Policy
            </h3>
            <ul className="mt-3 space-y-2">
              <li><Link href="/about#metadata-policy" className="hover:text-amber-400">Zero-Audio Metadata Policy</Link></li>
              <li><Link href="/dmca" className="hover:text-amber-400">Copyright &amp; Metadata Corrections</Link></li>
              <li><Link href="/affiliate-disclosure" className="hover:text-amber-400">Affiliate Disclosure</Link></li>
              <li><Link href="/privacy" className="hover:text-amber-400">Privacy Policy</Link></li>
            </ul>
          </div>
        </div>

        {/* Mandatory Trademark & Copyright Safe-Harbor Notice */}
        <div className="pt-8 space-y-3 text-xs text-zinc-500 leading-relaxed">
          <p>
            <strong>Non-Affiliation &amp; Trademark Notice:</strong> MovieRadioDB is an independent,
            fan-maintained archival database and is not affiliated with, endorsed, sponsored, or
            approved by any motion picture studio, film distributor, production company, or
            record label. All film titles, fictional radio station names, character names, and trademarks
            are the property of their respective owners and are used strictly for nominative,
            informational, and archival identification.
          </p>
          <p>
            <strong>Metadata-Only Archive:</strong> MovieRadioDB does not host, stream, or distribute
            copyrighted audio files, film rips, or DJ voiceovers. All playback and playlist export
            features operate exclusively via official third-party APIs (Spotify, Apple Music) and
            licensed physical retail partners. As an Amazon Associate and retail affiliate partner,
            MovieRadioDB earns from qualifying physical soundtrack and merchandise purchases.
          </p>
          <p className="text-zinc-600 pt-2">
            &copy; {currentYear} MovieRadioDB.com. All database compilation and original editorial notes reserved.
          </p>
        </div>
      </div>
    </footer>
    </div>
    </>
  );
}
