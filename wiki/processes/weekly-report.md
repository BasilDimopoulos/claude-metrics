---
title: Weekly Report
type: process
tags: [reporting, meta, google, weekly]
created: 2026-05-02
updated: 2026-05-02
status: stub
---

# Process: Weekly Report

**When to run:** Once per week. Report covers the **previous full Monday–Sunday**, never including the current day.
**Platforms involved:** Meta | Google (per client configuration)
**Output:** Markdown report with weekly performance table, week-over-week comparisons, campaign-level breakdowns, and a conditional red flags section.

> **Date range rule:** If today is Monday 2026-05-04, the report covers Mon 2026-04-27 → Sun 2026-05-03.
> If today is Wednesday 2026-05-06, the report still covers Mon 2026-04-27 → Sun 2026-05-03 (previous full week, not the current incomplete week).
> Always use the most recently completed Mon–Sun window.

---

## Prerequisites
- [ ] Client page loaded: [[clients/client-slug]]
- [ ] Input data provided (see Input Format below)
- [ ] Tools required: _(populate when tools are documented)_

---

## Date Range Calculation

```
report_week_start = most recent Monday before today (exclusive of today)
report_week_end   = report_week_start + 6 days (Sunday)

prev_week_start   = report_week_start - 7 days
prev_week_end     = report_week_end - 7 days
```

Example (today = 2026-05-06, Wednesday):
```
report_week_start = 2026-04-27 (Monday)
report_week_end   = 2026-05-03 (Sunday)
prev_week_start   = 2026-04-20
prev_week_end     = 2026-04-26
```

---

## Input Format

> ⚠️ **STUB — metrics to be defined.** The fields below are placeholders based on the daily report metric set. Confirm with user before implementing.

```
client_name: str
report_week_start: YYYY-MM-DD      # Monday of the reporting week
report_week_end: YYYY-MM-DD        # Sunday of the reporting week

this_week:
  # TBD — same 9 metrics as daily report, aggregated over Mon–Sun?
  # Confirm: are totals used (impressions, spend, clicks, purchases, conversion_value)
  # or averages (CTR, CPC, CPM, ROAS, cost_per_purchase)?

prev_week:
  # TBD — same fields as this_week, for the prior Mon–Sun

# Campaign-level breakdown:
campaigns:
  - campaign_name: str
    platform: meta | google
    this_week: { ... }
    prev_week: { ... }
```

---

## Calculation Logic

### Week-over-Week Change
```
wow_change_pct = (this_week - prev_week) / prev_week × 100
```

Positive = increase. Negative = decrease.

---

## Red Flag Rules

> ⚠️ **STUB — to be confirmed.** Placeholder rules shown. Confirm whether the weekly report has its own red flag set or inherits from the daily report's weekly rules.

| # | Metric | Triggers on | Threshold | Comparison Period |
|---|--------|-------------|-----------|-------------------|
| TBD | | | | |

---

## Multi-Platform Output Structure

Same convention as [[processes/daily-report]]:

```markdown
# Weekly Report — [Client Name] — [Mon YYYY-MM-DD] to [Sun YYYY-MM-DD]

## Combined Summary
Aggregated totals/averages across all platforms.

---

## Meta

### [Campaign Name]
Week-over-week performance table.
Red Flags (if triggered).

### [Campaign Name 2]
...

---

## Google

### [Campaign Name]
...
```

Rules:
- Combined Summary always first.
- Platform sections (## level), campaign subsections (### level).
- Red flags scoped per platform/campaign, not on combined summary.
- Single-platform clients: omit Combined Summary and platform header.

---

## Steps

> ⚠️ **STUB — to be completed once metrics and red flag rules are confirmed.**

### Step 1: Determine Date Range
Compute `report_week_start`, `report_week_end`, `prev_week_start`, `prev_week_end` using the formula above.

### Step 2: Validate Input
Confirm all required fields present and non-null.

### Step 3: Compute Week-over-Week Changes
_(metrics TBD)_

### Step 4: Evaluate Red Flags
_(rules TBD)_

### Step 5: Compose Report
Fill campaign-level sections first, then roll up into Combined Summary.

### Step 6: Quality Checks
- [ ] Date range is a complete Mon–Sun window
- [ ] Current day is NOT included in the reporting window
- [ ] All campaign sections present for all active campaigns on client page
- [ ] Combined Summary totals reconcile with sum of campaign sections

---

## Notes
- Aggregation method per metric needs confirmation: totals vs averages (see Input Format stub above).
- The daily report's "weekly avg" comparison (D-7 to D-1) is a rolling 7-day average — distinct from this report, which uses full calendar weeks.
