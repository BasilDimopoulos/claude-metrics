# Meta Ads CLI Methods

This file describes the safe operating methods for this workspace. It is written
for coding agents that need to inspect Meta Ads data without causing excessive
Marketing API calls.

## Environment

The project uses a local Python virtual environment:

```sh
.venv/bin/meta --help
.venv/bin/python scripts/active_ads_report.py --help
```

Credentials are loaded from `.env`. Do not print or commit `.env`.

Required variables:

```dotenv
ACCESS_TOKEN="<META_SYSTEM_USER_ACCESS_TOKEN>"
AD_ACCOUNT_ID="<META_AD_ACCOUNT_ID>"
```

Optional variable:

```dotenv
BUSINESS_ID="<META_BUSINESS_ID>"
```

## Authentication Check

Use this to confirm the CLI can see the token:

```sh
.venv/bin/meta auth status
```

What it does:

- Reads `ACCESS_TOKEN` from environment or `.env`.
- Verifies that the Ads CLI considers the session authenticated.
- Prints a masked token only.

Use this before running reporting commands.

## Current Ad Account Check

Use this to confirm which ad account is configured:

```sh
.venv/bin/meta ads adaccount current
```

What it does:

- Reads `AD_ACCOUNT_ID` from environment or `.env`.
- Prints the configured ad account ID.
- Does not fetch campaign, ad set, or ad performance data.

## List Accessible Ad Accounts

Use sparingly:

```sh
.venv/bin/meta ads adaccount list --limit 10
```

What it does:

- Lists ad accounts available to the authenticated system user.
- Useful for setup validation or finding an account ID.
- Can return more rows than expected depending on the CLI/API behavior.

Avoid calling this repeatedly.

## List Campaigns

Use this only for quick inspection:

```sh
.venv/bin/meta --output json ads campaign list --limit 100
```

What it does:

- Lists campaigns for the configured ad account.
- JSON output includes fields such as `id`, `name`, `effective_status`,
`objective`, `daily_budget`, `lifetime_budget`, and start/stop times when
available.

Important:

- The CLI `--limit` may not strictly cap all returned rows.
- Do not loop over this output and make a separate API request per campaign
unless the result set is very small.

## Avoid This Pattern

Avoid shell loops that fetch ad sets campaign by campaign:

```sh
for campaign_id in $(.venv/bin/meta --output json ads campaign list --limit 100 | jq -r '.[] | select(.effective_status == "ACTIVE") | .id'); do
  .venv/bin/meta --output json ads adset list "$campaign_id"
done
```

Why:

- It makes one API call per campaign.
- It can look like it is hanging because output is buffered.
- It can quickly trigger Meta API error `17`: user request limit reached.

## Efficient Active Campaign Report

Preferred method:

```sh
.venv/bin/python scripts/active_ads_report.py
```

What it does:

- Finds currently active campaigns only.
- Fetches ad set budget settings for those campaigns.
- Fetches ad set-level insights in one account-level request.
- Fetches ad-level insights in one account-level request, sorted by spend.
- Joins the results locally.
- Writes CSV and JSON reports.

Ad set metrics:

- `impressions` maps to Meta `impressions`.
- `amount_spent` maps to Meta `spend`.
- `link_clicks` maps to Meta `inline_link_clicks`.
- `cost_per_link_click` maps to Meta `cost_per_inline_link_click`.
- `conversion_value` is derived from purchase values in Meta `action_values`.
- `link_click_through_rate` maps to Meta `inline_link_click_ctr`.
- `purchases` is derived from purchase actions in Meta `actions`.
- `cost_per_purchase` is derived from purchase entries in Meta `cost_per_action_type`.
- `cpm` maps to Meta `cpm`.
- `roas` uses Meta purchase ROAS when present, otherwise `conversion_value / amount_spent`.

Important: `link_click_through_rate` intentionally uses link-click CTR
(`inline_link_click_ctr`), not Meta's default all-click CTR (`ctr`).

Outputs:

```text
reports/active_adsets.csv
reports/top_ads_by_spend.csv
reports/active_ads_report.json
```

Use this when the goal is:

- Get active campaigns.
- Get their ad sets.
- See ad set budgets.
- See ad set analytics/reporting.
- See which ads contribute most to spend.

## Date Windows

Default reporting window:

```sh
.venv/bin/python scripts/active_ads_report.py
```

Uses Meta's `last_30d` date preset.

Custom window:

```sh
.venv/bin/python scripts/active_ads_report.py --since 2026-04-01 --until 2026-04-30
```

Use custom windows to reduce data volume and improve API reliability.

## Today's Metrics Report

Use this wrapper to generate today's partial-day metrics:

```sh
scripts/run_today_report.sh
```

What it does:

- Uses Meta's `today` date preset.
- Writes output under `reports/daily/today/`.
- Makes it easy for another coding agent to run without remembering flags.

Expected outputs:

```text
reports/daily/today/active_adsets.csv
reports/daily/today/top_ads_by_spend.csv
reports/daily/today/active_ads_report.json
```

Important: `today` is partial-day data in the ad account timezone. Use it for
in-day pacing. Use `--date-preset yesterday` when you need a complete prior day.

## 7-Day Historical Baseline

Use this wrapper to generate the past 7 days:

```sh
scripts/run_last_7d_report.sh
```

What it does:

- Uses explicit dates from 7 days ago through yesterday.
- Writes output under `reports/historical/last_7d/`.
- Keeps the historical baseline separate from today's metrics.
- Excludes today's partial-day data.

Expected outputs:

```text
reports/historical/last_7d/active_adsets.csv
reports/historical/last_7d/top_ads_by_spend.csv
reports/historical/last_7d/active_ads_report.json
```

Use this baseline to compare daily ad set performance against the recent 7-day
trend.

## JSON Wrappers for Claude Code

Use these wrappers when piping report data into another command. They print
structured JSON to stdout and still write the CSV/JSON files under `reports/`.

Today's partial-day metrics:

```sh
scripts/run_today_report_json.sh
```

Seven full days before today:

```sh
scripts/run_last_7d_report_json.sh
```

Pipe today's metrics into Claude Code:

```sh
scripts/run_today_report_json.sh | claude
```

Pipe the 7-day comparison data into Claude Code:

```sh
scripts/run_last_7d_report_json.sh | claude
```

If Claude Code expects a prompt as well as stdin, use a shell wrapper around the
pipe according to the local Claude Code CLI syntax.

## Limiting Ad Rows

Use this when only the top spenders matter:

```sh
.venv/bin/python scripts/active_ads_report.py --ad-limit 25
```

What it does:

- Limits the number of ad-level insight rows returned.
- Keeps the ad set report intact.
- Reduces API response size.

## JSON Terminal Output

Use this when another program or agent needs structured output directly:

```sh
.venv/bin/python scripts/active_ads_report.py --format json
```

What it does:

- Prints joined report data as JSON.
- Still writes CSV/JSON files under `reports/`.

## Rate Limit Handling

Meta API rate-limit errors can appear as:

```text
Meta API error 17: User request limit reached
```

The report script handles common rate-limit codes by backing off and retrying.

If the limit persists:

- Stop running live API commands.
- Wait before retrying.
- Use a narrower date range with `--since` and `--until`.
- Lower ad-level volume with `--ad-limit`.
- Avoid campaign-by-campaign or adset-by-adset shell loops.

## Recommended Agent Workflow

For read-only reporting:

1. Run `.venv/bin/meta auth status`.
2. Run `.venv/bin/meta ads adaccount current`.
3. Run `.venv/bin/python scripts/active_ads_report.py --ad-limit 50`.
4. Read `reports/active_adsets.csv` and `reports/top_ads_by_spend.csv`.
5. Summarize findings without printing secrets.

For troubleshooting:

1. Prefer `--help` commands because they do not consume Marketing API quota.
2. Use small date windows.
3. Avoid repeated live API calls while investigating.

