---
name: download
description: "Use after fetch-plan returns ready in a video-downloader run: run the planned yt-dlp command into the workspace folder, at most 3 attempts, then verify the file exists, matches the expected size, and plays. Reports only what was actually downloaded."
---

# Download (Video Downloader, Phase 3)

Your job: run the exact command from the fetch-plan — and prove the file is really there and playable. You change nothing in the plan.

## What you receive

The fetch-plan return with `plan_status: ready`, including the exact `yt-dlp` command, `output_dir`, `estimated_size_mb`, `duration_seconds` and `title`. If the plan is not `ready`, stop and return the plan's status unchanged — do not download.

## Steps

### 1. Run the planned command — exactly as written

- Run the command from the plan verbatim via `muse.exec`. Do not add flags, change the quality, or switch the output folder — except the player-client flag on attempts 2–3 (see step 2). (Equivalent alternative: `python3 scripts/download_video.py "<URL>" -q <quality> -f <format> -o "<output_dir>" --confirm-rights` — same plan, same caps, same verification, ladder included; use one route or the other, never both.)
- Full command shape (as built by fetch-plan):

```bash
yt-dlp -f "<format_string>" --merge-output-format <format> \
  -o "<output_dir>/%(title)s.%(ext)s" --no-playlist "<URL>"
```

- Audio-only shape:

```bash
yt-dlp -x --audio-format mp3 --audio-quality 0 \
  -o "<output_dir>/%(title)s.%(ext)s" --no-playlist "<URL>"
```

- If the plan is a playlist (`playlist-max-10`), the command carries `--flat-playlist` handling from the plan and `--max-downloads 10`; never remove that cap.

### 2. Retry budget — max 3 attempts, then stop

- **YouTube player-client ladder.** Attempt 1 runs the planned command as written (default client). Attempt 2 runs the same command with `--extractor-args "youtube:player_client=android"` added. Attempt 3 runs it with `player_client=ios`. Each attempt is a different client, not the same command three times. (Equivalent alternative: `python3 scripts/download_video.py "<URL>" -q <quality> -f <format> -o "<output_dir>" --confirm-rights` — the script runs this ladder itself; use one route or the other, never both.)
- Wait ~30 seconds before attempt 2 and ~60 seconds before attempt 3.
- Attempt 3 fails: STOP. Return `download_status: failed` with the exact error text from the last attempt and `next_step: route-b`. Never retry a fourth time, never switch to another downloader, another URL, or a reworded request to get the same video.
- A failure that is clearly permanent (video removed, private, "not available", format not found) stops after attempt 1 — retrying a removed video is wasted work; say so and return `failed` with the reason.

### 3. Verify — a download is not done until it is checked

Run all three checks; all must pass:

1. **File exists:** `ls -lh "<output_dir>"` — name the exact file, with its size in MB.
2. **Size plausible:** compare the real size with `estimated_size_mb` from the plan. It must be within roughly half to twice the estimate, or the estimate was `unknown` (then record the real size and say the estimate was unknown). A 0-byte file, or a file under 1% of the estimate, is a failure — delete the partial file and report `failed`.
3. **Plays:** if `ffprobe` is installed, run `ffprobe -v error -show_entries format=duration,size -of default=noprint_wrappers=1 "<file>"` and compare the duration with `duration_seconds` from the plan (within ~5 seconds, or note the difference). If `ffprobe` is not installed, record `play_check: skipped (ffprobe not installed)` and rely on checks 1 and 2 — never claim a play check you did not run.

- Clean up on failure: remove any `.part` or partial file left in the output dir so the next run does not mistake it for a download.

## Return contract

Return exactly this, nothing else:

- **download_status:** `done` / `failed`.
- **file_path:** full workspace path of the downloaded file, or `none`.
- **file_size_mb:** real size from `ls`, or `none`.
- **duration_seconds:** from `ffprobe` if run, otherwise `not-checked`.
- **play_check:** `passed` / `failed` / `skipped (ffprobe not installed)`.
- **attempts_used:** 1–3.
- **error:** exact error text on failure, otherwise `none`.
- **next_step:** on failure after 3 attempts, `route-b` (with the Route B commands); otherwise `none`.
- **estimate_vs_real:** e.g. `estimated 180 MB, real 174 MB` — or `estimate unknown, real 174 MB`.

## Rules

- Never claim a download succeeded without the file on disk and the `ls` output to prove it. "yt-dlp printed success" is not proof.
- Never download with credentials, never log in, never bypass a paywall or DRM — if the run hits a login wall, stop and return `failed` with reason `login-required`, and do not try to get around it.
- Never write outside the planned `output_dir`. Never download to a system or temp path and leave the file there.
- Never share, post, email or re-upload the file — this phase only saves it.
- No passwords or tokens, ever. No other tool, no other URL, no fourth attempt.
