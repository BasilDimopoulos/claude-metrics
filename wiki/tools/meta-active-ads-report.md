---
title: meta_active_ads_report
type: tool
platform: meta
tags: [analytics, reporting]
created: 2026-05-02
updated: 2026-05-02
status: active
---

# meta_active_ads_report

**Platform:** Meta
**Category:** analytics / reporting
**One-line purpose:** Fetches active campaign ad set metrics from Meta Ads API and writes CSV + JSON reports.

## Invocation

```bash
# Standard (last 30 days, summary output)
cd meta_cli && .venv/bin/python scripts/active_ads_report.py

# Yesterday's full-day data (use for daily report)
cd meta_cli && .venv/bin/python scripts/active_ads_report.py \
  --date-preset yesterday \
  --output-dir reports/daily/yesterday

# Custom date range
cd meta_cli && .venv/bin/python scripts/active_ads_report.py \
  --since 2026-04-01 --until 2026-04-30 \
  --output-dir reports/custom

# JSON to stdout (pipe to Claude)
cd meta_cli && .venv/bin/python scripts/active_ads_report.py \
  --date-preset yesterday \
  --output-dir reports/daily/yesterday \
  --format json
```

## Wrapper Scripts
| Script | Preset | Output dir |
|--------|--------|------------|
| `scripts/run_today_report.sh` | `today` (partial day) | `reports/daily/today/` |
| `scripts/run_today_report_json.sh` | `today` (partial day, JSON stdout) | `reports/daily/today/` |
| `scripts/run_last_7d_report.sh` | D-7 to D-1 | `reports/historical/last_7d/` |
| `scripts/run_last_7d_report_json.sh` | D-7 to D-1 (JSON stdout) | `reports/historical/last_7d/` |
| `scripts/run_daily_report.sh` | `yesterday` + Claude agent | `reports/daily/yesterday/` |

## Parameters
| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `--date-preset` | str | no | `last_30d` | Meta date preset. Common values: `today`, `yesterday`, `last_7d`, `last_30d` |
| `--since` | YYYY-MM-DD | no | — | Start date. Overrides `--date-preset` when paired with `--until` |
| `--until` | YYYY-MM-DD | no | — | End date. Overrides `--date-preset` when paired with `--since` |
| `--ad-limit` | int | no | 100 | Max ad-level insight rows returned |
| `--adset-limit` | int | no | 500 | Max ad set insight rows returned |
| `--output-dir` | str | no | `reports` | Directory for CSV and JSON outputs |
| `--format` | `summary`\|`json` | no | `summary` | `json` prints structured JSON to stdout; both modes write files |

## Output Files
All three files are always written to `--output-dir`:

| File | Contents |
|------|----------|
| `active_adsets.csv` | Ad set level: budgets + all metrics, sorted by spend descending |
| `top_ads_by_spend.csv` | Ad level: spend sorted descending |
| `active_ads_report.json` | Full joined report: `active_campaigns`, `adsets`, `top_ads_by_spend` |

## JSON Output Structure

```json
{
  "active_campaigns": [
    { "id": "...", "name": "...", "effective_status": "ACTIVE", "adsets": { ... } }
  ],
  "adsets": [
    {
      "campaign_id": "str",
      "campaign_name": "str",
      "adset_id": "str",
      "adset_name": "str",
      "adset_status": "ACTIVE | PAUSED",
      "daily_budget": 130.0,
      "impressions": 43186,
      "amount_spent": 995.19,
      "link_clicks": 876,
      "cost_per_link_click": 1.136,
      "conversion_value": 1376.0,
      "link_click_through_rate": 2.028,
      "purchases": 11.0,
      "cost_per_purchase": 90.47,
      "cpm": 23.04,
      "roas": 1.38
    }
  ],
  "top_ads_by_spend": [ { ... } ]
}
```

## Field Mapping to Wiki Snapshot Schema

| JSON field (`adsets[]`) | Wiki snapshot frontmatter field | Notes |
|------------------------|--------------------------------|-------|
| `impressions` | `impressions` | |
| `amount_spent` | `amount_spent` | |
| `link_clicks` | `link_clicks` | |
| `cost_per_link_click` | `cost_per_link_click` | |
| `conversion_value` | `conversion_value` | |
| `link_click_through_rate` | `link_ctr` | ⚠️ field name differs — always use `inline_link_click_ctr`, not Meta default `ctr` |
| `purchases` | `purchases` | |
| `cost_per_purchase` | `cost_per_purchase` | |
| `cpm` | `cpm` | |
| `roas` | `roas` | Uses purchase ROAS from Meta when present; falls back to conversion_value / amount_spent |

## Campaign Aggregation (ad set → campaign level)

The API returns ad-set level data. Aggregate to campaign level before storing wiki snapshots:

```
Group adsets by campaign_id. For each group:
  impressions        = sum(impressions)
  amount_spent       = sum(amount_spent)
  link_clicks        = sum(link_clicks)
  purchases          = sum(purchases)
  conversion_value   = sum(conversion_value)

  # Re-derive from sums — do NOT average the per-adset ratios
  link_ctr            = (link_clicks / impressions) * 100  if impressions > 0 else 0
  cost_per_link_click = amount_spent / link_clicks          if link_clicks > 0 else 0
  cpm                 = (amount_spent / impressions) * 1000 if impressions > 0 else 0
  cost_per_purchase   = amount_spent / purchases            if purchases > 0 else 0
  roas                = conversion_value / amount_spent     if amount_spent > 0 else 0
```

## Campaign Slug Mapping (SABIC)

| Campaign name | Slug |
|--------------|------|
| AS \| EQ 2026 \| Retention (ABO_7DC) - v2 | `as-eq-2026-retention` |
| AS \| EQ 2026 \| Prospecting (ABO_7DC) - v2 | `as-eq-2026-prospecting` |

For new campaigns: lowercase, replace spaces / pipes / special chars with hyphens, strip leading/trailing hyphens.

## Authentication
Reads `ACCESS_TOKEN` and `AD_ACCOUNT_ID` from `meta_cli/.env`. Run `.venv/bin/meta auth status` to verify before reporting.

## When to Use
- Use `--date-preset yesterday` for the daily report snapshot (complete prior day).
- Use `--date-preset today` for intra-day pacing checks only — data is partial.
- Use `--since / --until` for custom windows (backfills, weekly/monthly reports).
- Do NOT call this in a loop per campaign — it makes a single account-level API request and joins locally.

## Rate Limits
Meta API error `17` = user request limit reached. Script retries with exponential backoff (15s → 30s → 60s → 120s → 180s max). If limit persists: wait, narrow the date range, or reduce `--ad-limit`.

## Related Tools
- [[tools/registry]] — full tool index
