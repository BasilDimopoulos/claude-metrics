---
title: Process Name
type: process
tags: [reporting, meta, google]
created: YYYY-MM-DD
updated: YYYY-MM-DD
---

# Process: Process Name

**When to run:**
**Platforms involved:** Meta | Google | Both
**Output:**

## Prerequisites
- [ ] Client page: [[clients/client-slug]]
- [ ] Tools required: [[tools/tool-name]]
- [ ] Data window:

## Steps

### Step 1: [Action]
**Tool:** [[tools/tool-slug]]
**Input:** `client.meta_account_id`, date range from prerequisites
**Output:** What is returned.

> If error or empty: fallback behavior.

### Step 2: [Action]
**Tool:** [[tools/tool-slug]]
**Input:**
**Output:**

### Step N: Compose Output
Format: markdown | JSON | table
Expected sections:

## Quality Checks
- [ ] All KPI fields present (no nulls)
- [ ] Date range matches requested window
- [ ] Spend totals reconcile across sources

## Output Template
```
# [Client Name] — [Report Type] — [Date Range]

## Summary
...

## Performance by Campaign
...

## Recommendations
...
```

## Notes
Client-specific overrides, platform quirks.
