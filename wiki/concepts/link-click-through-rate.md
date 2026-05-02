---
title: Link Click-Through Rate (Link CTR)
type: concept
tags: [metric, meta, ctr]
created: 2026-05-02
updated: 2026-05-02
---

# Link Click-Through Rate (Link CTR)

## Definition
The percentage of impressions that resulted in a click on an outbound link in the ad. This is distinct from Meta's default "CTR (All)" which counts all click types.

## Formula
```
Link CTR = Link Clicks / Impressions × 100
```

## Platform Notes
| Platform | Field Name | Notes |
|----------|-----------|-------|
| Meta | `ctr` with action type `link_click` | Must explicitly request this breakdown; default `ctr` field returns All Clicks CTR |
| Google | `ctr` | Google's default CTR is already clicks-on-ad / impressions, functionally equivalent |

## Why This Matters
Meta's default CTR includes reactions, comments, profile clicks, page likes, and other non-link interactions. This inflates the number relative to what actually matters for direct response campaigns: people clicking through to the landing page. Always use Link CTR in reports to avoid misleading comparisons.

## Benchmarks
Industry average Link CTR on Meta: ~0.9%–2.0% depending on industry and placement. Higher than 2% is generally strong for cold audiences.

## How It's Used in Reports
- [[processes/daily-report]] — reported as "Link CTR"; overnight and weekly red flag rules apply

## Related Concepts
- [[concepts/cpm]] — CPM and CTR are inversely related in cost-per-click calculations
- [[concepts/cost-per-link-click]] — derived from Link CTR: CPC = CPM / (CTR × 10)
