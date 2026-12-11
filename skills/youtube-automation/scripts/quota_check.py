#!/usr/bin/env python3
"""Budget YouTube Data API v3 calls against the 10,000-units-per-day quota.

Usage:
    python3 quota_check.py --spent <units-already-spent-today> \
        --calls upload=1 thumbnail=1 captions=1 search=2 list=3

Costs (YouTube Data API v3, documented units):
    upload (videos.insert)        1600
    thumbnail (thumbnails.set)      50
    captions (captions.insert)     400
    search (search.list)           100
    list (videos.list etc.)          1
    update (videos.update)          50
    playlist (playlistItems.insert) 50
    comments (commentThreads.list)   1

Prints the planned spend, the remaining budget, and GO or NO-GO.
Exits 0 on GO, 1 on NO-GO (the run must wait for the next day).
"""
import argparse
import sys

DAILY_BUDGET = 10_000
COSTS = {
    "upload": 1600,
    "thumbnail": 50,
    "captions": 400,
    "search": 100,
    "list": 1,
    "update": 50,
    "playlist": 50,
    "comments": 1,
}


def parse_calls(raw):
    calls = {}
    for item in raw:
        if "=" not in item:
            raise ValueError(f"bad call spec: {item} (want name=count)")
        name, count = item.split("=", 1)
        if name not in COSTS:
            raise ValueError(f"unknown call: {name} (known: {', '.join(COSTS)})")
        calls[name] = calls.get(name, 0) + int(count)
    return calls


def main():
    parser = argparse.ArgumentParser(description="YouTube Data API quota budget check")
    parser.add_argument("--spent", type=int, default=0,
                        help="units already spent today")
    parser.add_argument("--calls", nargs="*", default=[],
                        help="planned calls as name=count")
    args = parser.parse_args()
    try:
        calls = parse_calls(args.calls)
    except ValueError as error:
        print(f"quota_check: FAIL ({error})")
        return 2
    planned = sum(COSTS[name] * count for name, count in calls.items())
    total = args.spent + planned
    remaining = DAILY_BUDGET - total
    for name in sorted(calls):
        print(f"  {name}: {calls[name]} x {COSTS[name]} = {COSTS[name] * calls[name]}")
    print(f"spent today: {args.spent}")
    print(f"planned: {planned}")
    print(f"total: {total} / {DAILY_BUDGET}")
    print(f"remaining after this run: {remaining}")
    if total > DAILY_BUDGET:
        print("quota_check: NO-GO (over daily budget — wait for the next day)")
        return 1
    print("quota_check: GO")
    return 0


if __name__ == "__main__":
    sys.exit(main())
