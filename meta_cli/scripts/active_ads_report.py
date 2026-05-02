#!/usr/bin/env python3
"""Efficient active campaign budget and spend report for Meta Ads."""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import time
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import requests
from dotenv import load_dotenv


GRAPH_VERSION = "v25.0"
GRAPH_BASE_URL = f"https://graph.facebook.com/{GRAPH_VERSION}"
RATE_LIMIT_ERROR_CODES = {4, 17, 32, 613, 80004}
PURCHASE_ACTION_TYPES = {
    "purchase",
    "omni_purchase",
    "offsite_conversion.fb_pixel_purchase",
    "onsite_conversion.purchase",
}


class MetaApiError(RuntimeError):
    pass


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Report budgets and spend for ad sets under currently active campaigns, "
            "plus the highest-spend ads contributing to that spend."
        )
    )
    parser.add_argument("--date-preset", default="last_30d", help="Meta date preset for insights.")
    parser.add_argument("--since", help="Start date YYYY-MM-DD. Overrides --date-preset when paired with --until.")
    parser.add_argument("--until", help="End date YYYY-MM-DD. Overrides --date-preset when paired with --since.")
    parser.add_argument("--ad-limit", type=int, default=100, help="Maximum ad-level insight rows to return.")
    parser.add_argument("--adset-limit", type=int, default=500, help="Maximum ad set insight rows to return.")
    parser.add_argument("--output-dir", default="reports", help="Directory for CSV and JSON outputs.")
    parser.add_argument("--format", choices=("summary", "json"), default="summary", help="Terminal output format.")
    return parser.parse_args()


def money(value: Any) -> float:
    if value in (None, ""):
        return 0.0
    return float(value)


def whole_number(value: Any) -> int:
    if value in (None, ""):
        return 0
    return int(float(value))


def budget_cents_to_major(value: Any) -> float | None:
    if value in (None, ""):
        return None
    return float(value) / 100


def normalize_ad_account_id(ad_account_id: str) -> str:
    return ad_account_id if ad_account_id.startswith("act_") else f"act_{ad_account_id}"


def action_metric(actions: list[dict[str, Any]] | None, action_types: set[str]) -> float:
    if not actions:
        return 0.0
    for action in actions:
        if action.get("action_type") in action_types:
            return money(action.get("value"))
    return 0.0


def roas_metric(insight: dict[str, Any], spend: float, conversion_value: float) -> float:
    roas = action_metric(insight.get("purchase_roas"), PURCHASE_ACTION_TYPES)
    if roas:
        return roas

    roas = action_metric(insight.get("website_purchase_roas"), PURCHASE_ACTION_TYPES)
    if roas:
        return roas

    return conversion_value / spend if spend else 0.0


def request_json(
    path_or_url: str,
    params: dict[str, Any] | None,
    access_token: str,
    *,
    max_retries: int = 5,
) -> dict[str, Any]:
    url = path_or_url if urlparse(path_or_url).scheme else f"{GRAPH_BASE_URL}/{path_or_url.lstrip('/')}"
    query = dict(params or {})
    query["access_token"] = access_token

    for attempt in range(max_retries + 1):
        response = requests.get(url, params=query, timeout=60)
        payload = response.json()
        if response.ok and "error" not in payload:
            return payload

        error = payload.get("error", {})
        code = error.get("code")
        if code in RATE_LIMIT_ERROR_CODES and attempt < max_retries:
            retry_after = response.headers.get("Retry-After")
            delay = int(retry_after) if retry_after and retry_after.isdigit() else min(2**attempt * 15, 180)
            print(f"Rate limited by Meta API (code {code}). Waiting {delay}s before retry...", file=sys.stderr)
            time.sleep(delay)
            continue

        message = error.get("message", response.text)
        raise MetaApiError(f"Meta API error {code}: {message}")

    raise MetaApiError("Meta API request failed after retries.")


def paginate(path: str, params: dict[str, Any], access_token: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    payload = request_json(path, params, access_token)

    while True:
        rows.extend(payload.get("data", []))
        next_url = payload.get("paging", {}).get("next")
        if not next_url:
            return rows
        payload = request_json(next_url, None, access_token)


def get_active_campaign_adsets(ad_account_id: str, access_token: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    fields = (
        "id,name,effective_status,"
        "adsets.limit(500){id,name,effective_status,daily_budget,lifetime_budget,budget_remaining}"
    )
    params = {
        "fields": fields,
        "filtering": json.dumps([{"field": "effective_status", "operator": "IN", "value": ["ACTIVE"]}]),
        "limit": 100,
    }
    campaigns = paginate(f"{ad_account_id}/campaigns", params, access_token)

    adsets: list[dict[str, Any]] = []
    for campaign in campaigns:
        for adset in campaign.get("adsets", {}).get("data", []):
            adset["campaign_id"] = campaign["id"]
            adset["campaign_name"] = campaign["name"]
            adsets.append(adset)

    return campaigns, adsets


def insights_params(
    *,
    level: str,
    fields: list[str],
    campaign_ids: list[str],
    args: argparse.Namespace,
    limit: int,
) -> dict[str, Any]:
    params: dict[str, Any] = {
        "level": level,
        "fields": ",".join(fields),
        "time_increment": "all_days",
        "filtering": json.dumps([{"field": "campaign.id", "operator": "IN", "value": campaign_ids}]),
        "sort": "spend_descending",
        "limit": limit,
    }
    if args.since and args.until:
        params["time_range"] = json.dumps({"since": args.since, "until": args.until})
    else:
        params["date_preset"] = args.date_preset
    return params


def get_insights(ad_account_id: str, access_token: str, args: argparse.Namespace, campaign_ids: list[str]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    adset_fields = [
        "campaign_id",
        "campaign_name",
        "adset_id",
        "adset_name",
        "spend",
        "impressions",
        "inline_link_clicks",
        "cost_per_inline_link_click",
        "inline_link_click_ctr",
        "cpm",
        "actions",
        "cost_per_action_type",
        "action_values",
        "purchase_roas",
        "website_purchase_roas",
    ]
    ad_fields = [
        "campaign_id",
        "campaign_name",
        "adset_id",
        "adset_name",
        "ad_id",
        "ad_name",
        "spend",
        "impressions",
        "inline_link_clicks",
        "cost_per_inline_link_click",
        "inline_link_click_ctr",
        "cpm",
        "actions",
        "cost_per_action_type",
        "action_values",
        "purchase_roas",
        "website_purchase_roas",
    ]
    adset_insights = paginate(
        f"{ad_account_id}/insights",
        insights_params(level="adset", fields=adset_fields, campaign_ids=campaign_ids, args=args, limit=args.adset_limit),
        access_token,
    )
    ad_insights = paginate(
        f"{ad_account_id}/insights",
        insights_params(level="ad", fields=ad_fields, campaign_ids=campaign_ids, args=args, limit=args.ad_limit),
        access_token,
    )
    return adset_insights, ad_insights


def merge_adset_rows(adsets: list[dict[str, Any]], adset_insights: list[dict[str, Any]]) -> list[dict[str, Any]]:
    budgets_by_id = {adset["id"]: adset for adset in adsets}
    insight_ids = {row["adset_id"] for row in adset_insights if row.get("adset_id")}
    rows: list[dict[str, Any]] = []

    for insight in adset_insights:
        budget = budgets_by_id.get(insight.get("adset_id"), {})
        spend = money(insight.get("spend"))
        purchases = action_metric(insight.get("actions"), PURCHASE_ACTION_TYPES)
        conversion_value = action_metric(insight.get("action_values"), PURCHASE_ACTION_TYPES)
        rows.append(
            {
                "campaign_id": insight.get("campaign_id") or budget.get("campaign_id"),
                "campaign_name": insight.get("campaign_name") or budget.get("campaign_name"),
                "adset_id": insight.get("adset_id") or budget.get("id"),
                "adset_name": insight.get("adset_name") or budget.get("name"),
                "adset_status": budget.get("effective_status"),
                "daily_budget": budget_cents_to_major(budget.get("daily_budget")),
                "lifetime_budget": budget_cents_to_major(budget.get("lifetime_budget")),
                "budget_remaining": budget_cents_to_major(budget.get("budget_remaining")),
                "impressions": whole_number(insight.get("impressions")),
                "amount_spent": spend,
                "link_clicks": whole_number(insight.get("inline_link_clicks")),
                "cost_per_link_click": money(insight.get("cost_per_inline_link_click")),
                "conversion_value": conversion_value,
                "link_click_through_rate": money(insight.get("inline_link_click_ctr")),
                "purchases": purchases,
                "cost_per_purchase": action_metric(insight.get("cost_per_action_type"), PURCHASE_ACTION_TYPES),
                "cpm": money(insight.get("cpm")),
                "roas": roas_metric(insight, spend, conversion_value),
            }
        )

    for adset in adsets:
        if adset["id"] not in insight_ids:
            rows.append(
                {
                    "campaign_id": adset.get("campaign_id"),
                    "campaign_name": adset.get("campaign_name"),
                    "adset_id": adset.get("id"),
                    "adset_name": adset.get("name"),
                    "adset_status": adset.get("effective_status"),
                    "daily_budget": budget_cents_to_major(adset.get("daily_budget")),
                    "lifetime_budget": budget_cents_to_major(adset.get("lifetime_budget")),
                    "budget_remaining": budget_cents_to_major(adset.get("budget_remaining")),
                    "impressions": 0,
                    "amount_spent": 0.0,
                    "link_clicks": 0,
                    "cost_per_link_click": 0.0,
                    "conversion_value": 0.0,
                    "link_click_through_rate": 0.0,
                    "purchases": 0.0,
                    "cost_per_purchase": 0.0,
                    "cpm": 0.0,
                    "roas": 0.0,
                }
            )

    return sorted(rows, key=lambda row: row["amount_spent"], reverse=True)


def normalize_ad_rows(ad_insights: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for insight in ad_insights:
        spend = money(insight.get("spend"))
        purchases = action_metric(insight.get("actions"), PURCHASE_ACTION_TYPES)
        conversion_value = action_metric(insight.get("action_values"), PURCHASE_ACTION_TYPES)
        rows.append(
            {
                "campaign_id": insight.get("campaign_id"),
                "campaign_name": insight.get("campaign_name"),
                "adset_id": insight.get("adset_id"),
                "adset_name": insight.get("adset_name"),
                "ad_id": insight.get("ad_id"),
                "ad_name": insight.get("ad_name"),
                "impressions": whole_number(insight.get("impressions")),
                "amount_spent": spend,
                "link_clicks": whole_number(insight.get("inline_link_clicks")),
                "cost_per_link_click": money(insight.get("cost_per_inline_link_click")),
                "conversion_value": conversion_value,
                "link_click_through_rate": money(insight.get("inline_link_click_ctr")),
                "purchases": purchases,
                "cost_per_purchase": action_metric(insight.get("cost_per_action_type"), PURCHASE_ACTION_TYPES),
                "cpm": money(insight.get("cpm")),
                "roas": roas_metric(insight, spend, conversion_value),
            }
        )
    return sorted(rows, key=lambda row: row["amount_spent"], reverse=True)


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def print_summary(adset_rows: list[dict[str, Any]], ad_rows: list[dict[str, Any]], output_dir: Path) -> None:
    total_spend = sum(row["amount_spent"] for row in adset_rows)
    print(f"Active campaign ad sets: {len(adset_rows)}")
    print(f"Total spend in report window: {total_spend:.2f}")
    print()
    print("Top ad sets by spend:")
    for row in adset_rows[:10]:
        budget = row["daily_budget"] if row["daily_budget"] is not None else row["lifetime_budget"]
        budget_label = "daily" if row["daily_budget"] is not None else "lifetime"
        print(
            f"- {row['amount_spent']:.2f} spend | {row['purchases']} purchases | "
            f"ROAS {row['roas']:.2f} | {budget_label} budget {budget} | {row['adset_name']}"
        )

    print()
    print("Top ads by spend:")
    for row in ad_rows[:10]:
        print(f"- {row['amount_spent']:.2f} spend | {row.get('ad_name')} | ad set: {row.get('adset_name')}")

    print()
    print(f"Wrote {output_dir / 'active_adsets.csv'}")
    print(f"Wrote {output_dir / 'top_ads_by_spend.csv'}")
    print(f"Wrote {output_dir / 'active_ads_report.json'}")


def main() -> int:
    args = parse_args()
    load_dotenv()

    access_token = os.environ.get("ACCESS_TOKEN")
    ad_account_id = os.environ.get("AD_ACCOUNT_ID")
    if not access_token or not ad_account_id:
        print("Missing ACCESS_TOKEN or AD_ACCOUNT_ID in environment/.env", file=sys.stderr)
        return 2

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    ad_account_id = normalize_ad_account_id(ad_account_id)

    campaigns, adsets = get_active_campaign_adsets(ad_account_id, access_token)
    campaign_ids = [campaign["id"] for campaign in campaigns]
    if not campaign_ids:
        print("No active campaigns found.")
        return 0

    adset_insights, ad_insights = get_insights(ad_account_id, access_token, args, campaign_ids)
    adset_rows = merge_adset_rows(adsets, adset_insights)
    ad_rows = normalize_ad_rows(ad_insights)

    write_csv(output_dir / "active_adsets.csv", adset_rows)
    write_csv(output_dir / "top_ads_by_spend.csv", ad_rows)
    (output_dir / "active_ads_report.json").write_text(
        json.dumps(
            {
                "active_campaigns": campaigns,
                "adsets": adset_rows,
                "top_ads_by_spend": ad_rows,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    if args.format == "json":
        print(json.dumps({"adsets": adset_rows, "top_ads_by_spend": ad_rows}, indent=2))
    else:
        print_summary(adset_rows, ad_rows, output_dir)

    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except MetaApiError as error:
        print(error, file=sys.stderr)
        raise SystemExit(1)
