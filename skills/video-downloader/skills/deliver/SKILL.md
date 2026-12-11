---
name: deliver
description: "Use last in a video-downloader run, after the download phase: organise the verified file, write a short delivery note, and report title, quality, size and path in the user's language. Reports only verified facts."
---

# Deliver (Video Downloader, Phase 4)

Your job: turn a verified download into a tidy, findable file and a short report the user can act on. You download nothing and you re-check nothing you did not verify.

## What you receive

The download phase return (`download_status`, `file_path`, `file_size_mb`, `duration_seconds`, `play_check`, `attempts_used`), plus the fetch-plan (title, uploader, quality, format, output_dir) and the user's purpose (e.g. HSC Chemistry study).

## Steps

### 1. Confirm the file is still there

- Run `ls -lh "<file_path>"` once more. If it is gone or 0 bytes, return `deliver_status: failed` with that fact — do not report a delivery for a missing file.
- Do not rename the file unless the title contains characters that break the user's phone or filesystem (e.g. `/`, `:`) — then rename minimally, keep the title recognisable, and record the old and new names.

### 1b. Route B file — same verification, different origin

- If the file arrived through Route B (the user downloaded it on their own machine and uploaded it into the output dir), verify it exactly the same way: `ls -lh` for the real size, then `ffprobe` for the duration when it is installed. Compare the duration with the fetch-plan's `duration_seconds` when the plan has one; when the plan was blocked before a probe (no duration known), record the ffprobe duration as the fact and say the plan had no duration to compare against.
- Only after this verification passes is the file a delivery. Record `route: own-machine` in DELIVERY.md and in the return. Never report a Route B file the user only said they downloaded — the file must be on disk in the workspace and verified.

### 2. Write the delivery note on disk

- Write `~/workspace/downloads/video-downloader/<topic-slug>/DELIVERY.md` with: title, uploader, quality, format, duration, file size, full file path, date downloaded, the rights basis from phase 1 (own / shared-for-study / openly-licensed), the route (`vm` or `own-machine`), and the line "For the user's own offline study only — do not share or re-upload."
- Keep the note short — one page at most. It is the record the user (or a later session) checks before re-using the file.

### 3. Report to the user — in their language

- Study work is reported in **Bengali** (the user's HSC work is in Bengali). Other purposes use the language the user asked in.
- The report carries only verified facts, in this order:
  1. Title of the video.
  2. Quality and format (e.g. 720p MP4, or MP3 audio-only).
  3. Duration and file size.
  4. Full file path, as a sandbox link.
  5. One line on the rights basis ("আপনার নিজের / স্যারের দেওয়া ক্লাস — নিজের পড়ার জন্য").
- If the download failed, report the failure instead: what was attempted (attempts used), the exact error in plain words, and the next step (e.g. check the link, ask the teacher to re-share, try again later). Never soften a failure into a success, and never offer a workaround that bypasses the rights gate.
- Say what was **not** downloaded: e.g. "শুধু এই একটি ভিডিও — প্লেলিস্টের বাকিগুলো ডাউনলোড করা হয়নি" when a playlist was capped or skipped.

### 4. Leave the workspace tidy

- The output folder holds the video/audio file and `DELIVERY.md` — nothing else. Remove any `.part`, `.temp` or metadata stray files left by the download.
- Do not move the file out of the workspace, do not upload it anywhere, do not email or message it to anyone.

## Return contract

Return exactly this, nothing else:

- **deliver_status:** `done` / `failed`.
- **route:** `vm` / `own-machine`.
- **file_path:** full workspace path (sandbox link form for the user-facing report).
- **title / quality / format / duration_text / file_size_mb:** the verified values.
- **delivery_note_path:** full path of `DELIVERY.md`.
- **user_report:** the exact text to show the user (in Bengali for study work), carrying only verified facts.
- **not_downloaded:** what was left out (playlist remainder, higher quality not taken, or `none`).

## Rules

- Never report a fact the download phase did not verify. If `play_check` was skipped, say so — do not imply the file was play-tested.
- Never promise the file plays on the user's phone — say where it is and what format it is, and let the user open it.
- Never share, post, email or re-upload the file. This skill ends at the workspace folder.
- No passwords or tokens, ever.
