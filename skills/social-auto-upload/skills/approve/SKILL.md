---
name: social-auto-upload-approve
description: "Use when the social-auto-upload pipeline needs its approve phase — showing the user the exact video and the exact metadata and schedule for each platform, and recording a separate hash-bound approval per platform before anything is published. Triggers inside the pipeline only, as phase 3, after prepare and schedule wrote their files. Do NOT use for publishing an unapproved package (phase 4 refuses it by rule), for changing a package after approval (that voids the approval and returns the platform to this phase), or for a blanket approval covering every platform at once."
---

# Approve (social-auto-upload phase 3)

Approval is per platform, per run, for the exact video and the exact metadata the user saw. This phase is the gate the original never had: the original published the moment its CLI ran, with no human check anywhere in its code.

## Inputs

- `<run>/prepare.md`, `<run>/schedule.md`, and `platforms/<platform>/metadata.json` per target platform.
- The video file and its SHA-256 hash from phase 1.

## Steps

1. Present to the user, one platform at a time: the platform name, the account the video will go to when known, the video (or its thumbnail and duration when the video cannot be shown inline), the exact title, description or caption, tags or hashtags, thumbnail or cover, visibility, and the exact slot with timezone from `schedule.md`.
2. Record the user's decision per platform in `platforms/<platform>/approval.md`: decision APPROVED or NOT APPROVED, the video SHA-256 hash, the SHA-256 hash of that platform's `metadata.json`, the slot approved, and the time the user decided.
3. When the user changes any part of a package (title, caption, tags, thumbnail, visibility, slot) after seeing it, update `metadata.json` and `schedule.md`, re-run `scripts/metadata_check.py` and `scripts/schedule_check.py`, and present the changed package again. The earlier approval does not carry over.
4. When the user does not approve a platform, record NOT APPROVED with the reason when the user gave one, and that platform stops here. The remaining platforms continue.
5. Never treat silence, a missed message, or approval of a different platform as approval for this platform.

## Composition

- social-publishing owns the approval flow this phase follows: the user approves the exact copy and media, then each post is verified after it goes out. This phase applies that flow per platform instead of once for the whole run.
- youtube-automation phase 5 owns the same gate for the YouTube-only pipeline; this phase matches its record shape (decision, video hash, metadata hash) so a YouTube approval here and an approval there are interchangeable.

## Return contract

- `platforms/<platform>/approval.md` per platform: decision, video hash, metadata hash, approved slot, decision time.
- `status`: `approved` per platform (APPROVED recorded with matching hashes), or `not approved` per platform (NOT APPROVED recorded, or no decision recorded).

## Rules that never bend

- Never publish, schedule, or upload in this phase.
- Never approve a platform on the user's behalf. Approval is the user's explicit yes for that exact video and metadata.
- Never reuse an approval across platforms, across runs, or across a changed package. A changed title, caption, tag, thumbnail, visibility, or slot voids the approval for that platform.
- Never record APPROVED without the video hash and the metadata hash in the same record.
- Never present two platforms as one approval. Each platform is shown and decided separately.

## Example

Input: ShopExample video prepared for YouTube and TikTok, schedule YouTube 2026-11-20 18:00 Dhaka and TikTok 2026-11-21 18:00 Dhaka. Output: the user sees the YouTube title, full description with chapters, 8 tags, unlisted, 2026-11-20 18:00 Asia/Dhaka, and says yes — `platforms/youtube/approval.md` records APPROVED with the video hash and the YouTube metadata hash. The user then asks for a different TikTok caption; the caption is changed, re-checked, presented again, and only then approved — `platforms/tiktok/approval.md` records APPROVED with the new metadata hash. A second run where the user says nothing about TikTok leaves TikTok with no approval recorded, and phase 4 refuses it.
