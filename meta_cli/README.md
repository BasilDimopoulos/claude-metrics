# SABIC Meta Ads CLI

This workspace is configured for Meta's Ads CLI (`meta`), which is provided by the
[`meta-ads`](https://pypi.org/project/meta-ads/) Python package.

## Requirements

- Python 3.12 or later
- A Meta admin system user access token
- Access to the Meta ad account and assets you want to manage

## Install

With `uv`:

```sh
uv sync
uv run meta --help
```

With `pip`:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/meta --help
```

## Configure

Create a local `.env` file from the example:

```sh
cp .env.example .env
```

Then replace the placeholder values:

```dotenv
ACCESS_TOKEN="<ACCESS_TOKEN>"
AD_ACCOUNT_ID="<AD_ACCOUNT_ID>"
BUSINESS_ID="<BUSINESS_ID>"
```

`ACCESS_TOKEN` must be a Meta admin system user access token. Meta recommends
granting these scopes as needed:

- `business_management`
- `ads_management`
- `pages_show_list`
- `pages_read_engagement`
- `pages_manage_ads`
- `catalog_management`
- `read_insights`

## Verify

If you installed with `uv`, use:

```sh
uv run meta auth status
uv run meta ads adaccount list
uv run meta ads campaign list
uv run meta ads insights get --fields spend,impressions,ctr,cpc
uv run meta ads page list
```

If you installed with `pip`, replace `uv run meta` with `.venv/bin/meta`.

## Active Campaign Spend Report

Use the report script instead of shell loops when you need ad set budgets,
ad set performance, and the ads contributing most to spend. It keeps API usage
low by making account-level requests and joining the results locally.

```sh
.venv/bin/python scripts/active_ads_report.py
```

The script writes:

- `reports/active_adsets.csv` -- active campaign ad sets, budgets, and metrics
- `reports/top_ads_by_spend.csv` -- ad-level spend sorted high to low
- `reports/active_ads_report.json` -- full joined report data

Ad set metrics include:

- `impressions`
- `amount_spent`
- `link_clicks`
- `cost_per_link_click`
- `conversion_value`
- `link_click_through_rate`
- `purchases`
- `cost_per_purchase`
- `cpm`
- `roas`

`link_click_through_rate` uses Meta's `inline_link_click_ctr` field, not the
default all-clicks `ctr` field.

For a custom reporting window:

```sh
.venv/bin/python scripts/active_ads_report.py --since 2026-04-01 --until 2026-04-30
```

To reduce returned ad rows:

```sh
.venv/bin/python scripts/active_ads_report.py --ad-limit 25
```

## Daily and 7-Day Comparison

Use this wrapper to generate today's partial-day metrics:

```sh
scripts/run_today_report.sh
```

This writes to:

```text
reports/daily/today/active_adsets.csv
reports/daily/today/top_ads_by_spend.csv
reports/daily/today/active_ads_report.json
```

Use this wrapper to generate the past 7 days:

```sh
scripts/run_last_7d_report.sh
```

This writes to:

```text
reports/historical/last_7d/active_adsets.csv
reports/historical/last_7d/top_ads_by_spend.csv
reports/historical/last_7d/active_ads_report.json
```

The 7-day wrapper explicitly uses the seven full days before today. It sets
`--since` to 7 days ago and `--until` to yesterday, so today's partial-day data
is not included.

If you need the previous complete day instead of today's partial-day metrics,
run the underlying report command with `--date-preset yesterday`.

## Piping JSON to Claude Code

Use the JSON wrappers when another tool needs structured report data on stdout:

```sh
scripts/run_today_report_json.sh
scripts/run_last_7d_report_json.sh
```

Pipe today's metrics into Claude Code:

```sh
scripts/run_today_report_json.sh | claude
```

Pipe the 7 full days before today into Claude Code:

```sh
scripts/run_last_7d_report_json.sh | claude
```

The JSON wrappers still write the same report files under `reports/`, but stdout
contains structured JSON instead of the human-readable summary.

## Configuration Precedence

Ads CLI resolves config in this order:

1. Command-line flags, such as `--ad-account-id`
2. Shell environment variables
3. Project-level `.env`
4. User-level config in `~/.config/meta/`

You can pass the ad account per command when needed:

```sh
.venv/bin/meta ads --ad-account-id <AD_ACCOUNT_ID> campaign list
```
