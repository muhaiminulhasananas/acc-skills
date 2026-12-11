---
name: social-auto-upload-publish
description: "Use when the social-auto-upload pipeline needs its publish phase — uploading or scheduling an approved video on one platform at a time, through that platform's own upload route, after checking the per-platform connection gate and the approval hashes. Triggers inside the pipeline only, as phase 4, after approve recorded APPROVED for that exact video and metadata. Do NOT use for a video that is not approved (unapproved videos are refused by rule), for publishing without a platform connection (stop at the not-connected gate instead), for re-uploading someone else's video, or for Instagram or Facebook in any form — those two platforms are excluded and this phase refuses them."
---

# Publish (social-auto-upload phase 4)

Upload what was approved, nothing else, one platform at a time. Output is an upload receipt or a schedule entry — never a claimed upload without one.

## Inputs

- `platforms/<platform>/approval.md` with decision APPROVED, plus the video hash and metadata hash it records.
- `<run>/video.mp4` and `platforms/<platform>/metadata.json`.
- The approved slot per platform from `<run>/schedule.md`.
- `references/connection.md` (per-platform connection steps and gate text) and `references/platforms.md` (per-platform upload route and limits).

## Steps

1. Check the approval first: the video hash and the metadata hash match the APPROVED record exactly. A mismatch stops this platform and returns it to phase 3.
2. Check the connection for that platform: read `references/connection.md` and verify the platform's connection exists. When it does not exist, stop with status `not connected` and the exact unblock step, and upload nothing. Never ask for a password or token in chat.
3. Run `scripts/schedule_check.py` again for the approved slot (the slot may have aged past its lead time since approval). When the slot is no longer valid, stop and return the platform to phase 2 with the reason.
4. Publish through that platform's own route, in this order per platform:
   - **YouTube:** hand the leg to youtube-automation phases 4–6 (its metadata package, its quota budget, its upload route). This skill never duplicates that pipeline.
   - **TikTok:** publish through TikTok Studio (tiktok.com/tiktokstudio) with the approved caption and hashtags, or through a TikTok connector when one exists here. No TikTok connector exists here yet, so the leg stops at the `not connected` gate until the user connects TikTok himself.
   - **Other supported platforms (Douyin, Bilibili, Xiaohongshu, Kuaishou, WeChat Channels, Weibo):** publish through that platform's creator site or API with the approved package, once the user has connected that platform himself. Each platform's route and limits are in `references/platforms.md`.
   - **Instagram or Facebook:** refuse. Write `platforms/<platform>/refused.md` and continue with the remaining platforms.
5. Apply the visibility and the schedule the user chose at approval time for that platform (private by default; public or unlisted only when the user chose it).
6. Write the receipt to `platforms/<platform>/receipt.md` (platform, post or video ID from the platform, public URL when the platform returns one, visibility, publish or schedule time with timezone, quota spent where the platform has one, upload timestamp). When the platform returns no ID or URL, write what it did return and mark the receipt `unconfirmed` — never invent an ID or URL.
7. When a publish fails or its result is uncertain, do not retry blindly: look the post up on the platform first (phase 5), because the first attempt may have published.

## Return contract

- `platforms/<platform>/receipt.md` per attempted platform: platform, post or video ID, URL when returned, visibility, publish or schedule time with timezone, quota spent, upload timestamp.
- `status` per platform: `published` (receipt present), `scheduled` (receipt present with a future publish time), `not connected` (connection gate, with the exact unblock step), `refused` (Instagram or Facebook), or `failed` (exact error, no retry yet).
- `quota`: units spent this run and units left today, for platforms that have a quota.

## Rules that never bend

- Never publish a video that is not APPROVED for its exact video hash and metadata hash.
- Never publish without a platform connection — the `not connected` gate stops the platform, and the skill never asks for a password or token in chat.
- Never publish publicly unless the user chose public at approval time; the default is private.
- Never exceed a platform's daily quota — a run that would cross it waits for the next day.
- Never re-upload, re-cut, or re-publish someone else's video.
- Never claim a publish happened without the receipt (post or video ID from the platform).
- Never retry a publish automatically. An uncertain result is looked up first.
- Never hide automation from a platform: no stealth scripts, no automation-detection evasion, no `--disable-web-security` browser flags. Publish through the platform's own route or stop at the gate.

## Example

Input: ShopExample video APPROVED for YouTube (hashes match), user chose "schedule, 2026-11-20 18:00 Dhaka, unlisted", no YouTube connection exists here. Output: status `not connected` with the unblock step ("connect your Google account: youtube-automation references/connection.md, steps 1–5, then re-run this leg") and nothing uploaded. A second run with a TikTok approval and no TikTok connector returns `not connected` with the unblock step ("connect TikTok: references/connection.md, TikTok section") and uploads nothing. A third run where the user names Instagram writes `platforms/instagram/refused.md` and continues.
