---
name: fetch-plan
description: "Use after rights-check passes in a video-downloader run, before any download: probe the video's metadata only, pick quality and format, estimate size, check disk space, and return a fixed download plan. Downloads nothing."
---

# Fetch Plan (Video Downloader, Phase 2)

Your job: turn a passed rights-check into a fixed, checkable download plan — without downloading the video. You probe metadata only.

## What you receive

The rights-check PASS return (verdict, basis, playlist flag), the video URL verbatim, and the user's quality / format / audio-only preference if they stated one (defaults: 720p, mp4, video+audio).

## Steps

### 1. Confirm the tool is available

- Run `yt-dlp --version` via `muse.exec`.
- If it is missing, install it once into the skill's own venv — never with a plain `pip install --user yt-dlp` (PEP 668 blocks it on this VM) and never with `--break-system-packages`:
  ```bash
  python3 -m venv ~/.local/share/video-downloader/venv
  ~/.local/share/video-downloader/venv/bin/pip install yt-dlp
  ```
  Then use `~/.local/share/video-downloader/venv/bin/yt-dlp` for every command below. `scripts/download_video.py` does this itself — prefer the script.
- If installation fails, return the plan with `plan_status: blocked` and the exact error — do not improvise another downloader.

### 2. Probe metadata only — no download

- Run: `yt-dlp --dump-json --no-playlist "<URL>"` (add `--flat-playlist` only if the playlist flag passed, and cap at 10 items).
- **YouTube player-client ladder.** If the default probe fails on a YouTube URL, retry the same probe with `--extractor-args "youtube:player_client=android"`, then with `player_client=ios`. Record which client worked as `player_client_used` (`default` / `android` / `ios`). The download phase reuses the same ladder — attempt 1 default, attempt 2 android, attempt 3 ios.
- Capture from the JSON: `title`, `duration` (seconds), `uploader`, `upload_date`, `formats` available, `filesize_approx` / `filesize` for the chosen format, `webpage_url`.
- If the probe fails (video removed, private, region-blocked, site error), return `plan_status: blocked` with the exact error text — never guess the metadata and never proceed to download blind.
- **YouTube extraction blocked — the honest next step.** If every player client fails on a YouTube URL with an extraction/timeout error, return `plan_status: blocked` with `block_reason: youtube-extraction-blocked` (plus the exact error text), `next_step: route-b`, and the Route B commands from the main skill. Do not retry a fourth time. Before returning, run step 2b below — a mirror may save the run.

### 2b. Mirror check — openly licensed work only

- Applies only when the rights-check basis is openly licensed (e.g. Creative Commons). Skip it for own content and shared study material — there is no public mirror for those.
- Look for the same work on archive.org (`https://archive.org/details/<identifier>`) or Wikimedia Commons (the file page for the work). Check the mirror's licence field matches the licence the rights-check recorded.
- If a mirror exists, probe the mirror URL with yt-dlp the same way as step 2 and rebuild the plan from the mirror: set `mirror_url` in the return, note the licence, and continue to steps 3–5 with the mirror as the URL. Phases 3–4 then run normally in the VM. Prefer the direct file URL of the derivative that matches the requested quality (e.g. the 720p mp4 file on the item page) over the item page itself — an item page can make yt-dlp fall back to the largest source file instead of the requested quality. A mirror may serve a container other than the requested one (e.g. `.avi`); the download phase accepts the real container and reports it, never relabelling it as the requested format.
- If no mirror exists, return the `blocked` plan from step 2 with `next_step: route-b`.

### 3. Pick quality and format — deterministic mapping

- User asked for a quality → use it. Otherwise default `720p`.
- Map to a yt-dlp format string:

| Asked quality | Format string |
|---|---|
| `best` | `bestvideo+bestaudio/best` |
| `1080p` | `bestvideo[height<=1080]+bestaudio/best[height<=1080]` |
| `720p` | `bestvideo[height<=720]+bestaudio/best[height<=720]` |
| `480p` | `bestvideo[height<=480]+bestaudio/best[height<=480]` |
| `360p` | `bestvideo[height<=360]+bestaudio/best[height<=360]` |
| `worst` | `worstvideo+worstaudio/worst` |

- Audio-only → `-x --audio-format mp3 --audio-quality 0`, no video format string.
- **Direct file URL (mirror file):** no `-f` format string at all — the file downloads as-is and the quality choice does not apply; record `format_string: none (direct file)`. A `-f bestvideo[height<=...]` filter matches nothing on a direct file and the download fails (proven 2026-11-16 on the archive.org derivative).
- Format (video only): `mp4` default, or `webm` / `mkv` if asked. Merge with `--merge-output-format <format>`.
- If the chosen quality does not exist for this video, fall back to the highest available at or below it and say so in the plan — never silently upgrade to a larger file.

### 4. Size and disk check — hard gates

- Estimate the file size from the probe (`filesize_approx` of the chosen streams, summed). If no size is reported, say `size: unknown` and warn the deliver phase to verify after download.
- **Size cap:** default 500 MB per file. If the estimate exceeds it, do not plan the download — return `plan_status: needs-approval` with the estimate and ask the user before proceeding.
- **Disk check:** run `df -h <output-dir>` and confirm at least 2× the estimated size is free. If not, return `plan_status: blocked` with the free-space figure.

### 5. Fix the output path

- Output folder: `~/workspace/downloads/video-downloader/<topic-slug>/`, where `<topic-slug>` comes from the user's purpose (e.g. `chemistry`, `example-app`, `shop-example`). Create it with `mkdir -p`.
- Filename template: `%(title)s.%(ext)s` — never invent a filename before the probe; the title comes from the metadata.
- Never write outside the workspace. Never use `/mnt/user-data/outputs` or any path from another system — that path does not exist in Muse.

## Return contract

Return exactly this, nothing else:

- **plan_status:** `ready` / `needs-approval` / `blocked`.
- **url:** verbatim URL.
- **title:** from metadata, or `unknown` if the probe failed.
- **uploader:** from metadata.
- **duration_seconds:** from metadata, plus `duration_text` (e.g. `42:10`).
- **quality:** chosen quality; **format:** chosen container (`mp4` / `webm` / `mkv` / `mp3-audio-only`).
- **format_string:** the exact yt-dlp format string (or `audio-only`).
- **estimated_size_mb:** number, or `unknown`.
- **disk_free_mb:** from `df`, and `disk_ok: true/false`.
- **output_dir:** the full workspace path; **filename_template:** `%(title)s.%(ext)s`.
- **command:** the exact `yt-dlp` command the download phase will run, built from the above — no placeholders, no guessed flags. For YouTube, the command carries the player client that worked (`--extractor-args "youtube:player_client=<client>"` when `player_client_used` is not `default`); the download phase still runs the full ladder across its 3 attempts.
- **player_client_used:** `default` / `android` / `ios` (YouTube only; `n/a` for other sites).
- **mirror_url:** the mirror URL when the plan was rebuilt from a mirror, otherwise `none`.
- **block_reason / approval_question:** only when not `ready` — the exact error, or the exact question to put to the user (size over cap, with the estimate). When blocked on YouTube extraction, `block_reason` is `youtube-extraction-blocked` and the return also carries `next_step: route-b` with the Route B commands.

## Rules

- Metadata probe only. A `--dump-json` that downloads the file is a failure of this phase — check the command has no download flag before running it.
- Never present an estimate as a fact: label it `estimated`, with the source field (`filesize_approx`).
- Never plan a download you cannot verify afterwards: if the probe gave no title and no duration, the plan is `blocked`, not `ready`.
- Budgets are fixed here and the download phase must not change them: one command, one output dir, the size cap, max 3 attempts.
