#!/usr/bin/env bash
# Fetch today's intraday data and write a formatted page to the wiki.
set -euo pipefail

CLI_DIR="$(cd "$(dirname "$0")/.." && pwd)"

echo "[$(date '+%H:%M:%S')] Fetching today's Meta Ads data..."
cd "$CLI_DIR"
.venv/bin/python scripts/active_ads_report.py \
  --date-preset today \
  --output-dir "reports/daily/today"

echo "[$(date '+%H:%M:%S')] Writing wiki page..."
.venv/bin/python scripts/format_today_wiki.py

echo "[$(date '+%H:%M:%S')] Done."
