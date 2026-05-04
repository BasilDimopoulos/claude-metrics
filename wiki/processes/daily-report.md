---
title: Daily Report
type: process
tags: [reporting, meta, google, daily]
created: 2026-05-02
updated: 2026-05-02
---

# Process: Daily Report

**When to run:** Once per day, covering the previous calendar day.
**Platforms involved:** Meta | Google (per client configuration)
**Output:** Markdown report with performance table, day-over-day and weekly comparisons, and a conditional red flags section.

---

## Prerequisites
- [ ] Client page loaded: [[clients/sabic/profile]] — account IDs, campaign slugs, KPIs
- [ ] Raw data file written by fetch script: `meta_cli/reports/daily/yesterday/active_ads_report.json`
- [ ] Tool: [[tools/meta-active-ads-report]]

---

## Data Source (Meta)

Raw data comes from [[tools/meta-active-ads-report]] at **ad set level**. It must be aggregated to campaign level before storing snapshots or generating the report.

### Raw file location
```
meta_cli/reports/daily/yesterday/active_ads_report.json
```

### Relevant key: `adsets[]`
Each element is one ad set. Group by `campaign_id` and aggregate:

| Operation | Fields |
|-----------|--------|
| Sum | `impressions`, `amount_spent`, `link_clicks`, `purchases`, `conversion_value` |
| Re-derive from sums | `link_ctr`, `cost_per_link_click`, `cpm`, `cost_per_purchase`, `roas` |

**Field name mapping (JSON → snapshot frontmatter):**
| JSON field | Snapshot field | Note |
|-----------|---------------|------|
| `link_click_through_rate` | `link_ctr` | ⚠️ name differs — this is `inline_link_click_ctr`, not Meta default `ctr` |
| All others | same name | `impressions`, `amount_spent`, `link_clicks`, `cost_per_link_click`, `conversion_value`, `purchases`, `cost_per_purchase`, `cpm`, `roas` |

**Campaign slug mapping (SABIC):**
| Campaign name | Slug |
|--------------|------|
| AS \| EQ 2026 \| Retention (ABO_7DC) - v2 | `as-eq-2026-retention` |
| AS \| EQ 2026 \| Prospecting (ABO_7DC) - v2 | `as-eq-2026-prospecting` |

For new campaigns: lowercase, replace spaces/pipes/special chars with hyphens.

---

## Input Format

The agent reads raw data from the file written by the fetch script (see Data Source section above). Yesterday's values and the 7-day average are derived from stored snapshot files — they are never re-provided externally.

After aggregation, the effective per-campaign input shape is:
```
report_date: YYYY-MM-DD            # date-preset yesterday = the prior calendar day
client_slug: sabic
platform: meta

per campaign:
  campaign_name: str
  campaign_slug: str
  impressions: int
  amount_spent: float
  link_clicks: int
  cost_per_link_click: float       # re-derived: amount_spent / link_clicks
  conversion_value: float
  link_ctr: float                  # re-derived: (link_clicks / impressions) * 100
  purchases: float
  cost_per_purchase: float         # re-derived: amount_spent / purchases
  cpm: float                       # re-derived: (amount_spent / impressions) * 1000
  roas: float                      # re-derived: conversion_value / amount_spent
```

> **CTR note:** `link_ctr` is always derived from `link_clicks / impressions`, sourced from Meta's `inline_link_click_ctr` field. See [[concepts/link-click-through-rate]].

---

## Calculation Logic

### Day-over-Day Change
Applies to: Cost Per Link Click, Link CTR, CPM

```
day_change_pct = (today - yesterday) / yesterday × 100
```

Positive = increase. Negative = decrease.

### Weekly Change (vs 7-day average)
Applies to: all 9 metrics

```
weekly_avg = average of the 7 days prior to report_date (D-7 through D-1, NOT including today)
weekly_change_pct = (today - weekly_avg) / weekly_avg × 100
```

Positive = increase vs average. Negative = decrease vs average.

### Display formatting
- Currency: `$X,XXX.XX`
- Percentages: `X.XX%`
- ROAS: `X.XX` (ratio, no % sign)
- Δ columns: prefix with `+` if positive, `-` if negative, e.g. `+12.4%`, `-8.1%`
- Color coding in output (use emoji indicators):
  - Improvements: 🟢 (lower cost, higher return)
  - Neutral / small change (< 10%): ⚪
  - Deterioration: 🔴 (higher cost, lower return)
  - See "Direction conventions" table in Output Template section

---

## Red Flag Rules

**Edit thresholds here.** To change a threshold, update the % value in the `Threshold` column. To disable a rule, set threshold to `—`.

| # | Metric | Triggers on | Threshold | Comparison Period |
|---|--------|-------------|-----------|-------------------|
| 1 | Cost Per Link Click | increase | 30% | overnight (vs previous day) |
| 2 | Link CTR | decrease | 30% | overnight (vs previous day) |
| 3 | CPM | increase | 30% | overnight (vs previous day) |
| 4 | ROAS | decrease | 20% | weekly (vs 7-day avg) |
| 5 | Conversion Value | decrease | 20% | weekly (vs 7-day avg) |
| 6 | Cost Per Purchase | increase | 20% | weekly (vs 7-day avg) |
| 7 | Cost Per Link Click | increase | 30% | weekly (vs 7-day avg) |
| 8 | Link CTR | decrease | 30% | weekly (vs 7-day avg) |
| 9 | CPM | increase | 30% | weekly (vs 7-day avg) |

### Evaluation Logic

For each rule:
- **"increase" triggers on:** `change_pct > threshold` → flag
- **"decrease" triggers on:** `change_pct < -(threshold)` → flag

Example:
- Rule 1: `(today.cost_per_link_click - yesterday.cost_per_link_click) / yesterday.cost_per_link_click × 100 > 30` → flag
- Rule 4: `(today.roas - weekly_avg.roas) / weekly_avg.roas × 100 < -20` → flag

If **no rules trigger**, omit the Red Flags section entirely from the report.

---

## Steps

### Step 1: Validate Input
Confirm all 10 required fields in the input are present and non-null. If any field is missing:
- Note it in the report under the affected metric as `N/A — data not provided`
- Skip red flag evaluation for that metric

### Step 2: Store Today's Data
Before any calculations, persist the incoming data as a snapshot file.

**Path:** `wiki/clients/<client-slug>/ads-analytics/campaigns/<campaign-slug>/<report_date>.md`

Follow the STORE_DATA operation in CLAUDE.md. If the campaign folder doesn't exist yet, create it first.

> This step runs even if the report generation later fails. Data must be stored before anything else.

### Step 3: Load Historical Data for Comparisons
List files in `wiki/clients/<client-slug>/ads-analytics/campaigns/<campaign-slug>/`, sort descending by filename. Read the most recent files needed:

- **Yesterday's values** (for overnight comparisons): read `<report_date - 1 day>.md` → extract `cost_per_link_click`, `link_ctr`, `cpm` from frontmatter.
- **7-day average** (for weekly comparisons): read the 7 files for D-7 through D-1. Extract all 10 metrics from frontmatter for each. Compute the mean for each metric across those 7 files.

If any historical file is missing:
- For yesterday: mark overnight comparison columns as `N/A — no prior day data` and skip overnight red flag rules.
- For 7-day avg: if fewer than 7 files exist, compute average over however many days are available and note `(X-day avg, insufficient history)` in the report.

### Step 4: Compute Day-over-Day Changes
Calculate `day_change_pct` for Cost Per Link Click, Link CTR, CPM using the formula in Calculation Logic above.

### Step 5: Compute Weekly Changes
Calculate `weekly_change_pct` for all 9 metrics using the formula in Calculation Logic above.

### Step 6: Evaluate Red Flags
Run each rule from the Red Flag Rules table in order. Collect all triggered rules. Note the actual values and computed percentage for each.

### Step 7: Compose Report
Fill in the Output Template below. Only include the Red Flags section if Step 6 produced any triggered rules.

### Step 8: Quality Checks
- [ ] Snapshot file written before report was composed (Step 2 completed)
- [ ] All 9 metrics have values in the campaign summary table (no blank cells)
- [ ] Ad set breakdown table present for every campaign, all ad sets included (ACTIVE and PAUSED)
- [ ] Ad set breakdown sorted by Spend descending
- [ ] Δ Day column populated only for the 3 overnight-comparison metrics
- [ ] CTR in ad set table is Link CTR, not all-clicks CTR
- [ ] Weekly avg sourced from snapshot files, not re-provided in input
- [ ] Red flags cite actual values, not just percentages
- [ ] If no red flags triggered for a campaign, that subsection is absent

---

## Output Template

One section per campaign. Within each campaign: campaign summary table → ad set breakdown table → red flags (if any).

```markdown
# Daily Report — [Client Name] — [YYYY-MM-DD]

_Platform: Meta · Generated: YYYY-MM-DD_

## 🚨 Red Flags
<!-- Aggregate ALL red flags from ALL campaigns here, labelled by campaign.
     Omit this section entirely if no rules triggered across any campaign. -->

- ⚠️ **[Campaign Name] — [Metric]** [increased/decreased] [X.X%] [overnight/vs weekly avg] — ([yesterday/avg]: [value] → today: [value]) · Threshold: [direction] > [threshold]%

---

## Account Summary

| | Value |
|--|-------|
| Total Spend | $X,XXX.XX |
| Total Purchases | XX |
| Blended ROAS | X.XX |

_Blended ROAS = total conversion value across all campaigns ÷ total spend._

---

## [Campaign Name]

### Campaign Summary

| Metric | Today | Yesterday | Δ Day | 7-Day Avg | Δ Week |
|--------|-------|-----------|-------|-----------|--------|
| Impressions | X,XXX | — | — | X,XXX | +X.X% 🟢/⚪/🔴 |
| Amount Spent | $X,XXX.XX | — | — | $X,XXX.XX | +X.X% 🟢/⚪/🔴 |
| Link Clicks | X,XXX | — | — | X,XXX | +X.X% 🟢/⚪/🔴 |
| Cost Per Link Click | $X.XX | $X.XX | +X.X% 🟢/⚪/🔴 | $X.XX | +X.X% 🟢/⚪/🔴 |
| Conversion Value | $X,XXX.XX | — | — | $X,XXX.XX | +X.X% 🟢/⚪/🔴 |
| Link CTR | X.XX% | X.XX% | +X.X% 🟢/⚪/🔴 | X.XX% | +X.X% 🟢/⚪/🔴 |
| Purchases | XX | — | — | XX | +X.X% 🟢/⚪/🔴 |
| Cost Per Purchase | $XX.XX | — | — | $XX.XX | +X.X% 🟢/⚪/🔴 |
| CPM | $XX.XX | $XX.XX | +X.X% 🟢/⚪/🔴 | $XX.XX | +X.X% 🟢/⚪/🔴 |
| ROAS | X.XX | — | — | X.XX | +X.X% 🟢/⚪/🔴 |

_Yesterday and Δ Day columns only populated for overnight red-flag metrics (Cost Per Link Click, Link CTR, CPM)._

### Ad Set Breakdown

| Ad Set | Status | Budget/day | Spend | Impressions | Link Clicks | CTR | CPM | CPC | Purchases | Conv Value | ROAS |
|--------|--------|-----------|-------|-------------|-------------|-----|-----|-----|-----------|------------|------|
| Ad Set Name | ACTIVE | $XX | $XX.XX | X,XXX | XXX | X.XX% | $XX.XX | $X.XX | X | $XXX.XX | X.XX |
| Ad Set Name | PAUSED | $XX | $0.00 | — | — | — | — | — | — | — | — |

Rules for this table:
- Include ALL ad sets for the campaign, including PAUSED ones (show $0 / — for paused).
- Sort by Spend descending.
- CTR = Link CTR (not all-clicks CTR).
- CPC = Cost Per Link Click.
- If Purchases = 0, show Conv Value as $0.00 and ROAS as 0.00.

---

## [Next Campaign Name]

### Campaign Summary
...

### Ad Set Breakdown
...
```

### Direction conventions for emoji
| Metric | 🟢 (good) | 🔴 (bad) |
|--------|-----------|---------|
| Impressions | increase | decrease |
| Amount Spent | (neutral — no color) | |
| Link Clicks | increase | decrease |
| Cost Per Link Click | decrease | increase |
| Conversion Value | increase | decrease |
| Link CTR | increase | decrease |
| Purchases | increase | decrease |
| Cost Per Purchase | decrease | increase |
| CPM | decrease | increase |
| ROAS | increase | decrease |

Amount Spent is neutral — always show ⚪.

---

## Multi-Platform Output Structure

When a client runs on more than one platform, the daily report uses this layout:

```markdown
# Daily Report — [Client Name] — [YYYY-MM-DD]

## Combined Summary
Aggregated totals/averages across all platforms. Same 9-metric table.
Note any metrics that cannot be meaningfully combined (e.g. ROAS — show per-platform only, not blended).

---

## Meta — [Campaign Name]
Performance Summary table (as above) for this platform + campaign.
Red Flags section if triggered (platform-scoped).

---

## Google — [Campaign Name]
Performance Summary table for this platform + campaign.
Red Flags section if triggered (platform-scoped).
```

Rules:
- One Combined Summary section always appears first.
- Each platform gets its own section. Each campaign within a platform gets its own subsection (### level).
- Red flags are evaluated and displayed per platform/campaign — not on the combined summary.
- If a client has only one platform, omit the Combined Summary and the platform header; use the single-section layout.

---

## Report Output Path

Save the completed daily report to:
```
wiki/clients/sabic/reports/daily/YYYY-MM-DD.md
```

The filename is the report date (the day being reported on, i.e. yesterday).

---

## Notes
- Weekly average always covers D-7 to D-1 (7 days), never including the current report date.
- For new clients with fewer than 7 days of history, weekly avg columns show `N/A — insufficient history` and weekly red flag rules are skipped.
- This process is triggered automatically by `meta_cli/scripts/run_daily_report.sh` via launchd at 08:00 daily. See [[processes/daily-report-setup]] for scheduler setup instructions.
