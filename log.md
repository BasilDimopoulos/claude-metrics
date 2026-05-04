# Log

_Append-only operation log. Newest entries at the top._

---

## [2026-05-04] daily-report | SABIC — Meta — 2026-05-02 & 2026-05-03 (backfill)

Backfilled two missing daily reports from raw JSON files in `meta_cli/reports/historical/backfill/`. Wrote 4 snapshot files (2 campaigns × 2 dates). Wrote 2 daily reports.

**2026-05-02:** Prospecting: 17,190 impr, $366.47 spend, 278 clicks, 3 purchases, $671 conv value, ROAS 1.83 — no red flags (ROAS +37.1% vs avg). Retention: 241 impr, $6.17 spend, 0 purchases, ROAS 0.00 — 2 red flags (ROAS and Conv Value both -100% vs 7-day avg; zero-purchase day vs avg inflated by attribution spikes 04-27/04-28). Account blended ROAS: 1.80.

**2026-05-03:** Prospecting: 14,624 impr, $326.72 spend, 275 clicks, 2 purchases, $360 conv value, ROAS 1.10 — 2 red flags (ROAS -27.0% and CPP +30.5% vs 7-day avg). Retention: 446 impr, $10.47 spend, 4 purchases, $176 conv value, ROAS 16.81 — 1 red flag (CPP +94.3% vs avg; avg is very low at $1.35 due to attribution-spike days). Account blended ROAS: 1.59.

---

## [2026-05-02] daily-report | SABIC — Meta — 2026-05-01 (re-run with ad set breakdown)

Re-ran 2026-05-01 daily report (task-triggered). Snapshots verified against active_ads_report.json — data matches corrected values (prospecting: 19,690 impr / $383.95; retention: 399 impr / $9.69); no new correction needed. Report updated to add Ad Set Breakdown tables for both campaigns (previously missing). 6-day historical data (2026-04-25–2026-04-30) used for comparisons.

Prospecting: 1 red flag — ROAS -21.7% vs 6-day avg (1.38→1.08). CPLC +16.1% overnight and CTR -21.1% overnight both below 30% threshold. CPP -37.6% weekly (positive: lower cost per purchase). Conv Value +15.0% weekly. Ad set leaders: SignatureJourney $202.09 / ROAS 2.06 (only ad set with conversions today).

Retention: 3 red flags — (1) CPLC +44.8% overnight ($1.34→$1.94); (2) ROAS -100% vs avg 9.23; (3) Conv Value -100% vs avg $101.50. Avg inflated by attribution-window spikes 04-27/04-28. CTR overnight -29.8% (just below 30% threshold). Report saved to wiki/clients/sabic/reports/daily/2026-05-01.md.

---

## [2026-05-02] daily-report | SABIC — Meta — 2026-05-01 (re-run with 6-day history)

Re-ran 2026-05-01 daily report after 6-day backfill (2026-04-25 – 2026-04-30) made comparisons available. Appended correction to `as-eq-2026-prospecting/2026-05-01.md` (impressions 19688→19690, amount_spent $383.92→$383.95 — minor delta from Meta API data between runs). Retention snapshot unchanged.

Prospecting: 19,690 impr, $383.95 spend, 280 clicks, 4 purchases, $416 conv value, ROAS 1.08. Red flag: ROAS -21.7% vs 6-day avg of 1.38 (avg elevated by 04-26 anomaly). CTR 1.42% down -21.1% overnight but below 30% threshold. CPP $95.99 vs avg $153.86 (-37.6% — positive).

Retention: 399 impr, $9.69 spend, 0 purchases, ROAS 0.00. Red flags: (1) CPLC +44.8% overnight ($1.34→$1.94); (2) ROAS -100% vs avg 9.23 (avg inflated by attribution-window days 04-27/04-28); (3) Conv Value -100% vs avg $101.50 (same cause). Report saved to `wiki/clients/sabic/reports/daily/2026-05-01.md` (replaced initial no-comparison version).

---

## [2026-05-02] backfill | SABIC — Meta — 2026-04-25 to 2026-05-01

Backfilled 7 days of raw snapshots for SABIC Meta Ads from `meta_cli/reports/historical/backfill/`. Wrote 12 new snapshot files (2 campaigns × 6 dates: 2026-04-25 through 2026-04-30); 2026-05-01 already existed and was left unchanged. Campaigns: `as-eq-2026-prospecting` (4 ad sets, TeacherPromo always PAUSED) and `as-eq-2026-retention` (1 ad set). Aggregated from `adsets` array in each JSON. Notable: 2026-04-30 Retention shows 4 purchases with $0 conversion value — flagged in a Notes section of that file as likely delayed revenue attribution.

---

## [2026-05-01] daily-report | SABIC — Meta — 2026-05-01

First daily report run for SABIC. Aggregated 5 ad sets across 2 campaigns from `meta_cli/reports/daily/yesterday/active_ads_report.json`. Wrote snapshots: `as-eq-2026-prospecting/2026-05-01.md` (19,688 impr, $383.92 spend, 4 purchases, $416 conv value, ROAS 1.08) and `as-eq-2026-retention/2026-05-01.md` (399 impr, $9.69 spend, 0 purchases). No day-over-day or weekly comparisons available (first data day — no prior snapshots). No red flags evaluated. Report saved to `wiki/clients/sabic/reports/daily/2026-05-01.md`.

## [2026-05-02] add-client | SABIC onboarded + full Meta pipeline wired up

Created wiki/clients/sabic/profile.md and folder structure (ads-analytics/campaigns/as-eq-2026-retention/, as-eq-2026-prospecting/, reports/daily/). Created meta_cli/scripts/run_daily_report.sh: fetches yesterday's data via active_ads_report.py, passes to Claude agent with aggregation instructions and full process prompt. Created meta_cli/launchd/com.sabic.daily-report.plist: runs at 08:00 daily, logs to meta_cli/logs/. Created wiki/tools/meta-active-ads-report.md with full parameter docs, field mapping, and campaign aggregation formula. Updated wiki/processes/daily-report.md with actual data source, field mapping, and report output path. Created wiki/processes/daily-report-setup.md with launchd install/uninstall/debug instructions.

## [2026-05-02] update | Historical data storage — client folder structure

Restructured clients/ from flat files to per-client directories: clients/<slug>/profile.md + ads-analytics/campaigns/<campaign-slug>/YYYY-MM-DD.md. Added snapshot file format (frontmatter-first, 10 required fields, -1 sentinel for missing data). Added STORE_DATA operation to CLAUDE.md. Updated daily report process: input now provides only today's metrics; yesterday and 7-day avg are derived from stored snapshot files. Store step (Step 2) runs before all calculations. Updated agent traversal guide and lint checks.

## [2026-05-02] add-process | Weekly Report (stub)

Created wiki/processes/weekly-report.md. Date range locked: previous full Mon–Sun, never including current day. Multi-platform output structure defined: Combined Summary first, then per-platform sections (## level) with per-campaign subsections (### level), red flags scoped per campaign. Metrics and red flag rules marked as stubs pending user confirmation. Updated daily-report.md with full multi-platform output structure (same convention).

## [2026-05-02] add-process | Daily Report

Created wiki/processes/daily-report.md. Defines 9 reported metrics (Impressions, Amount Spent, Link Clicks, Cost Per Link Click, Conversion Value, Link CTR, Purchases, Cost Per Purchase, CPM, ROAS). Comparisons: day-over-day for Cost Per Link Click / Link CTR / CPM; weekly (7-day avg) for all 9. Red flag table: 9 rules, 3 overnight (30% threshold) and 6 weekly (20–30% thresholds). CTR explicitly defined as Link CTR throughout. Created wiki/concepts/link-click-through-rate.md to document Meta's Link CTR vs All-Clicks CTR distinction.

## [2026-05-02] init | Domain set — Autonomous Marketing Agent wiki restructured

Defined domain: autonomous marketing agent for Meta and Google Ads analytics, reporting, and ad generation. Replaced generic folder structure with domain-specific layout: clients/, tools/, processes/, concepts/. Created tools/registry.md as agent fast-lookup layer. Created _template.md files for all four page types. Updated CLAUDE.md with full domain-specific schema including ADD_CLIENT, ADD_TOOL, ADD_PROCESS, UPDATE, QUERY, LINT operations and agent traversal guide.

## [2026-05-02] init | Wiki initialized

Created CLAUDE.md schema, index.md, log.md, overview.md. Established base folder structure.
