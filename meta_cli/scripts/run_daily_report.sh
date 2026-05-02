#!/usr/bin/env bash
# Daily report pipeline.
# Fetches yesterday's Meta Ads data then hands off to Claude to store snapshots,
# compute comparisons, evaluate red flags, and write the report.
set -euo pipefail

CLI_DIR="$(cd "$(dirname "$0")/.." && pwd)"
WIKI_DIR="$(cd "$CLI_DIR/.." && pwd)"
REPORT_DATE="$(date -v-1d +%F)"
LOG_FILE="$CLI_DIR/logs/daily-report.log"

log() { echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*" | tee -a "$LOG_FILE"; }

log "=== Daily report start — $REPORT_DATE ==="

# 1. Auth check
log "Checking Meta auth..."
cd "$CLI_DIR"
.venv/bin/meta auth status >> "$LOG_FILE" 2>&1

# 2. Check for sufficient history; backfill if this is a first run or gap exists.
# Uses the prospecting campaign folder as the reference (primary campaign by spend).
SNAPSHOT_DIR="$WIKI_DIR/wiki/clients/sabic/ads-analytics/campaigns/as-eq-2026-prospecting"
SNAPSHOT_COUNT=$(find "$SNAPSHOT_DIR" -name "????-??-??.md" 2>/dev/null | wc -l | tr -d ' ')
if [ "$SNAPSHOT_COUNT" -lt 7 ]; then
  log "Only $SNAPSHOT_COUNT historical snapshot(s) found — need 7 for full comparisons. Running backfill..."
  bash "$(dirname "$0")/backfill_history.sh"
  log "Backfill complete. Proceeding with daily report."
else
  log "History OK ($SNAPSHOT_COUNT snapshots). Skipping backfill."
fi

# 4. Fetch yesterday's full-day data
log "Fetching Meta Ads data for $REPORT_DATE (date-preset: yesterday)..."
.venv/bin/python scripts/active_ads_report.py \
  --date-preset yesterday \
  --output-dir "reports/daily/yesterday" \
  >> "$LOG_FILE" 2>&1

DATA_FILE="$CLI_DIR/reports/daily/yesterday/active_ads_report.json"
log "Data written to $DATA_FILE"

# 5. Run Claude daily report agent
log "Running daily report agent..."
cd "$WIKI_DIR"
claude --print --allowedTools "Read,Write,Edit,Bash" -p "
Daily report task — Meta Ads — SABIC.

Report date: $REPORT_DATE
Client slug: sabic
Platform: meta
Raw data file: $DATA_FILE

## Your task

Follow CLAUDE.md and wiki/processes/daily-report.md exactly.

### Step A — Read and aggregate raw data
Read $DATA_FILE. The 'adsets' array contains ad-set-level metrics for $REPORT_DATE.
Aggregate adsets to campaign level by grouping on campaign_id:
  Summed fields:  impressions, amount_spent, link_clicks, purchases, conversion_value
  Re-derived fields (from sums, not averaged):
    link_ctr            = (link_clicks / impressions) * 100
    cost_per_link_click = amount_spent / link_clicks
    cpm                 = (amount_spent / impressions) * 1000
    cost_per_purchase   = amount_spent / purchases
    roas                = conversion_value / amount_spent
  If a denominator is zero, set the derived metric to 0.

Campaign slug mapping:
  'AS | EQ 2026 | Retention (ABO_7DC) - v2'    → as-eq-2026-retention
  'AS | EQ 2026 | Prospecting (ABO_7DC) - v2'  → as-eq-2026-prospecting
  Any future campaign: lowercase the name, replace spaces/pipes/special chars with hyphens.

### Step B — Store snapshots (STORE_DATA operation in CLAUDE.md)
For each campaign, write:
  wiki/clients/sabic/ads-analytics/campaigns/<campaign-slug>/$REPORT_DATE.md

### Step C — Run daily report process
Follow all steps in wiki/processes/daily-report.md:
  - Load historical snapshots for day-over-day and 7-day-avg comparisons
  - Evaluate red flag rules
  - Compose the report using the output template

The report MUST include for each campaign:
  1. Campaign Summary table (aggregated metrics + comparisons)
  2. Ad Set Breakdown table — one row per ad set (from the 'adsets' array in the JSON,
     filtered by campaign_id). Include ALL ad sets (ACTIVE and PAUSED). Sort by spend desc.
     Columns: Ad Set | Status | Budget/day | Spend | Impressions | Link Clicks | CTR | CPM | CPC | Purchases | Conv Value | ROAS
  3. Red Flags subsection (only if rules triggered)

### Step D — Save report
Write the completed report to:
  wiki/clients/sabic/reports/daily/$REPORT_DATE.md

### Step E — Update log
Append a concise entry to log.md (operation: daily-report).
" >> "$LOG_FILE" 2>&1

log "=== Daily report complete ==="
