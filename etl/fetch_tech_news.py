#!/usr/bin/env python3
import datetime
import html
import json
import os
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

OUTPUT_PATHS = [
    "/var/lib/movieradiodb/live_news.json",
    "/var/lib/gameradiodb/live_news.json",
]

USER_AGENT = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"

X_ACCOUNTS = [
    {
        "handle": "VitalikButerin",
        "name": "Vitalik Buterin (@VitalikButerin)",
        "category": "Crypto",
        "badge": "X / @VITALIKBUTERIN",
        "impact": "Real-time protocol, cryptography, and Ethereum ecosystem commentary directly from Vitalik Buterin on X.",
        "tags": ["Vitalik", "X-Live", "Ethereum", "Crypto"],
        "limit": 4,
    },
    {
        "handle": "sundarpichai",
        "name": "Sundar Pichai (@sundarpichai)",
        "category": "Google & Cloudflare",
        "badge": "X / @SUNDARPICHAI",
        "impact": "Live announcements on Gemini, Google AI infrastructure, and quantum computing milestones.",
        "tags": ["SundarPichai", "X-Live", "GoogleAI", "Gemini"],
        "limit": 3,
    },
    {
        "handle": "eastdakota",
        "name": "Matthew Prince (@eastdakota)",
        "category": "Google & Cloudflare",
        "badge": "X / @EASTDAKOTA",
        "impact": "Real-time Cloudflare edge security, DDoS telemetry, and internet infrastructure updates.",
        "tags": ["MatthewPrince", "X-Live", "Cloudflare"],
        "limit": 3,
    },
    {
        "handle": "GoogleDeepMind",
        "name": "Google DeepMind (@GoogleDeepMind)",
        "category": "Google & Cloudflare",
        "badge": "X / @GOOGLEDEEPMIND",
        "impact": "Frontier AI research dispatches from Sergey Brin and the Google DeepMind team.",
        "tags": ["SergeyBrin", "X-Live", "DeepMind"],
        "limit": 3,
    },
]

NITTER_MIRRORS = [
    "https://xcancel.com",
    "https://nitter.poast.org",
    "https://nitter.privacydev.net",
]

CURATED_PQC_ARTICLES = [
    {
        "id": "hart-avenue-v046-cnsa2-rollout-2026-12",
        "category": "Quantum & PQC",
        "badge": "ECOSYSTEM RELEASE",
        "date": "2026-12-06",
        "source": "Hart Avenue Engineering",
        "url": "https://movieradiodb.com/browser",
        "title": "Hart Avenue Browser v0.4.6 & Hart Avenue OS Enforce System-Wide X25519MLKEM768 & Drop P-256",
        "summary": "Hart Avenue v0.4.6 removes NIST P-256 across both the Rust rustls stack and embedded WebViews, mandating hybrid X25519MLKEM768 + P-384 TLS 1.3 alongside Argon2id + XChaCha20-Poly1305 encrypted Private Spaces and CNSA 2.0 OpenSSL/GnuTLS OS profiles.",
        "impact": "Available now for Linux (.deb, .AppImage), Windows (.exe, .msi), and reproducible Hart Avenue OS images.",
        "tags": ["v0.4.6", "X25519MLKEM768", "Argon2id", "Zero-Knowledge"],
    },
    {
        "id": "oncd-nsa-cisa-pqc-advisory-2026-12",
        "category": "Quantum & PQC",
        "badge": "CRITICAL ADVISORY",
        "date": "2026-12-02",
        "source": "ONCD / NSA / CISA & 9 Frontier AI Labs",
        "url": "https://www.cisa.gov/quantum",
        "title": "Federal Cyber Agencies & Frontier AI Labs Urge Immediate Migration to NIST Post-Quantum Cryptography",
        "summary": "Following disclosures that frontier AI models accelerated theoretical lattice and elliptic-curve cryptanalysis, ONCD, NSA, and CISA joined Anthropic, OpenAI, Google, Microsoft, Apple, Cloudflare, Amazon, and Oracle in urging accelerated deployment of FIPS 203 (ML-KEM) and FIPS 204 (ML-DSA) against Harvest-Now-Decrypt-Later collection.",
        "impact": "Validates dropping classical NIST P-256 and enforcing hybrid X25519MLKEM768 + P-384 TLS 1.3 across browsers and OS kernels.",
        "tags": ["FIPS 203", "ML-KEM-768", "CNSA 2.0", "P-256 Deprecation"],
    },
]

RSS_FEEDS = [
    {
        "name": "OpenAI Research & News",
        "url": "https://openai.com/news/rss.xml",
        "category": "Artificial Intelligence",
        "badge": "OPENAI",
        "impact": "Tracks frontier reasoning models, API security, and AI alignment disclosures.",
        "tags": ["OpenAI", "FrontierAI", "AISecurity"],
        "limit": 3,
    },
    {
        "name": "Anthropic / Frontier AI Research",
        "url": "https://news.google.com/rss/search?q=Anthropic+Claude+AI+security+when:7d&hl=en-US&gl=US&ceid=US:en",
        "category": "Artificial Intelligence",
        "badge": "ANTHROPIC / AI",
        "impact": "Monitors Anthropic model releases, automated cryptanalysis research, and AI safety evaluations.",
        "tags": ["Anthropic", "Claude", "AISecurity"],
        "limit": 3,
    },
    {
        "name": "Vitalik Buterin (vitalik.eth.limo)",
        "url": "https://vitalik.eth.limo/feed.xml",
        "category": "Crypto",
        "badge": "VITALIK.ETH",
        "impact": "Tracks Ethereum protocol cryptography, account abstraction, and zero-knowledge proof research.",
        "tags": ["Vitalik", "Ethereum", "ZK-SNARKs"],
        "limit": 3,
    },
    {
        "name": "Sundar Pichai (Google Blog)",
        "url": "https://blog.google/authors/sundar-pichai/rss/",
        "category": "Google & Cloudflare",
        "badge": "GOOGLE CEO",
        "impact": "Direct strategic updates on Google AI infrastructure, Gemini deployment, and security initiatives.",
        "tags": ["SundarPichai", "Google", "Gemini"],
        "limit": 3,
    },
    {
        "name": "Sergey Brin / Google AI",
        "url": "https://blog.google/technology/ai/rss/",
        "category": "Artificial Intelligence",
        "badge": "GOOGLE AI / GEMINI",
        "impact": "Monitors frontier Gemini model architecture and AI research led by Sergey Brin and Google DeepMind.",
        "tags": ["SergeyBrin", "GoogleAI", "DeepMind"],
        "limit": 3,
    },
    {
        "name": "Matthew Prince / Cloudflare",
        "url": "https://blog.cloudflare.com/rss/",
        "category": "Google & Cloudflare",
        "badge": "CLOUDFLARE",
        "impact": "Edge network telemetry, DDoS mitigation, Zero Trust tunnels, and post-quantum TLS rollout.",
        "tags": ["MatthewPrince", "Cloudflare", "EdgeSecurity"],
        "limit": 3,
    },
    {
        "name": "Node.js Official",
        "url": "https://nodejs.org/en/feed/blog.xml",
        "category": "OpenSSH & Node.js",
        "badge": "NODE.JS RELEASE",
        "impact": "Tracks Node.js runtime security patches, OpenSSL updates, and LTS releases.",
        "tags": ["NodeJS", "RuntimeSecurity", "OpenSSL"],
        "limit": 4,
    },
    {
        "name": "OpenSSH / OpenBSD Journal",
        "url": "https://undeadly.org/cgi?action=rss",
        "category": "OpenSSH & Node.js",
        "badge": "OPENSSH / OPENBSD",
        "impact": "Tracks OpenSSH post-quantum key exchange defaults, sshd hardening, and OpenBSD advisories.",
        "tags": ["OpenSSH", "OpenBSD", "SSH"],
        "limit": 4,
    },
    {
        "name": "FBI Cyber Crime & News",
        "url": "https://www.fbi.gov/feeds/fbi-in-the-news/rss.xml",
        "category": "CVE & FBI Cyber",
        "badge": "FBI CYBER",
        "impact": "Federal law enforcement threat advisories, ransomware takedowns, and IC3 cybercrime alerts.",
        "tags": ["FBI", "IC3", "CyberCrime"],
        "limit": 4,
        "keywords": ["cyber", "ransomware", "ic3", "hack", "malware", "crypto", "fraud", "breach", "botnet"],
    },
]


def clean_text(raw: str, max_len: int = 340) -> str:
    if not raw:
        return ""
    text = re.sub(r"<[^>]+>", " ", html.unescape(raw))
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > max_len:
        return text[: max_len - 1].rsplit(" ", 1)[0] + "…"
    return text


def normalize_date(raw_date: str) -> str:
    if not raw_date:
        return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
    raw_date = raw_date.strip()
    m = re.match(r"^(\d{4}-\d{2}-\d{2})", raw_date)
    if m:
        return m.group(1)
    for fmt in (
        "%a, %d %b %Y %H:%M:%S %z",
        "%a, %d %b %Y %H:%M:%S %Z",
        "%d %b %Y %H:%M:%S %z",
        "%a, %d %b %Y",
    ):
        try:
            dt = datetime.datetime.strptime(raw_date, fmt)
            return dt.strftime("%Y-%m-%d")
        except ValueError:
            continue
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")


def fetch_url(url: str, timeout: int = 10) -> bytes:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/rss+xml, application/atom+xml, application/xml, application/json, text/xml;q=0.9, */*;q=0.8",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def fetch_x_account(acct: dict) -> list[dict]:
    handle = acct["handle"]
    limit = acct.get("limit", 3)
    items = []

    for mirror in NITTER_MIRRORS:
        feed_url = f"{mirror}/{handle}/rss"
        try:
            raw = fetch_url(feed_url, timeout=8)
            root = ET.fromstring(raw)
            for idx, node in enumerate(root.findall(".//item")):
                title = clean_text(node.findtext("title") or "", 180)
                link = (node.findtext("link") or "").strip()
                desc = clean_text(node.findtext("description") or "", 320)
                pub = normalize_date(node.findtext("pubDate") or "")
                if not title or title.startswith("RT by "):
                    continue
                x_url = re.sub(r"^https?://[^/]+", "https://x.com", link) if link else f"https://x.com/{handle}"
                items.append({
                    "id": f"x-{handle.lower()}-{idx}-{pub}",
                    "category": acct["category"],
                    "badge": acct["badge"],
                    "date": pub,
                    "source": acct["name"],
                    "url": x_url,
                    "title": title,
                    "summary": desc or title,
                    "impact": acct["impact"],
                    "tags": acct["tags"],
                })
                if len(items) >= limit:
                    break
            if items:
                print(f"[OK] X @{handle} via {mirror}: {len(items)} posts")
                return items
        except Exception:
            continue

    q = urllib.parse.quote(f"site:x.com/{handle} when:7d")
    gnews_url = f"https://news.google.com/rss/search?q={q}&hl=en-US&gl=US&ceid=US:en"
    try:
        raw = fetch_url(gnews_url, timeout=10)
        root = ET.fromstring(raw)
        for idx, node in enumerate(root.findall(".//item")):
            title = clean_text(node.findtext("title") or "", 180)
            link = (node.findtext("link") or "").strip()
            desc = clean_text(node.findtext("description") or "", 320)
            pub = normalize_date(node.findtext("pubDate") or "")
            if not title:
                continue
            title = re.sub(r"\s+-\s+X$", "", title)
            items.append({
                "id": f"xgnews-{handle.lower()}-{idx}-{pub}",
                "category": acct["category"],
                "badge": acct["badge"],
                "date": pub,
                "source": acct["name"],
                "url": link or f"https://x.com/{handle}",
                "title": title,
                "summary": desc or f"Latest post from @{handle} on X.",
                "impact": acct["impact"],
                "tags": acct["tags"],
            })
            if len(items) >= limit:
                break
        print(f"[OK] X @{handle} via Google News X-index: {len(items)} posts")
    except Exception as exc:
        print(f"[WARN] Failed X @{handle}: {exc}")

    return items


def parse_rss_or_atom(feed_cfg: dict) -> list[dict]:
    items = []
    try:
        raw = fetch_url(feed_cfg["url"])
        root = ET.fromstring(raw)
    except Exception as exc:
        print(f"[WARN] Failed RSS {feed_cfg['name']}: {exc}")
        return items

    keywords = [k.lower() for k in feed_cfg.get("keywords", [])]

    for idx, node in enumerate(root.findall(".//item")):
        title = clean_text(node.findtext("title") or "", 180)
        link = (node.findtext("link") or "").strip()
        desc = clean_text(node.findtext("description") or node.findtext("{http://purl.org/rss/1.0/modules/content/}encoded") or "", 320)
        pub = normalize_date(node.findtext("pubDate") or node.findtext("{http://purl.org/dc/elements/1.1/}date") or "")
        if not title:
            continue
        if keywords and not any(k in f"{title} {desc}".lower() for k in keywords):
            continue
        items.append({
            "id": f"rss-{re.sub(r'[^a-z0-9]+', '-', feed_cfg['name'].lower())}-{idx}-{pub}",
            "category": feed_cfg["category"],
            "badge": feed_cfg["badge"],
            "date": pub,
            "source": feed_cfg["name"],
            "url": link or feed_cfg["url"],
            "title": title,
            "summary": desc or f"Latest dispatch from {feed_cfg['name']}.",
            "impact": feed_cfg["impact"],
            "tags": feed_cfg["tags"],
        })
        if len(items) >= feed_cfg.get("limit", 4):
            break

    if not items:
        ns = {"atom": "http://www.w3.org/2005/Atom"}
        for idx, entry in enumerate(root.findall(".//atom:entry", ns)):
            title = clean_text(entry.findtext("atom:title", default="", namespaces=ns), 180)
            link_el = entry.find("atom:link[@rel='alternate']", ns) or entry.find("atom:link", ns)
            link = (link_el.attrib.get("href", "") if link_el is not None else "").strip()
            desc = clean_text(
                entry.findtext("atom:summary", default="", namespaces=ns)
                or entry.findtext("atom:content", default="", namespaces=ns),
                320,
            )
            pub = normalize_date(
                entry.findtext("atom:updated", default="", namespaces=ns)
                or entry.findtext("atom:published", default="", namespaces=ns)
            )
            if not title:
                continue
            if keywords and not any(k in f"{title} {desc}".lower() for k in keywords):
                continue
            items.append({
                "id": f"atom-{re.sub(r'[^a-z0-9]+', '-', feed_cfg['name'].lower())}-{idx}-{pub}",
                "category": feed_cfg["category"],
                "badge": feed_cfg["badge"],
                "date": pub,
                "source": feed_cfg["name"],
                "url": link or feed_cfg["url"],
                "title": title,
                "summary": desc or f"Latest dispatch from {feed_cfg['name']}.",
                "impact": feed_cfg["impact"],
                "tags": feed_cfg["tags"],
            })
            if len(items) >= feed_cfg.get("limit", 4):
                break

    print(f"[OK] {feed_cfg['name']}: {len(items)} items")
    return items


def fetch_cisa_kev(limit: int = 6) -> list[dict]:
    url = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
    items = []
    try:
        data = json.loads(fetch_url(url, timeout=15).decode("utf-8"))
        vulns = data.get("vulnerabilities", [])
        vulns_sorted = sorted(vulns, key=lambda v: v.get("dateAdded", ""), reverse=True)[:limit]
        for v in vulns_sorted:
            cve_id = v.get("cveID", "CVE-UNKNOWN")
            vendor = v.get("vendorProject", "Vendor")
            product = v.get("product", "Software")
            name = clean_text(v.get("vulnerabilityName", ""), 160)
            desc = clean_text(v.get("shortDescription", ""), 320)
            action = clean_text(v.get("requiredAction", ""), 220)
            date_added = normalize_date(v.get("dateAdded", ""))
            items.append({
                "id": f"kev-{cve_id.lower()}",
                "category": "CVE & FBI Cyber",
                "badge": f"CISA KEV • {cve_id}",
                "date": date_added,
                "source": f"Official CVE / CISA KEV ({vendor})",
                "url": f"https://nvd.nist.gov/vuln/detail/{cve_id}",
                "title": f"{cve_id}: {vendor} {product} — {name}",
                "summary": desc,
                "impact": action or "Apply vendor patches immediately per CISA Binding Operational Directive 22-01.",
                "tags": [cve_id, vendor.replace(" ", ""), "CISA-KEV", "ActiveExploit"],
            })
        print(f"[OK] CISA KEV Official CVEs: {len(items)} items")
    except Exception as exc:
        print(f"[WARN] Failed CISA KEV: {exc}")
    return items


def fetch_ic3_alerts(limit: int = 4) -> list[dict]:
    url = "https://www.ic3.gov/"
    items = []
    try:
        page = fetch_url(url, timeout=12).decode("utf-8", errors="ignore")
        matches = re.findall(r'href="(/PSA/\d{4}/[^"]+)"[^>]*>([^<]+)<', page)
        seen = set()
        for href, raw_title in matches:
            if href in seen:
                continue
            seen.add(href)
            title = clean_text(raw_title, 180)
            if len(title) < 12:
                continue
            items.append({
                "id": f"ic3-{re.sub(r'[^a-z0-9]+', '-', href.lower()).strip('-')}",
                "category": "CVE & FBI Cyber",
                "badge": "FBI IC3 ALERT",
                "date": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d"),
                "source": "FBI Internet Crime Complaint Center (IC3)",
                "url": f"https://www.ic3.gov{href}",
                "title": title,
                "summary": f"Official FBI IC3 Public Service Announcement / Industry Cyber Alert: {title}.",
                "impact": "Review indicators of compromise (IOCs) and harden exposed services against active threat actor TTPs.",
                "tags": ["FBI", "IC3", "PSA", "ThreatIntel"],
            })
            if len(items) >= limit:
                break
        print(f"[OK] FBI IC3 Alerts: {len(items)} items")
    except Exception as exc:
        print(f"[WARN] Failed IC3 scrape: {exc}")
    return items


def main():
    live_items = []
    for acct in X_ACCOUNTS:
        live_items.extend(fetch_x_account(acct))
    for cfg in RSS_FEEDS:
        live_items.extend(parse_rss_or_atom(cfg))
    live_items.extend(fetch_cisa_kev(limit=6))
    live_items.extend(fetch_ic3_alerts(limit=4))

    seen_titles = set()
    merged = []
    for item in sorted(live_items, key=lambda x: x.get("date", ""), reverse=True) + CURATED_PQC_ARTICLES:
        key = item["title"].strip().lower()[:90]
        if key in seen_titles:
            continue
        seen_titles.add(key)
        merged.append(item)

    payload = {
        "feed": "Hart Avenue Live Security & Tech Intelligence",
        "updated_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "sources": [
            "Vitalik Buterin (X + vitalik.eth.limo)",
            "Sundar Pichai (X + Google)",
            "Sergey Brin / Google DeepMind (X + AI)",
            "Matthew Prince / Cloudflare (X + Blog)",
            "OpenSSH / OpenBSD",
            "Node.js Security",
            "FBI Cyber Crime & IC3",
            "Official CVE / CISA KEV",
        ],
        "articles": merged[:50],
    }

    for out_path in OUTPUT_PATHS:
        parent = os.path.dirname(out_path)
        if os.path.isdir(parent):
            tmp = f"{out_path}.tmp"
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump(payload, fh, indent=2)
            os.replace(tmp, out_path)
            print(f"[SAVED] {out_path} ({len(payload['articles'])} total articles)")


if __name__ == "__main__":
    main()
