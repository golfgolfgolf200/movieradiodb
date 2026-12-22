import type { Metadata } from "next";
import Link from "next/link";

export const metadata: Metadata = {
  title: "Hart Avenue Browser — Hardened Game-Radio Desktop Browser | MovieRadioDB",
  description:
    "Download Hart Avenue for Linux (.AppImage, .deb) and Windows (.exe, .msi). A privacy-first, 4-layer security-hardened desktop browser built for MovieRadioDB.com.",
  alternates: {
    canonical: "https://movieradiodb.com/browser",
  },
};

export default function BrowserDownloadPage() {
  const releaseBase = "https://github.com/golfgolfgolf200/hart-avenue/releases/latest/download";

  const jsonLd = {
    "@context": "https://schema.org",
    "@type": "SoftwareApplication",
    name: "Hart Avenue Browser",
    operatingSystem: "Linux, Windows 10, Windows 11",
    applicationCategory: "BrowserApplication",
    softwareVersion: "0.4.9",
    description:
      "Privacy-first, 4-layer security-hardened desktop browser built on Rust + Tauri v2 with zero telemetry and a built-in MovieRadioDB FM tuner.",
    url: "https://movieradiodb.com/browser",
    downloadUrl: "https://github.com/golfgolfgolf200/hart-avenue/releases/latest",
    offers: {
      "@type": "Offer",
      price: "0",
      priceCurrency: "USD",
    },
  };

  return (
    <main className="mx-auto max-w-5xl px-4 py-10 text-slate-100">
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }}
      />
      <div className="mb-8 rounded-2xl border border-cyan-500/30 bg-slate-900/90 p-6 shadow-xl">
        <div className="mb-3 flex flex-wrap items-center gap-2 text-xs font-bold uppercase tracking-wider">
          <span className="rounded bg-cyan-500/15 px-2.5 py-1 text-cyan-300 border border-cyan-500/40">
            Official Companion Browser
          </span>
          <span className="rounded bg-emerald-500/15 px-2.5 py-1 text-emerald-300 border border-emerald-500/40">
            v0.4.1 • PQC TLS (X25519MLKEM768) + 4-Layer Hardened
          </span>
          <span className="rounded bg-amber-500/15 px-2.5 py-1 text-amber-300 border border-amber-500/40">
            Zero Telemetry
          </span>
        </div>

        <h1 className="text-3xl font-extrabold tracking-tight text-white sm:text-4xl">
          Hart Avenue Browser
        </h1>
        <p className="mt-3 max-w-3xl text-base leading-relaxed text-slate-300">
          A privacy-first, multi-layer security-hardened desktop browser for{" "}
          <strong className="text-cyan-300">Linux</strong> and{" "}
          <strong className="text-cyan-300">Windows</strong>—built on Rust + Tauri v2 OS-sandboxed
          WebViews with a live MovieRadioDB FM Tuner sidebar and original era-inspired HUD skins.
        </p>

        <div className="mt-6 grid gap-4 sm:grid-cols-2">
          {/* Linux Downloads */}
          <div className="rounded-xl border border-slate-700 bg-slate-950/80 p-5">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-bold text-cyan-300">Linux (x86_64)</h2>
              <span className="text-xs text-slate-400">WebKitGTK Sandboxed</span>
            </div>
            <p className="mt-1 text-xs text-slate-400">
              Universal AppImage for any distro or native Debian/Ubuntu .deb package.
            </p>
            <div className="mt-4 flex flex-col gap-2.5">
              <a
                href={`${releaseBase}/Hart.Avenue_0.4.1_amd64.AppImage`}
                className="rounded-lg bg-cyan-400 px-4 py-2.5 text-center text-sm font-bold text-slate-950 hover:bg-cyan-300"
              >
                Download .AppImage (Universal Linux)
              </a>
        <p className="mt-1 text-[11px] text-slate-400">Linux AppImage users: if YouTube playback is blank, install <code className="text-cyan-300">gstreamer1.0-libav gstreamer1.0-plugins-bad</code>.</p>
              <a
                href={`${releaseBase}/Hart.Avenue_0.4.1_amd64.deb`}
                className="rounded-lg border border-cyan-500/50 bg-slate-900 px-4 py-2 text-center text-sm font-semibold text-cyan-200 hover:bg-slate-800"
              >
                Download .deb (Debian / Ubuntu / Mint)
              </a>
            </div>
          </div>

          {/* Windows Downloads */}
          <div className="rounded-xl border border-slate-700 bg-slate-950/80 p-5">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-bold text-amber-300">Windows 10 / 11 (x64)</h2>
              <span className="text-xs text-slate-400">WebView2 Isolated</span>
            </div>
            <p className="mt-1 text-xs text-slate-400">
              Standard NSIS setup executable or enterprise MSI installer package.
            </p>
            <div className="mt-4 flex flex-col gap-2.5">
              <a
                href={`${releaseBase}/Hart.Avenue_0.4.1_x64-setup.exe`}
                className="rounded-lg bg-amber-400 px-4 py-2.5 text-center text-sm font-bold text-slate-950 hover:bg-amber-300"
              >
                Download Installer (.exe)
              </a>
              <a
                href={`${releaseBase}/Hart.Avenue_0.4.1_x64_en-US.msi`}
                className="rounded-lg border border-amber-500/50 bg-slate-900 px-4 py-2 text-center text-sm font-semibold text-amber-200 hover:bg-slate-800"
              >
                Download Enterprise Package (.msi)
              </a>
            </div>
          </div>
        </div>

        <div className="mt-4 flex flex-wrap items-center justify-between gap-3 border-t border-slate-800 pt-4 text-xs text-slate-400">
          <span>
            Release manifest:{" "}
            <a href="/api/browser/latest.json" className="text-cyan-300 underline">
              /api/browser/latest.json
            </a>
          </span>
          <span>
            All builds:{" "}
            <a
              href="https://github.com/golfgolfgolf200/hart-avenue/releases"
              target="_blank"
              rel="noopener noreferrer"
              className="text-cyan-300 underline"
            >
              GitHub Releases &amp; SHA256SUMS.txt
            </a>
          </span>
        </div>
      </div>

      {/* What's New in v0.4.1 */}
      <section className="mb-8 rounded-2xl border border-emerald-500/30 bg-slate-900/80 p-6">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-xl font-bold text-white">What&apos;s New in v0.4.1 — Post-Quantum &amp; Private Spaces Upgrade</h2>
          <span className="rounded bg-emerald-500/15 px-2.5 py-1 text-xs font-bold text-emerald-300 border border-emerald-500/40">
            December 2026 Security Release
          </span>
        </div>
        <div className="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-3 text-sm">
          <div className="rounded-xl border border-slate-800 bg-slate-950 p-4">
            <h3 className="font-bold text-emerald-300">Hybrid Post-Quantum TLS 1.3</h3>
            <p className="mt-1 text-xs leading-relaxed text-slate-300">
              Prioritizes <code className="text-cyan-300">X25519MLKEM768</code> (NIST FIPS 203) key exchange across both the Rust backend agent and embedded WebViews.
            </p>
          </div>
          <div className="rounded-xl border border-slate-800 bg-slate-950 p-4">
            <h3 className="font-bold text-emerald-300">P-256 Dropped · P-384 Enforced</h3>
            <p className="mt-1 text-xs leading-relaxed text-slate-300">
              Explicitly removes NIST <code className="text-cyan-300">P-256 (secp256r1)</code> from key-exchange and signature policies, restricting handshakes to <code className="text-cyan-300">P-384</code>, <code className="text-cyan-300">Ed25519</code>, and <code className="text-cyan-300">RSA-3072+</code>.
            </p>
          </div>
          <div className="rounded-xl border border-slate-800 bg-slate-950 p-4">
            <h3 className="font-bold text-emerald-300">Zero-Knowledge Private Spaces</h3>
            <p className="mt-1 text-xs leading-relaxed text-slate-300">
              Includes local <code className="text-cyan-300">Argon2id + XChaCha20-Poly1305</code> Password &amp; 2FA Vault, Hart Write encrypted docs, Hart Grid spreadsheets, and Anti-Venom EVM guard.
            </p>
          </div>
        </div>
      </section>

      {/* 4-Layer Security Architecture */}
      <section id="security" className="mb-8 rounded-2xl border border-slate-800 bg-slate-900/70 p-6">
        <h2 className="text-xl font-bold text-white">4-Layer Security &amp; Privacy Hardening</h2>
        <div className="mt-4 grid gap-4 sm:grid-cols-2">
          <div className="rounded-xl border border-slate-800 bg-slate-950 p-4">
            <h3 className="font-bold text-cyan-300">Layer 1 — Network &amp; DNS Privacy</h3>
            <p className="mt-1 text-sm text-slate-300">
              Enforces TLS 1.3 with <code className="text-cyan-300">X25519MLKEM768</code> + <code className="text-cyan-300">P-384</code> (dropping <code className="text-cyan-300">P-256</code>), global HTTPS-Only upgrades, blocks high-risk URI schemes (
              <code>javascript:</code>, <code>data:</code>, <code>file:</code>), prevents WebRTC
              local IP leaks, and supports Quad9 / Mullvad DNS-over-HTTPS.
            </p>
          </div>
          <div className="rounded-xl border border-slate-800 bg-slate-950 p-4">
            <h3 className="font-bold text-cyan-300">Layer 2 — Process Sandboxing &amp; Surface Lock</h3>
            <p className="mt-1 text-sm text-slate-300">
              Runs origins in strict OS-isolated WebView processes (<code>WEBKIT_FORCE_SANDBOX=1</code>{" "}
              on Linux, <code>StrictOriginIsolation</code> on Windows) and blocks WebUSB,
              WebBluetooth, WebSerial, and WebMIDI.
            </p>
          </div>
          <div className="rounded-xl border border-slate-800 bg-slate-950 p-4">
            <h3 className="font-bold text-cyan-300">Layer 3 — Shell Privilege Separation</h3>
            <p className="mt-1 text-sm text-slate-300">
              Tauri v2 capability manifests restrict IPC commands strictly to the local HUD with
              a locked Content Security Policy (<code>default-src &apos;self&apos;</code>) and zero
              host filesystem or shell exposure.
            </p>
          </div>
          <div className="rounded-xl border border-slate-800 bg-slate-950 p-4">
            <h3 className="font-bold text-cyan-300">Layer 4 — Verifiable Supply Chain</h3>
            <p className="mt-1 text-sm text-slate-300">
              Every Linux and Windows binary is compiled reproducibly in GitHub Actions and
              published alongside <code>SHA256SUMS.txt</code> so you can verify integrity before
              running.
            </p>
          </div>
        </div>
      </section>

      {/* Original Era-Inspired HUD Skins */}
      <section className="mb-8 rounded-2xl border border-slate-800 bg-slate-900/70 p-6">
        <h2 className="text-xl font-bold text-white">Original Era-Inspired HUD Themes</h2>
        <p className="mt-1 text-sm text-slate-400">
          100% original visual themes inspired by classic gaming eras—zero third-party trademarks or
          copyrighted assets bundled.
        </p>
        <div className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-4 text-sm">
          <div className="rounded-lg border border-fuchsia-500/30 bg-slate-950 p-3.5">
            <div className="font-bold text-fuchsia-300">1980s Neon Synth Deck</div>
            <div className="mt-1 text-xs text-slate-400">Magenta &amp; cyan analog FM dial styling.</div>
          </div>
          <div className="rounded-lg border border-amber-500/30 bg-slate-950 p-3.5">
            <div className="font-bold text-amber-300">Pip-Amber Phosphor Terminal</div>
            <div className="mt-1 text-xs text-slate-400">Monochrome amber/green CRT scanline HUD.</div>
          </div>
          <div className="rounded-lg border border-yellow-500/30 bg-slate-950 p-3.5">
            <div className="font-bold text-yellow-300">Night-Ops Cybernetic HUD</div>
            <div className="mt-1 text-xs text-slate-400">Dark slate with yellow &amp; cyan telemetry bars.</div>
          </div>
          <div className="rounded-lg border border-lime-500/30 bg-slate-950 p-3.5">
            <div className="font-bold text-lime-300">Y2K Cel-Shaded Street Deck</div>
            <div className="mt-1 text-xs text-slate-400">High-contrast vector borders &amp; street-radio palette.</div>
          </div>
        </div>
      </section>

      {/* SHA-256 Verification Instructions */}
      <section className="rounded-2xl border border-slate-800 bg-slate-900/70 p-6">
        <h2 className="text-xl font-bold text-white">Verify Your Download (SHA-256)</h2>
        <div className="mt-4 grid gap-4 sm:grid-cols-2 text-xs">
          <div className="rounded-lg border border-slate-800 bg-slate-950 p-4">
            <div className="mb-2 font-bold text-cyan-300">Linux Terminal Verification</div>
            <pre className="overflow-x-auto text-slate-300">
              {`sha256sum -c SHA256SUMS.txt --ignore-missing`}
            </pre>
          </div>
          <div className="rounded-lg border border-slate-800 bg-slate-950 p-4">
            <div className="mb-2 font-bold text-amber-300">Windows PowerShell Verification</div>
            <pre className="overflow-x-auto text-slate-300">
              {`Get-FileHash .\\Hart.Avenue_0.4.1_x64-setup.exe -Algorithm SHA256`}
            </pre>
          </div>
        </div>
        <div className="mt-6 text-sm">
          <Link href="/tuner" className="font-semibold text-cyan-300 hover:underline">
            ← Launch the Web Interactive FM Tuner on MovieRadioDB.com
          </Link>
        </div>
      </section>
    </main>
  );
}
