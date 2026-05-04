#!/usr/bin/env python3
"""Read today's active_ads_report.json and write an intraday wiki page."""

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo


def fmt_money(v):
    return f"${float(v):,.2f}" if v else "$0.00"


def fmt_pct(v):
    return f"{float(v):.2f}%" if v else "0.00%"


def fmt_roas(v):
    return f"{float(v):.2f}" if v else "0.00"


def fmt_int(v):
    return f"{int(float(v)):,}" if v else "0"


def main():
    cli_dir = Path(__file__).resolve().parent.parent
    wiki_dir = cli_dir.parent
    data_file = cli_dir / "reports" / "daily" / "today" / "active_ads_report.json"
    out_file = wiki_dir / "wiki" / "clients" / "sabic" / "reports" / "today.md"

    if not data_file.exists():
        print(f"No data file found at {data_file}", file=sys.stderr)
        sys.exit(1)

    data = json.loads(data_file.read_text())
    adsets = data.get("adsets", [])
    top_ads = data.get("top_ads_by_spend", [])

    tz = ZoneInfo("Australia/Melbourne")
    now = datetime.now(tz)
    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%H:%M AEST")

    # Account-level totals
    total_spend = sum(r["amount_spent"] for r in adsets)
    total_purchases = sum(r["purchases"] for r in adsets)
    total_conv_value = sum(r["conversion_value"] for r in adsets)
    blended_roas = total_conv_value / total_spend if total_spend else 0.0

    # Group adsets by campaign
    campaigns: dict[str, list] = {}
    for row in adsets:
        cname = row.get("campaign_name", "Unknown")
        campaigns.setdefault(cname, []).append(row)

    # Top ad per adset (for context)
    top_ad_by_adset: dict[str, str] = {}
    for ad in top_ads:
        adset_id = ad.get("adset_id")
        if adset_id and adset_id not in top_ad_by_adset:
            top_ad_by_adset[adset_id] = ad.get("ad_name", "—")

    lines = [
        f"---",
        f"title: Today — SABIC Intraday",
        f"type: intraday",
        f"date: {date_str}",
        f"updated: {now.strftime('%Y-%m-%d %H:%M')}",
        f"---",
        f"",
        f"# Intraday — SABIC — {date_str}",
        f"",
        f"_Partial day · Last updated: {time_str} · Data resets at midnight in the ad account timezone._",
        f"",
        f"---",
        f"",
        f"## Account Summary",
        f"",
        f"| | Value |",
        f"|--|-------|",
        f"| Total Spend | {fmt_money(total_spend)} |",
        f"| Total Purchases | {fmt_int(total_purchases)} |",
        f"| Blended ROAS | {fmt_roas(blended_roas)} |",
        f"",
        f"---",
        f"",
    ]

    for campaign_name, rows in campaigns.items():
        rows_sorted = sorted(rows, key=lambda r: r["amount_spent"], reverse=True)
        lines += [
            f"## {campaign_name}",
            f"",
            f"| Ad Set | Status | Budget/day | Spend | Impressions | Link Clicks | CTR | CPM | CPC | Purchases | Conv Value | ROAS | Top Ad |",
            f"|--------|--------|-----------|-------|-------------|-------------|-----|-----|-----|-----------|------------|------|--------|",
        ]
        for r in rows_sorted:
            budget = fmt_money(r.get("daily_budget") or 0)
            top_ad = top_ad_by_adset.get(r.get("adset_id", ""), "—")
            # Truncate long ad names
            if len(top_ad) > 40:
                top_ad = top_ad[:37] + "..."
            status = r.get("adset_status", "—")
            spend = r["amount_spent"]
            row = (
                f"| {r['adset_name']} "
                f"| {status} "
                f"| {budget} "
                f"| {fmt_money(spend)} "
                f"| {fmt_int(r['impressions'])} "
                f"| {fmt_int(r['link_clicks'])} "
                f"| {fmt_pct(r['link_click_through_rate'])} "
                f"| {fmt_money(r['cpm'])} "
                f"| {fmt_money(r['cost_per_link_click'])} "
                f"| {fmt_int(r['purchases'])} "
                f"| {fmt_money(r['conversion_value'])} "
                f"| {fmt_roas(r['roas'])} "
                f"| {top_ad} |"
            )
            lines.append(row)
        lines.append("")
        lines.append("---")
        lines.append("")

    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_text("\n".join(lines), encoding="utf-8")
    print(f"Written to {out_file}")


if __name__ == "__main__":
    main()
