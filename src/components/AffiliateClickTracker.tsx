"use client";

import { useEffect } from "react";

declare global {
  interface Window {
    umami?: {
      track: (eventName: string, eventData?: Record<string, string>) => void;
    };
  }
}

function classifyPartner(href: string): "amazon" | "ebay" | "apple_music" | "discogs" | "stripe" | null {
  try {
    const url = new URL(href);
    const host = url.hostname.toLowerCase();
    if (host.includes("amazon.")) return "amazon";
    if (host.includes("ebay.")) return "ebay";
    if (host === "music.apple.com") return "apple_music";
    if (host.includes("discogs.com")) return "discogs";
    if (host === "buy.stripe.com") return "stripe";
    return null;
  } catch {
    return null;
  }
}

export function AffiliateClickTracker() {
  useEffect(() => {
    function handleDocumentClick(event: MouseEvent) {
      const target = event.target as HTMLElement | null;
      const anchor = target?.closest("a[href]") as HTMLAnchorElement | null;
      if (!anchor) return;

      const partner = classifyPartner(anchor.href);
      if (!partner) return;

      const payload = {
        partner,
        path: window.location.pathname,
        label: (anchor.textContent || "").trim().slice(0, 120),
        destination: anchor.href.slice(0, 500),
      };

      if (typeof window.umami?.track === "function") {
        window.umami.track("affiliate_click", payload);
      }

      const blob = new Blob([JSON.stringify(payload)], { type: "application/json" });
      if (typeof navigator.sendBeacon === "function") {
        navigator.sendBeacon("/api/telemetry/affiliate-click", blob);
      } else {
        fetch("/api/telemetry/affiliate-click", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
          keepalive: true,
        }).catch(() => {});
      }
    }

    document.addEventListener("click", handleDocumentClick, { capture: true, passive: true });
    return () => document.removeEventListener("click", handleDocumentClick, { capture: true });
  }, []);

  return null;
}
