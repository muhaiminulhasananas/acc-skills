---
name: fetch
description: "Use when a video-transcript-downloader run has a cleared scope plan: check the tools, then fetch captions or media down the official-first ladder, with fixed retry budgets and honest failure reporting. Never fetch before scope clears the request."
---

# Fetch (Video Transcript Downloader, Phase 2)

Your job: get the raw material — captions via the official-first ladder, or the media file the user asked for — onto disk under `/tmp`, and report exactly what worked. You do no cleaning and no summarising; that is the next phases' job.

## What you receive

The scope plan: verbatim URL(s), what to fetch (`transcript` / `subs` / `audio` / `video` / `formats`), the language chain (max 3), timestamps flag, destination, video count (max 10), and the planned `route` (`A` | `B` | `C` — see step 0).

## Routes — decide before fetching

| Route | When | What happens |
|---|---|---|
| **A — in-VM fetch** | Default when the VM block is not already known | Tool check, then the transcript ladder below |
| **B — live browser / own machine** | The VM block is already known (recorded in the skill, or the probe below fails with the block signature) | No ladder. Probe once to confirm, then hand over the Route B package: live-browser panel steps + own-machine commands + paste-back instructions |
| **C — paste-back** | The user pasted transcript text (from the browser panel or their own machine) | Save verbatim to `/tmp/vtd-<id>/pasted.txt`, report it as raw input for the clean phase |

### 0. Pre-flight probe — one call decides A vs B

Before the ladder, run the probe from `references/setup.md` (yt-dlp subtitles, one call).
Success → Route A, run the ladder. Failure with the known block signature
(`SSL: CERTIFICATE_VERIFY_FAILED` or proxy disconnect) → Route B immediately: stop the
ladder, record `blocked_by_vm_proxy: true`, and do not re-prove the block on the next
video in the same run — one probe per video is enough, and a second rung after a probe
failure is a wasted call. Any *other* error (video deleted, private, no captions) is not
the VM block: report it as that video's own failure, not `blocked_by_vm_proxy`.

## Steps

### 1. Check the tools first — never assume they exist

Run, in order, and record the result of each:

```bash
which yt-dlp ffmpeg; yt-dlp --version; ffmpeg -version | head -n 1
python3 -c "import youtube_transcript_api; print('yta ok')"
```

- **Verified 2026-11-16 in this VM:** `ffmpeg` IS present (`/usr/bin/ffmpeg`); `yt-dlp` and `youtube_transcript_api` are NOT preinstalled. Both install cleanly with pip (yt-dlp 2026.10.26 verified). Install only into a venv under `/tmp` (never system-wide, never into the workspace):
  ```bash
  python3 -m venv /tmp/vtd-venv && /tmp/vtd-venv/bin/pip install --quiet yt-dlp youtube-transcript-api
  ```
  Full setup commands live in `references/setup.md` — follow them, do not improvise.
  If `/tmp` is full (venv install fails with `No space left on device`), use the
  workspace-venv fallback in `references/setup.md` instead of deleting other files.
- **If a tool cannot be installed or found:** stop that rung, record `tool_missing: <name>`, and move on or report — never claim a fetch that did not run.
- **Known VM limit (verified 2026-11-16, three videos):** live YouTube traffic from this VM is blocked — yt-dlp fails with `SSL: CERTIFICATE_VERIFY_FAILED` (self-signed certificate in chain) and the transcript API fails with a proxy disconnect. If you hit exactly that, record `blocked_by_vm_proxy: true` and stop the ladder for that video. Do NOT retry more than twice, do NOT try to bypass the proxy, and do NOT fabricate a transcript. The deliver phase will hand the user the commands to run on their own machine.

### 2. Transcript ladder — official first, in this order

For each video, try rungs in order; stop at the first rung that returns non-empty captions.

1. **YouTube's own transcript / official captions.** If the URL is YouTube, first try the `youtube-transcript-api` (current 1.x API — note: the old `YouTubeTranscriptApi.get_transcript()` classmethod no longer exists; use an instance: `YouTubeTranscriptApi().fetch(video_id, languages=[...])`). Prefer human-created captions over auto-generated ones when the API lists both. Save the raw segments (text + offset) to `/tmp/vtd-<id>/raw.json`.
2. **yt-dlp subtitles (human, then auto).** `yt-dlp --skip-download --write-sub --write-auto-sub --sub-lang <lang> -o '/tmp/vtd-<id>/%(id)s.%(ext)s' <url>`. Human subtitles first: run once with `--write-sub` only; only if that yields nothing, add `--write-auto-sub`.
3. **Next language in the chain.** Repeat rungs 1–2 for the next language (max 3 languages total). Record which language actually produced captions.
4. **If the user asked for `--timestamps`:** the ladder is the same; timestamps come from the caption segments, not from re-fetching.

### 3. Media fetch — only what scope asked for

- **subs:** copy the subtitle file from `/tmp` to the destination; report its path.
- **audio:** `yt-dlp -x --audio-format mp3 --ffmpeg-location <ffmpeg> -P <dest> -o '%(title).200B (%(id)s).%(ext)s' <url>` (ffmpeg is required; if missing, stop and report).
- **video:** `yt-dlp -S 'res,ext:mp4:m4a,tbr' --remux-video mp4 -P <dest> -o '%(title).200B (%(id)s).%(ext)s' <url>` — MP4, no re-encoding.
- **formats:** `yt-dlp -F <url>`; print the table and stop — the user picks a format id, then a second run downloads it with `--format <id>`.
- Pass extra yt-dlp flags only after `--` and only when the user asked for them (e.g. a format id). Never add `--cookies`, `--username`, `--password`, or any login flag.

### 4. Route B — live browser / own machine (when the probe says the VM is blocked)

Do not run the ladder. For each video, produce the Route B package and return
`status: "blocked"`, `route: "B"`:

1. **Confirm the block once** with the probe (step 0). Record the decisive error line.
2. **Live-browser panel (delegated):** write the browser brief for an agent with
   live-browser access — video URL, language chain, and the panel steps from
   `references/setup.md` §B1. Record what the browser run must return as evidence:
   language shown, human vs auto captions, first and last visible lines. A subagent in
   this VM cannot run this — never claim it did.
3. **Own-machine commands:** copy the exact install + fetch commands for this video
   from `references/setup.md` (video ID and language chain filled in, nothing else
   changed) for the deliver phase to hand to the user.
4. **Paste-back ready:** if the user later pastes transcript text, save it verbatim to
   `/tmp/vtd-<id>/pasted.txt` and return `route: "C"`, `method: "paste"`,
   `raw_path: "/tmp/vtd-<id>/pasted.txt"` — the clean phase then runs on it normally.
   Never edit, summarise, or "fix" pasted text while saving it.
5. **Text fetch is not Route B:** `browser.open` on a YouTube watch page returns only
   the title and description (verified 2026-11-16 on S2OWFiJ3Ybc) — no transcript text.
   Do not present a page fetch as a transcript, and do not treat it as evidence about
   captions (it says nothing about whether captions exist).

### 5. Temp-file hygiene

- All intermediate files live under `/tmp/vtd-<video-id>/`. After the clean phase has read them, they are deleted. Never leave subtitle files in `/tmp` as the deliverable, and never write fetched files outside `/tmp` or the scoped destination.

## Budgets and stop conditions

- **At most 2 attempts per rung**, then move to the next rung. A third retry of the same failing command is a failure of this phase.
- **Stop and report (do not fake it):** no captions in any of the 3 languages; video private / deleted / age-gated / login-walled; tool error twice; VM proxy/SSL block (see step 1). Record the exact error text, shortened to the decisive line.
- **Playlist:** process videos one at a time, in order; a single video failing does not abort the rest — record it as failed and continue, up to the 10-video cap.

## Return schema

Return exactly this per video, no extra prose:

```json
{
  "video_id": "<id or null>",
  "url": "<verbatim URL>",
  "status": "fetched | no_captions | blocked | failed",
  "route": "A | B | C",
  "method": "transcript_api | ytdlp_subs | ytdlp_media | paste | none",
  "language_fetched": "en",
  "caption_kind": "human | auto | none",
  "raw_path": "/tmp/vtd-<id>/raw.json | /tmp/vtd-<id>/<file>.vtt | /tmp/vtd-<id>/pasted.txt | null",
  "media_path": "<destination path or null>",
  "formats_table": "<raw yt-dlp -F output or null>",
  "error": "<decisive error line or null>",
  "blocked_by_vm_proxy": false,
  "attempts": 2
}
```

## Rules that never bend

- Never fetch a URL scope did not clear. Never fetch with credentials, cookies, or a login.
- Never present a transcript you did not fetch and read from disk. A failed fetch is reported, not papered over.
- Never bypass DRM, paywalls, or the VM proxy. If the network says no, the answer is no, with the exact error and the user's own-machine commands as the next step.
