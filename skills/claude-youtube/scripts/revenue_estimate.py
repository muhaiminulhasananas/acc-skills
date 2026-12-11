#!/usr/bin/env python3
"""Estimate YouTube ad revenue from monthly views and an RPM range.

Deterministic arithmetic only: no network calls, no credentials, no API.
Formula: monthly_views * RPM / 1000. Every figure it prints is labelled
[estimate] — it is a planning number, never a measured fact.

Usage:
    python3 revenue_estimate.py --views 50000 --rpm-low 2 --rpm-high 5
    python3 revenue_estimate.py --views 50000 --rpm-low 2 --rpm-high 5 --shorts-views 200000 --shorts-rpm 0.05
"""
import argparse
import json
import sys


def estimate(views: int, rpm_low: float, rpm_high: float) -> dict:
    return {
        "low": round(views * rpm_low / 1000, 2),
        "high": round(views * rpm_high / 1000, 2),
    }


def main() -> int:
    p = argparse.ArgumentParser(description="Estimate YouTube ad revenue [estimate].")
    p.add_argument("--views", type=int, required=True, help="Monthly long-form views")
    p.add_argument("--rpm-low", type=float, required=True, help="Low end of niche RPM ($ per 1K views)")
    p.add_argument("--rpm-high", type=float, required=True, help="High end of niche RPM ($ per 1K views)")
    p.add_argument("--shorts-views", type=int, default=0, help="Monthly Shorts views")
    p.add_argument("--shorts-rpm", type=float, default=0.0, help="Shorts RPM ($ per 1K views)")
    p.add_argument("--json", action="store_true", help="Print machine-readable JSON")
    args = p.parse_args()

    if args.views < 0 or args.shorts_views < 0:
        print("error: views cannot be negative", file=sys.stderr)
        return 2
    if args.rpm_low < 0 or args.rpm_high < args.rpm_low:
        print("error: RPM range is invalid (need 0 <= low <= high)", file=sys.stderr)
        return 2

    long_form = estimate(args.views, args.rpm_low, args.rpm_high)
    shorts = estimate(args.shorts_views, args.shorts_rpm, args.shorts_rpm) if args.shorts_views else {"low": 0.0, "high": 0.0}
    result = {
        "monthly_long_form_views": args.views,
        "rpm_range": [args.rpm_low, args.rpm_high],
        "long_form_revenue_usd_per_month": long_form,
        "monthly_shorts_views": args.shorts_views,
        "shorts_rpm": args.shorts_rpm,
        "shorts_revenue_usd_per_month": shorts,
        "total_revenue_usd_per_month": {
            "low": round(long_form["low"] + shorts["low"], 2),
            "high": round(long_form["high"] + shorts["high"], 2),
        },
        "label": "[estimate] — planning number from supplied views and niche RPM range, not a measured fact",
    }
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Long-form: {args.views:,} views x ${args.rpm_low}-${args.rpm_high} RPM "
              f"= ${long_form['low']:,.2f}-${long_form['high']:,.2f}/month [estimate]")
        if args.shorts_views:
            print(f"Shorts: {args.shorts_views:,} views x ${args.shorts_rpm} RPM "
                  f"= ${shorts['low']:,.2f}/month [estimate]")
        print(f"Total: ${result['total_revenue_usd_per_month']['low']:,.2f}-"
              f"${result['total_revenue_usd_per_month']['high']:,.2f}/month [estimate]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
