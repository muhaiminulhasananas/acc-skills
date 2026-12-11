---
name: social-auto-upload-verify
description: "Use when the social-auto-upload pipeline needs its verify phase — reading back each platform's post after publishing, confirming each receipt, and writing the per-platform run report that separates live posts from scheduled posts, failed posts, and platforms that stopped at the not-connected gate. Triggers inside the pipeline only, as phase 5, after publish wrote a receipt or a not-connected stop per platform. Do NOT use for publishing (use social-auto-upload-publish), for approving a package (use social-auto-upload-approve), or for analytics or performance review of a post that is already verified (use social-content-performance when the user asks how a post did)."
---

# Verify (social-auto-upload phase 5)

An accepted upload is not a published post. Read each post back, confirm the receipt, and report each platform separately.

## Inputs

- `platforms/<platform>/receipt.md` per attempted platform, and the `not connected` / `refused` / `failed` status per platform that stopped.
- The platform's own post page or creator dashboard for each platform that returned a receipt.

## Steps

1. For each platform with a receipt, read the post back on that platform: open the URL from the receipt (or the platform's creator dashboard when no public URL was returned) and confirm the post exists, the title or caption matches the approved metadata, the video plays, and the visibility and schedule time match the approval.
2. When the read-back matches, mark the receipt `confirmed` in `platforms/<platform>/receipt.md` and record the confirmation time.
3. When the read-back does not match (wrong title, wrong visibility, video missing, schedule time moved), mark the receipt `mismatch`, write the exact difference, and return that platform to phase 4 with the difference — never edit the post silently and never re-publish it without fresh approval.
4. When a publish result was uncertain and no receipt exists, look the post up on the platform first: when the post is found, write the receipt from what the platform shows; when it is not found, mark the platform `failed` with the exact error and do not retry until the user says so.
5. Write the run report to `<run>/report.md`: one row per platform with platform, status (`live`, `scheduled`, `not connected`, `refused`, `failed`, `not approved`), the public link when live, the scheduled time with timezone when scheduled, the exact unblock step when not connected, and the exact reason when failed or refused. Report a draft, a scheduled post, and a live post as different states.
6. Record the quota actually spent per platform in the report, from the receipts.

## Return contract

- `platforms/<platform>/receipt.md` updated per platform: `confirmed`, `mismatch` (with the exact difference), or `unconfirmed` (with what the platform returned).
- `<run>/report.md`: one row per platform with status, link or scheduled time, unblock step or reason, and quota spent.
- `status`: `complete` (every platform has a final status: live, scheduled, not connected, refused, failed, or not approved — none left uncertain).

## Rules that never bend

- Never claim a post is live without reading it back on the platform.
- Never retry a publish automatically. An uncertain result is looked up first, because the first attempt may have published.
- Never report a scheduled post as live, and never report a draft as scheduled.
- Never merge platforms into one status. Each platform gets its own row, its own receipt, and its own link or reason.
- Never invent a link, a view count, or a quota number. A number in the report comes from a receipt or from the platform's own page.

## Example

Input: ShopExample run where YouTube stopped at `not connected`, TikTok stopped at `not connected`, and Instagram was refused. Output: `report.md` — YouTube `not connected` with the exact unblock step, TikTok `not connected` with the exact unblock step, Instagram `refused` with the exclusion reason, quota spent 0, status `complete` with nothing published. A second run where YouTube returns a receipt: the post is read back on YouTube, the title and unlisted visibility match the approval, the receipt is marked `confirmed`, and `report.md` lists YouTube `scheduled` with the link and the time 2026-11-20 18:00 Asia/Dhaka.
