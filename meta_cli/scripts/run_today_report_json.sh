#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

.venv/bin/python scripts/active_ads_report.py \
  --date-preset today \
  --output-dir "reports/daily/today" \
  --format json
