#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
APP_DIR="/opt/movieradiodb"
APP_USER="gameradiodbuser"
SERVICE_NAME="movieradiodb.service"
LOCAL_ORIGIN="http://127.0.0.1:3015"

echo "==> [1/5] Syncing ${REPO_DIR} -> ${APP_DIR}..."
sudo rsync -a --delete \
  --exclude='.git' \
  --exclude='node_modules' \
  --exclude='.next' \
  --exclude='.env*' \
  --exclude='etl/.venv' \
  --exclude='postgres_data' \
  "${REPO_DIR}/" "${APP_DIR}/"

sudo chown -R "${APP_USER}:${APP_USER}" "${APP_DIR}"

echo "==> [2/5] Building Next.js production bundle as ${APP_USER}..."
sudo -u "${APP_USER}" bash -c "cd '${APP_DIR}' && npm run build"

echo "==> [3/5] Restarting ${SERVICE_NAME}..."
sudo systemctl restart "${SERVICE_NAME}"

echo "==> [4/5] Waiting for ${LOCAL_ORIGIN}/api/health..."
for i in $(seq 1 20); do
  if curl -sf "${LOCAL_ORIGIN}/api/health" >/dev/null 2>&1; then
    echo "    Service healthy after ${i}s."
    break
  fi
  if [ "$i" -eq 20 ]; then
    echo "ERROR: ${SERVICE_NAME} did not become healthy within 20s." >&2
    exit 1
  fi
  sleep 1
done

echo "==> [5/5] Submitting sitemap URLs to IndexNow in batches of 500..."
sudo python3 - <<'PYEOF'
import re
import json
import urllib.request

env = {}
with open("/opt/movieradiodb/.env", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        if "PRIVATE" in line or line.startswith("MII"):
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")

token = env.get("INDEXNOW_ADMIN_TOKEN", "")
if not token:
    raise SystemExit("ERROR: INDEXNOW_ADMIN_TOKEN missing in /opt/movieradiodb/.env")

xml = urllib.request.urlopen("http://127.0.0.1:3015/sitemap.xml", timeout=15).read().decode("utf-8")
all_urls = re.findall(r"<loc>(https://movieradiodb\.com/[^<]*)</loc>", xml)
allowed_re = re.compile(
    r"^https://movieradiodb\.com/(?:$|sitemap\.xml$|(?:stations|soundtracks|scores|movies|vinyl|(?:movie|station|artist|song|dj)/[a-z0-9-]+)$)$"
)
valid_urls = [u for u in all_urls if allowed_re.match(u)]

print(f"    Found {len(valid_urls)} valid URLs in sitemap.xml")
for i in range(0, len(valid_urls), 500):
    batch = valid_urls[i : i + 500]
    req = urllib.request.Request(
        "http://127.0.0.1:3015/api/internal/indexnow",
        data=json.dumps({"urls": batch}).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        print(f"    Batch {i // 500 + 1}: {resp.read().decode('utf-8')}")
PYEOF

echo "==> Deployment and IndexNow sync completed successfully."
