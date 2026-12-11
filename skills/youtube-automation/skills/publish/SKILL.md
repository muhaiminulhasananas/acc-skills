---
name: youtube-automation-publish
description: "Use when the youtube-automation pipeline needs its publish phase — uploading an approved video to YouTube and scheduling it, through the YouTube Data API v3 with the user's own OAuth connection and a quota budget. Triggers inside the pipeline only, after phase 5 records APPROVED for the exact video and metadata. Do NOT use for a video that is not approved (unapproved videos are refused by rule), for publishing without a YouTube connection (stop at the not-connected gate instead), for re-uploading someone else's video, or for posting to Instagram, Facebook, or TikTok (use social-publishing for those)."
---

# Publish (youtube-automation phase 6)

Upload what was approved, nothing else. Output is an upload receipt or a schedule entry — never a claimed upload without one.

## Inputs

- `<run>/review.md` with decision APPROVED, plus the video hash and metadata hash it records.
- `<run>/video.mp4`, `<run>/captions.srt`, `<run>/thumbnail.png`, `<run>/metadata.json`.
- The user's publish choice for this run: publish now or schedule (date and time), privacy (private, unlisted, or public).

## Steps

1. Check the connection first: read `references/connection.md` and verify the YouTube OAuth connection exists and the `youtube.upload` scope is granted; when it does not exist, stop with status `not connected` and the exact unblock step, and never proceed.
2. Verify the approval: the video hash and metadata hash match the APPROVED record exactly; a mismatch stops the phase and returns the run to phase 5.
3. Run `scripts/quota_check.py` for the planned calls (upload 1,600 units, thumbnail set 50, captions insert 400, plus any list calls at 1 unit each) against the 10,000-unit daily budget; when the budget is gone, stop and schedule for the next day.
4. Upload the video with the approved metadata, set the thumbnail, upload the captions, and declare `containsSyntheticMedia` from `metadata.json`.
5. Apply the privacy the user chose (private by default; public or unlisted only when the user chose it at approval time) and the schedule when the user chose one.
6. Write the receipt to `<run>/receipt.md` (video ID, YouTube URL, privacy, publish time, quota spent) and record the quota spend for the day.

## Composition

- social-publishing owns the publish-approval flow (exact copy and media approved first, then verify each post went out) — this phase follows the same shape for YouTube.
- verification-before-completion owns the receipt discipline (no upload is claimed without the receipt).

## Return contract

- `receipt.md`: video ID, YouTube URL, privacy, publish or schedule time, quota spent, upload timestamp.
- `status`: `published` (receipt present), `scheduled` (receipt present with a future publish time), or `not connected` (connection gate, with the exact unblock step) — never `published` without a receipt.
- `quota`: units spent this run and units left today.

## Rules that never bend

- Never upload a video that is not APPROVED for its exact video hash and metadata hash.
- Never upload without a YouTube connection — the `not connected` gate stops the phase, and the skill never asks for a password or token in chat.
- Never publish publicly unless the user chose public at approval time; the default is private.
- Never exceed the daily quota — a run that would cross 10,000 units waits for the next day.
- Never re-upload, re-cut, or re-publish someone else's video.
- Never claim an upload happened without the receipt (video ID + URL).

## Example

Input: ShopExample video APPROVED (hashes match), user chose "schedule, 2026-11-20 18:00 Dhaka, unlisted", connection exists, quota left today 8,400. Output: `receipt.md` — video ID from the receipt, URL `https://www.youtube.com/watch?v=<video-id-from-receipt>`, unlisted, scheduled 2026-11-20 18:00, quota spent 2,050, left 6,350. A second run with no YouTube connection returns `not connected` with the unblock step ("connect your Google account: references/connection.md, step 1–4") and uploads nothing.
