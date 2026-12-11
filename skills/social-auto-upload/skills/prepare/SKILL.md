---
name: social-auto-upload-prepare
description: "Use when the social-auto-upload pipeline needs its prepare phase — validating a finished video file and adapting one metadata package per target platform from the source metadata, with each package checked against that platform's limits. Triggers inside the pipeline only, as phase 1, before any schedule or approval. Do NOT use for making a video (use youtube-automation phases 1-3), for approving a package (use social-auto-upload-approve), for publishing (use social-auto-upload-publish), or for Instagram or Facebook in any form — those two platforms are excluded and this phase refuses them."
---

# Prepare (social-auto-upload phase 1)

Validate the video once, then adapt it per platform. One video in, one metadata package per platform out. Nothing here publishes anything.

## Inputs

- The finished video file (`video.mp4`, or the path the user gave), plus its source metadata when it exists (for example the `metadata.json` from a youtube-automation run: title, description, tags, hashtags, chapters, `containsSyntheticMedia`).
- The target platforms the user named for this run (YouTube, TikTok, and any other supported platform from `references/platforms.md`).
- The run folder: `~/workspace/youtube-automation-build/social-auto-upload/runs/<slug>-<YYYY-MM-DD>/`.

## Steps

1. Copy the video into the run folder when it is not already there, and record its SHA-256 hash, duration, resolution, and file size in the run record.
2. Validate the video with `ffprobe`: the file exists, the container is a supported format (mp4, mov, webm, mkv), the video stream decodes, and the duration is greater than zero. A file that fails any of these stops the run with the exact failure.
3. Read the per-platform limits from `references/platforms.md` for every target platform. When a limit is marked "confirm at publish", write it into the package as unverified and flag it for phase 4 to confirm on the platform's upload page — never invent a limit.
4. Write one metadata package per platform at `platforms/<platform>/metadata.json`: title, description or caption, tags or hashtags, thumbnail or cover when the platform takes one, visibility (private by default), language, and `containsSyntheticMedia` copied from the source metadata. Adapt, never copy blindly: shorten the title to the platform's limit, cut the description to a caption where the platform takes a caption, and drop tags the platform does not take.
5. Run `scripts/metadata_check.py` on every package. A package that fails a limit is fixed in this phase and re-checked; a package that cannot be fixed inside the limits (for example a title that loses its meaning when cut to the limit) is flagged for the user, and that platform waits for the user's decision.
6. Refuse any target platform that is Instagram or Facebook: write `platforms/<platform>/refused.md` naming the exclusion, and continue with the remaining platforms.

## Composition

- youtube-automation owns the source video and its YouTube metadata package: the YouTube package here reuses its `metadata.json` unchanged, and this phase never rewrites it.
- The metadata limits in `references/platforms.md` come from the original project's code (Douyin title ≤30 chars, YouTube title ≤100 chars, Weibo title ≤30 chars, Hupu title 4–40 chars) or are marked "confirm at publish".

## Return contract

- `platforms/<platform>/metadata.json` per target platform, each passing `scripts/metadata_check.py`.
- `platforms/<platform>/refused.md` for any excluded platform the user named.
- `prepare.md`: video hash, duration, resolution, size, the list of packages written, and any package flagged for the user.
- `status`: `ready` (every package passes) or `blocked` (a package cannot be fixed inside the limits, with the exact blocker).

## Rules that never bend

- Never publish, schedule, or upload in this phase.
- Never route to Instagram or Facebook, and never suggest connecting them.
- Never invent a platform limit. A limit that is not verified is written as unverified and confirmed at publish time.
- Never change the video file. Adaptation touches metadata only.
- Never copy the same metadata to every platform unchanged — each platform gets its own package, cut to its own limits.

## Example

Input: ShopExample video `video.mp4` (43.8 s, 1280×720, SHA-256 recorded) with source `metadata.json` (Bengali title, full description with chapters, 8 tags, `containsSyntheticMedia: true`), targets YouTube and TikTok. Output: `platforms/youtube/metadata.json` (source package reused unchanged) and `platforms/tiktok/metadata.json` (caption cut from the description, hashtags `#shop-example #dhaka`, visibility private, `containsSyntheticMedia: true`), both passing `scripts/metadata_check.py`. `prepare.md` records the video hash and both packages. A second run that also names Instagram writes `platforms/instagram/refused.md` and continues with YouTube and TikTok.
