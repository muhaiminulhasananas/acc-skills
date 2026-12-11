#!/usr/bin/env python3
"""Deterministic stop-hook gate: learning-log freshness + disk space.

Reads an optional JSON payload on stdin. Exit 2 blocks the stop once
(with the reason on stderr); exit 0 allows it. Standard library only.
Adapt LOG_PATHS and thresholds to your project.
"""
import json
import os
import re
import shutil
import sys
import time

LOG_PATHS = [
    "memory/growth-log",
    "memory/decisions.md",
    "memory/output-index.md",
]
COMPLEX_EDIT_THRESHOLD = 3
MAX_STALE_ALLOWED = 1
DISK_BLOCK_GB = 15
DISK_WARN_GB = 30
RATIONALISATIONS = [
    r"skip (the )?tests? for now",
    r"pre-existing bug.{0,30}(ignore|skip)",
    r"(fix|handle) (it|this) later\b",
]


def updated_today(path):
    try:
        mtime = os.path.getmtime(path)
    except OSError:
        return False
    return time.strftime("%Y-%m-%d", time.localtime(mtime)) == time.strftime("%Y-%m-%d")


def main():
    payload = {}
    try:
        raw = sys.stdin.read()
        if raw.strip():
            payload = json.loads(raw)
    except (ValueError, OSError):
        payload = {}

    # Never block twice for the same stop: avoid trapping the session.
    if payload.get("stop_hook_active"):
        return 0

    warnings = []
    transcript = str(payload.get("transcript_tail", ""))
    for pattern in RATIONALISATIONS:
        if re.search(pattern, transcript, re.IGNORECASE):
            warnings.append(f"rationalisation pattern matched: /{pattern}/")

    free_gb = shutil.disk_usage(".").free / 1e9
    if free_gb < DISK_BLOCK_GB:
        print(f"Blocked: only {free_gb:.1f} GB free (< {DISK_BLOCK_GB} GB). "
              "Free space before finishing.", file=sys.stderr)
        return 2
    if free_gb < DISK_WARN_GB:
        warnings.append(f"disk space low: {free_gb:.1f} GB free")

    edits = int(payload.get("edit_count", 0) or 0)
    existing = [p for p in LOG_PATHS if os.path.exists(p)]
    if edits >= COMPLEX_EDIT_THRESHOLD:
        if not existing:
            warnings.append("no learning logs found; cannot verify capture")
        else:
            stale = [p for p in existing if not updated_today(p)]
            if len(stale) > MAX_STALE_ALLOWED:
                print("Blocked: complex task but learning logs not updated "
                      f"today: {', '.join(stale)}", file=sys.stderr)
                return 2

    for w in warnings:
        print(f"delivery-gate warning: {w}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
