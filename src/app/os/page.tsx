import type { Metadata } from "next";
import React from "react";

export const metadata: Metadata = {
  title: "Hart Avenue OS — Post-Quantum Hardened Linux Workstation (CNSA 2.0)",
  description:
    "Download Hart Avenue OS: a zero-telemetry, immutable x86_64 Linux operating system engineered with NIST CNSA 2.0 post-quantum cryptography (FIPS 203 ML-KEM, FIPS 204 ML-DSA, FIPS 205 SLH-DSA), LUKS2 + TPM 2.0, AppArmor MAC, and Hart Avenue PQC Browser.",
  keywords: [
    "Hart Avenue OS",
    "Post-Quantum Linux",
    "Post-Quantum Operating System",
    "CNSA 2.0 Linux",
    "Quantum Resistant OS",
    "NIST FIPS 203 ML-KEM",
    "FIPS 205 SLH-DSA",
    "Zero Telemetry Linux",
    "Privacy Linux Distro",
    "Immutable Linux UKI",
  ],
  alternates: {
    canonical: "https://movieradiodb.com/os",
  },
  openGraph: {
    title: "Hart Avenue OS — Quantum-Resistant Linux From Firmware to Browser Tab",
    description:
      "Full-service, zero-telemetry x86_64 Linux OS hardened with NIST FIPS 203/204/205 post-quantum cryptography, AppArmor, nftables, and pre-installed Hart Avenue PQC Browser.",
    url: "https://movieradiodb.com/os",
    siteName: "Hart Avenue",
    type: "website",
  },
  twitter: {
    card: "summary_large_image",
    title: "Hart Avenue OS — Post-Quantum Hardened Linux (CNSA 2.0)",
    description:
      "Immutable, zero-telemetry Linux workstation with UEFI Secure Boot + SLH-DSA, LUKS2 AES-256-XTS + TPM 2.0, OpenSSH PQC KEX, and Hart Avenue Browser.",
  },
  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
      "max-snippet": -1,
      "max-image-preview": "large",
    },
  },
};

const SECURITY_LAYERS = [
  {
    layer: "L0 Firmware & Boot",
    spec: "UEFI Secure Boot + FIPS 205 SLH-DSA-256f + SP 800-208 XMSS",
    status: "[VERIFIED]",
  },
  {
    layer: "L1 Kernel & MAC",
    spec: "Linux HWE UKI + lockdown=confidentiality + AppArmor Enforcing",
    status: "[LOCKED]",
  },
  {
    layer: "L2 Data at Rest",
    spec: "LUKS2 + Argon2id + AES-256-XTS (512-bit) + TPM 2.0 PCR 0,2,4,7",
    status: "[ON]",
  },
  {
    layer: "L3 Remote & Firewall",
    spec: "Default-Deny nftables + OpenSSH Hybrid PQC (mlkem768x25519)",
    status: "[ON]",
  },
  {
    layer: "L4 Mesh & VPN",
    spec: "WireGuard 256-bit PSK + Rosenpass (ML-KEM-1024 + McEliece)",
    status: "[ON]",
  },
  {
    layer: "L5 TLS & DNSSEC",
    spec: "TLS 1.3 X25519MLKEM768 + Unbound DNSSEC (FN-DSA Agile) + Quad9",
    status: "[ON]",
  },
];

const OS_FEATURES = [
  {
    title: "NIST CNSA 2.0 Bare-Metal Root of Trust",
    body: "Boots from a signed Unified Kernel Image (UKI) attested with stateless hash-based FIPS 205 SLH-DSA-SHAKE-256f signatures and kernel confidentiality lockdown.",
  },
  {
    title: "Quantum-Hardened LUKS2 + TPM 2.0",
    body: "Full-disk encryption formatted with 512-bit AES-256-XTS, memory-hard Argon2id KDF, and SHA-384 integrity bound directly to hardware TPM 2.0 PCRs 0, 2, 4, and 7.",
  },
  {
    title: "Pre-Installed Hart Avenue PQC Browser",
    body: "Ships natively with Hart Avenue PQC—v0.4.6 with TLS 1.3 X25519MLKEM768 + P-384 enforcement (P-256 dropped), OS-sandboxed WebViews, and Argon2id + XChaCha20-Poly1305 encrypted Private Spaces, and built-in MovieRadioDB FM.",
  },
  {
    title: "Zero Classical Network Fallbacks",
    body: "System OpenSSL enforces X25519MLKEM768 TLS 1.3, default-deny nftables blocks unsolicited inbound ports, and Unbound validates DNSSEC over encrypted Quad9 DoT.",
  },
  {
    title: "Crypto-Agile FN-DSA (FALCON) DNSSEC",
    body: "Engineered for compact ~666-byte FN-DSA-512 verification inside single-packet UDP DNSSEC responses while keeping signing keys on side-channel-resistant primitives.",
  },
  {
    title: "Full-Service Workstation & Gaming Ready",
    body: "Built on modern Linux HWE kernels with PipeWire low-latency audio, Wayland compositor, Flatpak sandboxing, and Steam/Proton compatibility with zero telemetry.",
  },
];

const FAQ_ITEMS = [
  {
    q: "What makes Hart Avenue OS post-quantum secure?",
    a: "Every cryptographic boundary—from UEFI boot attestation (FIPS 205 SLH-DSA) and LUKS2 512-bit AES-256-XTS disk encryption to TLS 1.3 (X25519MLKEM768), OpenSSH hybrid KEX, WireGuard + Rosenpass, and the pre-installed Hart Avenue PQC Browser—eliminates classical RSA/ECC single points of failure.",
  },
  {
    q: "Can I use Hart Avenue OS as my daily desktop and gaming OS?",
    a: "Yes. Hart Avenue OS is a full-service x86_64 Linux workstation featuring a Wayland compositor, PipeWire low-latency audio, Flatpak application sandboxing, hardware GPU drivers, and full Steam/Proton support without background telemetry.",
  },
  {
    q: "How do I verify my Hart Avenue OS download?",
    a: "Every release ships with SHA-384 and BLAKE3 checksum manifests signed with our offline NIST FIPS 205 SLH-DSA-SHAKE-256f public key so you can verify authenticity before flashing.",
  },
];

export default function HartAvenueOSPage() {
  const jsonLd = {
    "@context": "https://schema.org",
    "@graph": [
      {
        "@type": "SoftwareApplication",
        name: "Hart Avenue OS",
        operatingSystem: "Linux (x86_64)",
        applicationCategory: "OperatingSystem",
        softwareVersion: "0.1.0-pqc",
        offers: {
          "@type": "Offer",
          price: "0",
          priceCurrency: "USD",
        },
        description:
          "Immutable, zero-telemetry post-quantum Linux operating system hardened to NIST CNSA 2.0 standards with UEFI Secure Boot, FIPS 205 SLH-DSA, LUKS2 AES-256-XTS + TPM 2.0, AppArmor MAC, and Hart Avenue PQC Browser.",
        url: "https://movieradiodb.com/os",
        downloadUrl: "https://github.com/golfgolfgolf200/hart-avenue-os/releases",
        publisher: {
          "@type": "Organization",
          name: "Hart Avenue",
          url: "https://hartavenue.tech",
        },
      },
      {
        "@type": "FAQPage",
        mainEntity: FAQ_ITEMS.map((item) => ({
          "@type": "Question",
          name: item.q,
          acceptedAnswer: {
            "@type": "Answer",
            text: item.a,
          },
        })),
      },
    ],
  };

  return (
    <main className="min-h-screen bg-[#0a0814] text-slate-100 font-mono selection:bg-sky-400 selection:text-slate-950">
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }}
      />

      {/* Top HUD Bar */}
      <header className="border-b border-sky-400/25 bg-[#110d24]/90 backdrop-blur-md px-6 py-3 flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <span className="px-2.5 py-1 text-xs font-bold tracking-wider uppercase rounded border border-pink-400/50 bg-pink-500/15 text-pink-300">
            HART AVENUE OS
          </span>
          <span className="px-2.5 py-1 text-xs font-bold tracking-wider uppercase rounded border border-sky-400/50 bg-sky-500/15 text-sky-300">
            CNSA 2.0 • POST-QUANTUM LINUX
          </span>
        </div>
        <nav aria-label="Ecosystem Navigation" className="flex items-center gap-4 text-xs text-slate-300">
          <a href="https://hartavenuebrowser.tech" className="hover:text-sky-300 transition">
            Hart Avenue Browser
          </a>
          <a href="https://hartavenue.tech" className="hover:text-pink-300 transition">
            Hart Avenue FM
          </a>
          <a href="https://movieradiodb.com" className="hover:text-amber-300 transition">
            MovieRadioDB
          </a>
        </nav>
      </header>

      {/* Hero + Security Matrix */}
      <section className="max-w-6xl mx-auto px-6 py-12 grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
        <div className="lg:col-span-7 rounded-xl border border-pink-400/30 bg-[#130f26]/85 p-7 shadow-2xl">
          <p className="text-xs uppercase tracking-widest text-pink-300 mb-2">
            IMMUTABLE POST-QUANTUM WORKSTATION • X86_64
          </p>
          <h1 className="text-3xl sm:text-4xl font-bold text-white leading-tight mb-4">
            Quantum-Resistant From UEFI Firmware to Browser Tab.
          </h1>
          <p className="text-sm text-slate-300 leading-relaxed mb-6">
            Hart Avenue OS eliminates classical RSA and Elliptic-Curve weak links across boot,
            disk, SSH, VPN, DNS, and web browsing—combining NIST FIPS 203/204/205 cryptography
            with a zero-telemetry 1980s Synth Beach workstation experience.
          </p>

          <div className="flex flex-wrap gap-3 mb-4">
            <a
              href="https://github.com/golfgolfgolf200/hart-avenue-os/releases"
              className="px-4 py-2.5 rounded-lg bg-sky-400 text-slate-950 font-bold text-xs uppercase tracking-wider hover:bg-sky-300 transition"
            >
              Download Unified Kernel Image (.efi)
            </a>
            <a
              href="https://github.com/golfgolfgolf200/hart-avenue-os/releases"
              className="px-4 py-2.5 rounded-lg border border-pink-400/60 bg-pink-500/15 text-pink-200 font-bold text-xs uppercase tracking-wider hover:bg-pink-500/25 transition"
            >
              Verify SHA-384 &amp; BLAKE3 + SLH-DSA
            </a>
          </div>
          <p className="text-[11px] text-slate-400">
            Includes Hart Avenue PQC Browser v0.4.6 • Zero Telemetry • Open-Source Build Recipes
          </p>
        </div>

        {/* Multi-Layer OS Security Matrix */}
        <aside className="lg:col-span-5 rounded-xl border border-sky-400/30 bg-[#130f26]/85 p-6 shadow-2xl">
          <h2 className="text-xs font-bold uppercase tracking-widest text-pink-300 mb-4">
            FULL-STACK PQC SECURITY MATRIX
          </h2>
          <div className="space-y-2.5 text-xs">
            {SECURITY_LAYERS.map((item) => (
              <div
                key={item.layer}
                className="flex items-start justify-between gap-3 border-b border-slate-800/80 pb-2"
              >
                <div>
                  <div className="text-sky-300 font-semibold">{item.layer}</div>
                  <div className="text-slate-400 text-[11px]">{item.spec}</div>
                </div>
                <span className="text-emerald-400 font-bold shrink-0">{item.status}</span>
              </div>
            ))}
          </div>
        </aside>
      </section>

      {/* Feature Grid */}
      <section className="max-w-6xl mx-auto px-6 pb-12">
        <h2 className="text-xs font-bold uppercase tracking-widest text-sky-300 mb-5">
          ENGINEERED FOR POST-QUANTUM RESILIENCE &amp; DAILY PERFORMANCE
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {OS_FEATURES.map((feat) => (
            <article
              key={feat.title}
              className="rounded-xl border border-slate-800 bg-[#130f26]/80 p-5 hover:border-sky-400/40 transition"
            >
              <h3 className="text-sm font-bold text-sky-300 mb-2">{feat.title}</h3>
              <p className="text-xs text-slate-300 leading-relaxed">{feat.body}</p>
            </article>
          ))}
        </div>
      </section>

      {/* Search-Indexable Technical FAQ */}
      <section className="max-w-6xl mx-auto px-6 pb-16">
        <h2 className="text-xs font-bold uppercase tracking-widest text-pink-300 mb-5">
          FREQUENTLY ASKED QUESTIONS — HART AVENUE OS
        </h2>
        <div className="space-y-4">
          {FAQ_ITEMS.map((item) => (
            <div
              key={item.q}
              className="rounded-xl border border-slate-800 bg-[#130f26]/80 p-5"
            >
              <h3 className="text-sm font-bold text-white mb-1.5">{item.q}</h3>
              <p className="text-xs text-slate-300 leading-relaxed">{item.a}</p>
            </div>
          ))}
        </div>
      </section>
    </main>
  );
}
