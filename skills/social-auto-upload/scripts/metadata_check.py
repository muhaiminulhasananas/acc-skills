#!/usr/bin/env python3
"""Validate one social-auto-upload metadata package against per-platform limits.

Usage:
    python3 metadata_check.py <platform> <metadata.json>

Exit code 0 when the package passes every checked limit; 1 with one
failure line per broken limit otherwise. Limits marked "confirm at publish"
in references/platforms.md are not checked here — the publish phase
confirms them on the platform's upload page.

Limits verified from the original project code or youtube-automation:
  youtube: title <= 100 chars, tags total <= 500 chars
  douyin:  title <= 30 chars
  weibo:   title <= 30 chars
  hupu:    title 4..40 chars
Other platforms: title/caption presence only (length confirmed at publish).
"""

import json
import sys
from pathlib import Path

# platform -> (title_min, title_max, tags_max_chars)
TITLE_LIMITS = {
    "youtube": (1, 100, 500),
    "douyin": (1, 30, None),
    "weibo": (1, 30, None),
    "hupu": (4, 40, None),
}

# Platforms this skill publishes to. Instagram and Facebook are excluded
# by rule and are refused here, never checked as valid destinations.
SUPPORTED = {
    "youtube", "tiktok", "douyin", "bilibili", "xiaohongshu",
    "kuaishou", "wechat-channels", "weibo", "hupu",
}
EXCLUDED = {"instagram", "facebook"}


def check(platform: str, package: dict) -> tuple[list[str], list[str]]:
    failures: list[str] = []
    notes: list[str] = []
    if platform in EXCLUDED:
        return [f"{platform} is excluded for this user and is never a destination"], notes
    if platform not in SUPPORTED:
        return [f"unknown platform: {platform}"], notes

    title = (package.get("title") or "").strip()
    caption = (package.get("caption") or "").strip()
    description = (package.get("description") or "").strip()
    text = title or caption or description
    if not text:
        failures.append("no title, caption, or description present")
        return failures, notes

    title_min, title_max, tags_max = TITLE_LIMITS.get(platform, (1, None, None))
    if title:
        if len(title) < title_min:
            failures.append(f"title too short: {len(title)} chars, minimum {title_min}")
        if title_max is not None and len(title) > title_max:
            failures.append(
                f"title too long: {len(title)} chars, maximum {title_max} for {platform}"
            )
    if tags_max is not None:
        tags = package.get("tags") or []
        total = sum(len(str(t)) for t in tags) + max(len(tags) - 1, 0)
        if total > tags_max:
            failures.append(f"tags too long: {total} chars, maximum {tags_max} for {platform}")
    if package.get("containsSyntheticMedia") is None:
        failures.append("containsSyntheticMedia flag missing (true or false required)")
    if not package.get("visibility"):
        notes.append("visibility missing, defaults to private (chosen at approval time)")
    return failures, notes


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print("usage: metadata_check.py <platform> <metadata.json>", file=sys.stderr)
        return 2
    platform, path = argv[1], Path(argv[2])
    if not path.exists():
        print(f"metadata file not found: {path}", file=sys.stderr)
        return 2
    try:
        package = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"invalid JSON in {path}: {exc}", file=sys.stderr)
        return 2
    failures, notes = check(platform, package)
    if failures:
        for failure in failures:
            print(f"FAIL {platform}: {failure}")
        return 1
    for note in notes:
        print(f"NOTE {platform}: {note}")
    print(f"PASS {platform}: {path.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
