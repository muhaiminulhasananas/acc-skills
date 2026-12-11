#!/usr/bin/env python3
"""Validate a youtube-automation metadata package against YouTube limits.

Usage:
    python3 metadata_check.py <metadata.json>

Reads the metadata JSON written by the package phase and checks every
YouTube limit. Prints one line per check and exits 0 when all pass,
1 when any fails. A FAIL names the exact field — never a vague failure.
"""
import json
import sys

LIMITS = {
    "title_max": 100,
    "description_max": 5000,
    "tags_max_count": 30,
    "tags_max_chars": 500,
    "hashtags_max": 15,
}


def check(metadata):
    failures = []
    title = metadata.get("title", "")
    description = metadata.get("description", "")
    tags = metadata.get("tags", [])
    hashtags = metadata.get("hashtags", [])
    category = metadata.get("categoryId", "")
    language = metadata.get("language", "")

    if not title:
        failures.append("title: missing")
    elif len(title) > LIMITS["title_max"]:
        failures.append(f"title: {len(title)} chars, limit {LIMITS['title_max']}")
    if len(description) > LIMITS["description_max"]:
        failures.append(f"description: {len(description)} chars, limit {LIMITS['description_max']}")
    if len(tags) > LIMITS["tags_max_count"]:
        failures.append(f"tags: {len(tags)} tags, limit {LIMITS['tags_max_count']}")
    total_tag_chars = sum(len(t) for t in tags)
    if total_tag_chars > LIMITS["tags_max_chars"]:
        failures.append(f"tags: {total_tag_chars} chars total, limit {LIMITS['tags_max_chars']}")
    if len(hashtags) > LIMITS["hashtags_max"]:
        failures.append(f"hashtags: {len(hashtags)}, limit {LIMITS['hashtags_max']}")
    if not str(category).isdigit():
        failures.append(f"categoryId: '{category}' is not numeric")
    if not language:
        failures.append("language: missing")
    for field in ("title", "description"):
        value = metadata.get(field, "")
        if any(ord(c) < 32 and c not in "\n\t" for c in value):
            failures.append(f"{field}: contains control characters")
    return failures


def main():
    if len(sys.argv) != 2:
        print("usage: metadata_check.py <metadata.json>")
        return 2
    with open(sys.argv[1], encoding="utf-8") as f:
        metadata = json.load(f)
    failures = check(metadata)
    if failures:
        for failure in failures:
            print(f"FAIL {failure}")
        print(f"metadata_check: FAIL ({len(failures)} failing check(s))")
        return 1
    print("metadata_check: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
