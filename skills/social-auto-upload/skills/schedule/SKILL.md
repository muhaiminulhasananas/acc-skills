---
name: social-auto-upload-schedule
description: "Use when the social-auto-upload pipeline needs its schedule phase — building the per-platform schedule plan for one prepared video, with each platform's minimum lead time, maximum scheduling window, cadence, and quota checked before anything is approved or published. Triggers inside the pipeline only, as phase 2, after prepare wrote the per-platform metadata packages. Do NOT use for approving the plan (use social-auto-upload-approve), for publishing (use social-auto-upload-publish), or for a recurring posting calendar with no video attached to it."
---

# Schedule (social-auto-upload phase 2)

One video, one plan, one slot per platform. The plan is a proposal until phase 3 approves it — this phase schedules nothing.

## Inputs

- `<run>/prepare.md` and `platforms/<platform>/metadata.json` per target platform.
- The user's timing choice for this run: publish now, or a date and time per platform (Asia/Dhaka unless the user says otherwise).
- `references/platforms.md` (per-platform lead times and scheduling windows) and `references/connection.md` (per-platform quota notes).

## Steps

1. Read the user's timing choice. When the user gave no time, propose one slot per platform: stagger platforms by at least one day so a failure on one platform cannot be confused with another, and place each slot in the audience's active hours.
2. Check every slot with `scripts/schedule_check.py`: the slot is later than now plus that platform's minimum lead time (2 hours where the platform states no longer lead), inside that platform's maximum scheduling window, and in a valid timezone with the timezone written next to the time.
3. Check the quota budget for every platform that has one (YouTube: 10,000 units per day, upload 1,600 — see youtube-automation `references/connection.md`). A slot whose platform budget is gone moves to the next day with budget left; the move is written into the plan, never applied silently.
4. Write the plan to `<run>/schedule.md`: one row per platform with platform, slot (date, time, timezone), publish-now or scheduled, visibility, quota cost where the platform has one, and the check result per slot.
5. When a slot fails a check and cannot be moved inside the user's timing choice, mark that platform `unschedulable` in the plan with the exact reason, and continue with the remaining platforms.

## Return contract

- `schedule.md`: one row per platform (platform, slot with timezone, publish-now or scheduled, visibility, quota cost, check result).
- `status`: `planned` (every slot passes) or `partial` (one or more platforms marked `unschedulable`, with the exact reason per platform).

## Rules that never bend

- Never schedule or publish in this phase. The plan is a proposal for phase 3.
- Never place two platforms in the same slot. Stagger by at least one day unless the user asked for the same day and approved it.
- Never write a time without its timezone.
- Never move a slot to another day without writing the move into the plan.
- Never promise a platform's scheduling window the skill has not verified — a window marked "confirm at publish" is confirmed in phase 4 on the platform's upload page.

## Example

Input: ShopExample video prepared for YouTube and TikTok, user choice "YouTube 2026-11-20 18:00 Dhaka, TikTok 2026-11-21 18:00 Dhaka". Output: `schedule.md` — YouTube 2026-11-20 18:00 Asia/Dhaka, scheduled, unlisted, quota cost 1,600 units, check passed; TikTok 2026-11-21 18:00 Asia/Dhaka, scheduled, private, check passed. A second run where the user asks for a YouTube slot 30 minutes from now fails the 2-hour minimum lead and is marked `unschedulable` with that reason, while the TikTok slot stays planned.
