#!/usr/bin/env bash
set -euo pipefail

echo "=== [1/2] Running 60-movie ingestion & Amazon affiliate release builder ==="
sudo -u gameradiodbuser /opt/movieradiodb/etl/.venv/bin/python /opt/movieradiodb/etl/ingest_wave6_to_11.py

echo "=== [2/2] Deploying movieradiodb.com & submitting expanded sitemap to IndexNow ==="
/home/heyheyhey22-0-0/projects/movieradiodb.com/scripts/deploy.sh

echo "=== Final Database Counts ==="
docker exec movieradiodb_postgres psql -U movieradiodb -d movieradiodb -c "
SELECT relname AS table_name, n_live_tup AS approx_rows
FROM pg_stat_user_tables
ORDER BY n_live_tup DESC;"
echo "=== ALL DONE ==="
