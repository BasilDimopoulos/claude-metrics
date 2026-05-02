#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

SINCE="$(date -v-7d +%F)"
UNTIL="$(date -v-1d +%F)"

.venv/bin/python scripts/active_ads_report.py \
  --since "$SINCE" \
  --until "$UNTIL" \
  --output-dir "reports/historical/last_7d" \
  --format json
