import { NextResponse } from "next/server";

export const dynamic = "force-static";

export async function GET() {
  const version = "0.4.9";
  const base = "https://github.com/golfgolfgolf200/hart-avenue/releases/latest/download";
  const linuxAppImage = `${base}/Hart.Avenue_${version}_amd64.AppImage`;
  const linuxDeb = `${base}/Hart.Avenue_${version}_amd64.deb`;
  const windowsExe = `${base}/Hart.Avenue_${version}_x64-setup.exe`;
  const windowsMsi = `${base}/Hart.Avenue_${version}_x64_en-US.msi`;

  return NextResponse.json(
    {
      product: "Hart Avenue",
      identifier: "com.movieradiodb.hartavenue.spaces",
      version,
      released_at: "2026-12-06",
      security_policy_url: "https://movieradiodb.com/browser#security",
      github_releases_url: "https://github.com/golfgolfgolf200/hart-avenue/releases",
      checksums_url: `${base}/SHA256SUMS.txt`,
      downloads: {
        linuxAppImage,
        linuxDeb,
        windowsExe,
        windowsMsi,
      },
      artifacts: {
        linux_appimage: {
          filename: `Hart.Avenue_${version}_amd64.AppImage`,
          url: linuxAppImage,
        },
        linux_deb: {
          filename: `Hart.Avenue_${version}_amd64.deb`,
          url: linuxDeb,
        },
        windows_exe: {
          filename: `Hart.Avenue_${version}_x64-setup.exe`,
          url: windowsExe,
        },
        windows_msi: {
          filename: `Hart.Avenue_${version}_x64_en-US.msi`,
          url: windowsMsi,
        },
      },
      security_posture: {
        https_only: true,
        site_isolation: true,
        webrtc_ip_protection: true,
        hardware_apis_blocked: ["WebUSB", "WebBluetooth", "WebSerial", "WebMIDI"],
        zero_telemetry: true,
        post_quantum_vault: "Argon2id + XChaCha20-Poly1305",
      },
    },
    {
      headers: {
        "Cache-Control": "public, max-age=300, s-maxage=300",
        "Access-Control-Allow-Origin": "*",
      },
    }
  );
}
