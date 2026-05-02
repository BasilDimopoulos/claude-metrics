---
title: SABIC
type: client
tags: [meta]
created: 2026-05-02
updated: 2026-05-02
status: active
---

# SABIC

## Business Overview
_To be filled in. Update this section with SABIC's industry, product/service, and key differentiators._

## Marketing Objectives
- **Primary:** _TBD_
- **Secondary:** _TBD_
- **Current focus:** _TBD_

## Target Audience
- Demographics: _TBD_
- Psychographics / interests: _TBD_
- Custom audiences / lookalikes in use: Retention_180DayPurchases (retargeting), Broad prospecting

## Platform Accounts
| Platform | Account ID | Account Name |
|----------|-----------|--------------|
| Meta     | see `.env` | SABIC Meta Ads |

_Account ID is stored in `meta_cli/.env` — do not print or commit._

## Active Campaigns
| Campaign Name | Campaign Slug | Platform | Objective | Daily Budget | Status |
|--------------|--------------|----------|-----------|--------------|--------|
| AS \| EQ 2026 \| Retention (ABO_7DC) - v2 | `as-eq-2026-retention` | Meta | Retention | $10 | ACTIVE |
| AS \| EQ 2026 \| Prospecting (ABO_7DC) - v2 | `as-eq-2026-prospecting` | Meta | Prospecting | $245 (combined ad sets) | ACTIVE |

_Daily budgets are set at the ad set level. Campaign totals derived from `active_ads_report.json`._

## Active Ad Sets (Prospecting campaign)
| Ad Set Name | Slug | Daily Budget | Status |
|------------|------|--------------|--------|
| SignatureJourney_Broad_Prospecting | — | $130 | ACTIVE |
| Bathhouse_Broad_Prospecting | — | $100 | ACTIVE |
| MothersDay_Broad_Prospecting | — | $75 | ACTIVE |
| TeacherPromo_SignatureJourney_Broad_Prospecting | — | $40 | PAUSED |

## KPIs & Benchmarks
| Metric | Target | Current Baseline |
|--------|--------|-----------------|
| ROAS   | _TBD_  | _See snapshots_ |
| Link CTR | _TBD_ | _See snapshots_ |
| CPA    | _TBD_  | _See snapshots_ |
| CPM    | _TBD_  | _See snapshots_ |

_Update targets once baseline is established from historical snapshots._

## Reporting
- **Cadence:** Daily
- **Format:** Daily report (wiki/processes/daily-report.md)
- **Recipients:** _TBD_
- **Due by:** Generated automatically at 08:00 daily via launchd

## Data Pipeline
- **Fetch script:** `meta_cli/scripts/run_daily_report.sh`
- **Scheduler:** `meta_cli/launchd/com.sabic.daily-report.plist` (see setup instructions in wiki/processes/daily-report-setup.md)
- **Raw data:** `meta_cli/reports/daily/yesterday/active_ads_report.json`
- **Snapshots:** `wiki/clients/sabic/ads-analytics/campaigns/<campaign-slug>/YYYY-MM-DD.md`
- **Reports:** `wiki/clients/sabic/reports/daily/YYYY-MM-DD.md`

## Creative Guidelines
- Brand voice: _TBD_
- Do: _TBD_
- Don't: _TBD_

## Notes & History
- [2026-05-02] Client onboarded. Profile created from meta_cli data. KPI targets and business context pending.
