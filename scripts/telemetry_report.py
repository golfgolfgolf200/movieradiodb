#!/usr/bin/env python3
import os
import re
from collections import Counter
import psycopg2
from dotenv import load_dotenv

load_dotenv("/opt/gameradiodb/.env")
load_dotenv()

LOG_PATH = "/var/log/gameradiodb/access.log"
BOT_PATTERN = re.compile(
    r"(Googlebot|Bingbot|Slurp|DuckDuckBot|Baiduspider|YandexBot|Applebot|AhrefsBot|SemrushBot|GPTBot|ClaudeBot)",
    re.IGNORECASE,
)
CLF_LINE = re.compile(r'^\S+ \S+ \S+ \[([^\]]+)\] "(\S+) (\S+) [^"]+" \d+ \d+ "([^"]*)" "([^"]*)"')


def print_catalog_and_clicks():
    conn = psycopg2.connect(os.environ["DATABASE_URL"])
    with conn.cursor() as cur:
        print("=== DATABASE CATALOG TOTALS ===")
        for tbl in ("franchises", "games", "audio_collections", "tracks", "entities", "physical_releases"):
            cur.execute(f"SELECT COUNT(*) FROM {tbl};")
            print(f"  {tbl:<20}: {cur.fetchone()[0]}")

        print("\n=== AFFILIATE CLICKS BY PARTNER ===")
        cur.execute(
            """
            SELECT partner, COUNT(*) AS clicks, MAX(clicked_at) AS last_click
            FROM affiliate_clicks
            GROUP BY partner
            ORDER BY clicks DESC;
            """
        )
        rows = cur.fetchall()
        if not rows:
            print("  No affiliate clicks recorded yet.")
        else:
            for partner, clicks, last_click in rows:
                print(f"  {partner:<15}: {clicks:<6} (Last: {last_click})")

        print("\n=== TOP 10 CONVERTING PAGES (AFFILIATE CLICKS) ===")
        cur.execute(
            """
            SELECT source_path, partner, COUNT(*) AS clicks
            FROM affiliate_clicks
            GROUP BY source_path, partner
            ORDER BY clicks DESC
            LIMIT 10;
            """
        )
        for path, partner, clicks in cur.fetchall():
            print(f"  {clicks:<4} | {partner:<12} | {path}")
    conn.close()


def print_crawl_summary():
    print("\n=== SEARCH ENGINE BOT & TRAFFIC LOG SUMMARY ===")
    if not os.path.exists(LOG_PATH):
        print(f"  Log file not found at {LOG_PATH}")
        return

    total_hits = 0
    bot_counts = Counter()
    bot_paths = Counter()
    human_paths = Counter()

    with open(LOG_PATH, "r", encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            m = CLF_LINE.match(line.strip())
            if not m:
                continue
            total_hits += 1
            _, _, path, _, ua = m.groups()
            bot_match = BOT_PATTERN.search(ua)
            if bot_match:
                bot_name = bot_match.group(1)
                bot_counts[bot_name] += 1
                bot_paths[path] += 1
            else:
                human_paths[path] += 1

    print(f"  Total logged pageviews : {total_hits}")
    print(f"  Search/AI bot hits     : {sum(bot_counts.values())}")
    for bot, cnt in bot_counts.most_common(10):
        print(f"    - {bot:<18}: {cnt}")

    print("\n  Top 10 Bot-Crawled Paths:")
    for path, cnt in bot_paths.most_common(10):
        print(f"    {cnt:<5} | {path}")

    print("\n  Top 10 Visitor Paths:")
    for path, cnt in human_paths.most_common(10):
        print(f"    {cnt:<5} | {path}")


if __name__ == "__main__":
    print_catalog_and_clicks()
    print_crawl_summary()
