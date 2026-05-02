#!/usr/bin/env bash
# Fetch the last 7 complete days (D-7 through D-1) as individual daily files
# and store them as wiki snapshots. Run this once to bootstrap history before
# the first daily report, or any time a gap is detected.
set -euo pipefail

CLI_DIR="$(cd "$(dirname "$0")/.." && pwd)"
WIKI_DIR="$(cd "$CLI_DIR/.." && pwd)"
LOG_FILE="$CLI_DIR/logs/daily-report.log"

log() { echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*" | tee -a "$LOG_FILE"; }

log "=== Backfill start: fetching D-7 through D-1 ==="

cd "$CLI_DIR"

# Fetch each day individually so we get per-day metrics, not a 7-day aggregate.
# Builds a newline-separated list of "DATE: /path/to/file" for the Claude prompt.
FILE_MAP=""
for i in 7 6 5 4 3 2 1; do
  DATE="$(date -v-${i}d +%F)"
  OUT_DIR="reports/historical/backfill/$DATE"

  log "Fetching $DATE..."
  .venv/bin/python scripts/active_ads_report.py \
    --since "$DATE" \
    --until "$DATE" \
    --output-dir "$OUT_DIR" \
    >> "$LOG_FILE" 2>&1

  FILE_MAP="${FILE_MAP}  ${DATE}: ${CLI_DIR}/${OUT_DIR}/active_ads_report.json"$'\n'
done

log "All 7 days fetched. Writing wiki snapshots..."

cd "$WIKI_DIR"
claude --print --allowedTools "Read,Write,Edit,Bash" -p "
Backfill task: store 7 days of historical snapshots for SABIC — Meta Ads.
Do NOT generate daily reports — store raw snapshots only.

Data files (one JSON per day):
${FILE_MAP}
For EACH date listed above:
1. Read that date's JSON file.
2. Aggregate the 'adsets' array to campaign level:
   - Sum: impressions, amount_spent, link_clicks, purchases, conversion_value
   - Re-derive: link_ctr=(link_clicks/impressions)*100, cost_per_link_click=amount_spent/link_clicks, cpm=(amount_spent/impressions)*1000, cost_per_purchase=amount_spent/purchases, roas=conversion_value/amount_spent
   - If any denominator is zero, set the derived metric to 0.
3. Write one snapshot per campaign using the STORE_DATA format in CLAUDE.md:
   wiki/clients/sabic/ads-analytics/campaigns/as-eq-2026-prospecting/YYYY-MM-DD.md
   wiki/clients/sabic/ads-analytics/campaigns/as-eq-2026-retention/YYYY-MM-DD.md

Campaign slug mapping:
  'AS | EQ 2026 | Prospecting (ABO_7DC) - v2' → as-eq-2026-prospecting
  'AS | EQ 2026 | Retention (ABO_7DC) - v2'   → as-eq-2026-retention

After all snapshots are written, append ONE entry to log.md summarising the backfill
(operation: backfill, dates covered, campaigns stored).
" >> "$LOG_FILE" 2>&1

log "=== Backfill complete ==="
