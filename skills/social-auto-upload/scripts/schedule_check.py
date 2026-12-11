#!/usr/bin/env python3
"""Validate one social-auto-upload schedule slot against platform rules.

Usage:
    python3 schedule_check.py <platform> <YYYY-MM-DDTHH:MM> <timezone>
    python3 schedule_check.py <platform> now   (publish-now check)

Exit code 0 when the slot passes; 1 with one failure line per broken rule.
Rules: minimum lead time 2 hours from now (from the original project's
uploader/base_video.py); TikTok rounds minutes to 5-minute steps (from the
original uploader/tk_uploader/main.py); maximum scheduling windows are
confirmed at publish and are not checked here.
"""

import sys
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

MIN_LEAD = timedelta(hours=2)

# Platforms this skill publishes to. Instagram and Facebook are excluded
# by rule and are refused here, never scheduled.
SUPPORTED = {
    "youtube", "tiktok", "douyin", "bilibili", "xiaohongshu",
    "kuaishou", "wechat-channels", "weibo", "hupu",
}
EXCLUDED = {"instagram", "facebook"}


def check(platform: str, slot_text: str, tz_name: str) -> tuple[list[str], str | None]:
    """Return (failures, note). note holds the TikTok rounding notice."""
    failures: list[str] = []
    note = None
    if platform in EXCLUDED:
        return [f"{platform} is excluded for this user and is never a destination"], None
    if platform not in SUPPORTED:
        return [f"unknown platform: {platform}"], None
    try:
        tz = ZoneInfo(tz_name)
    except Exception:
        return [f"unknown timezone: {tz_name}"], None
    now = datetime.now(tz)
    if slot_text == "now":
        return [], None
    try:
        slot = datetime.strptime(slot_text, "%Y-%m-%dT%H:%M").replace(tzinfo=tz)
    except ValueError:
        return [f"bad slot format: {slot_text} (want YYYY-MM-DDTHH:MM)"], None
    if slot <= now:
        failures.append(f"slot {slot_text} {tz_name} is in the past")
        return failures, note
    if slot <= now + MIN_LEAD:
        failures.append(
            f"slot {slot_text} {tz_name} is inside the 2-hour minimum lead time"
        )
    if platform == "tiktok" and slot.minute % 5 != 0:
        rounded = slot.replace(minute=(slot.minute // 5) * 5)
        note = (
            f"TikTok rounds schedule minutes to 5-minute steps: "
            f"{slot_text} becomes {rounded.strftime('%Y-%m-%dT%H:%M')}"
        )
    return failures, note


def main(argv: list[str]) -> int:
    if len(argv) not in (3, 4):
        print("usage: schedule_check.py <platform> <YYYY-MM-DDTHH:MM|now> [timezone]",
              file=sys.stderr)
        return 2
    platform, slot_text = argv[1], argv[2]
    tz_name = argv[3] if len(argv) == 4 else "Asia/Dhaka"
    failures, note = check(platform, slot_text, tz_name)
    if failures:
        for failure in failures:
            print(f"FAIL {platform}: {failure}")
        return 1
    if note:
        print(f"NOTE {platform}: {note}")
    print(f"PASS {platform}: slot {slot_text} {tz_name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
