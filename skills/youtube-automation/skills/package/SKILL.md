---
name: youtube-automation-package
description: "Use when the youtube-automation pipeline needs its package phase — turning a finished video into its public face: thumbnail, title, description, tags, chapters, and an SEO score. Triggers inside the pipeline only, after phase 3 hands over a real MP4. Do NOT use for a standalone poster or flyer (use canvas-design), for a brand system (use brand-guidelines), for writing a blog post (use content-research-writer), or for packaging a simulated video (simulated videos never reach this phase)."
---

# Package (youtube-automation phase 4)

Turn a video into its public face. Output is a thumbnail plus a metadata package — never a title the video cannot keep.

## Inputs

- `<run>/video.mp4`, `<run>/script.md`, `<run>/claims.md` from phases 2–3.
- Channel brand (colours, fonts, thumbnail style) from the channel profile.
- Primary keyword and target audience.

## Steps

1. Design the thumbnail with canvas-design in the channel style (1280×720, readable at small size, brand colours), then verify it against a rendered image.
2. Write the title (≤100 characters) naming the exact payoff of the video, in the video language.
3. Write the description (≤5000 characters): hook, what the viewer learns, timestamps from the script sections, real links only.
4. Write the tags (≤30 tags, ≤500 characters total) from the primary keyword, topic variants, and content type.
5. Write the chapters from the script sections with their timestamps.
6. Validate the package with `scripts/metadata_check.py` and write it to `<run>/metadata.json` with an SEO score and the check result.

## Composition

- canvas-design owns the thumbnail (design philosophy first, rendered-image proof before calling it ready).
- brand-guidelines owns the brand sheet the thumbnail must follow.
- content-research-writer owns description structure and citation discipline.

## Return contract

- `thumbnail.png`: 1280×720, verified against a render, brand-consistent.
- `metadata.json`: title, description, tags, hashtags (≤15), chapters, categoryId, language, `containsSyntheticMedia` (true when narration or visuals are AI-generated), SEO score out of 100.
- `metadata_check`: PASS from `scripts/metadata_check.py` (title, description, and tag limits; no control characters); a FAIL names the exact field and stops the phase.

## Rules that never bend

- Never write clickbait: no "YOU WON'T BELIEVE", no "The Truth About X (Shocking Results)", no "Secret", "Ultimate", or "Shocking" unless the video proves the word.
- Never put a placeholder link in the description (`[Related Video 1]`, `[Your Channel URL]`, `[Tool 1]`) — a link is real or it is absent.
- Never write a title, description, or tag that the video does not deliver.
- Never claim background music, a source, or a sponsor the video does not have.
- Never package a simulated video.

## Example

Input: ShopExample 6-minute video, keyword "10 minute delivery example-city", brand green/white. Output: `thumbnail.png` (1280×720, green, "10 মিনিটে ডেলিভারি?" readable at 120 px), `metadata.json` — title "ধানমন্ডিতে ১০ মিনিটে ডেলিভারি — আসল খরচ কত?" (58 chars), description with 4 timestamps and real links only, 12 tags (186 chars), chapters from the 4 sections, categoryId 22, `containsSyntheticMedia: true`, SEO score 87, `metadata_check: PASS`.
