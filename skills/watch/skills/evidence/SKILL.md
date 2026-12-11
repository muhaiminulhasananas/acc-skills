---
name: evidence
description: "Use when a watch run has a cleared scope plan: fetch the transcript down the official-first ladder and extract timestamped frames with ffmpeg, recording exactly what worked, what language was fetched, and what failed. Never fetch before scope clears the request; never claim a transcript or frame that was not actually obtained."
---

# Evidence (Watch, Phase 2)

Your job: get the raw material onto disk — a transcript and timestamped frames — and report exactly what worked. You do no answering and no summarising; that is the next phase's job.

## What you receive

The scope plan: verbatim source, question, tier, detail, language chain (max 3), focus range, cue timestamps, engine, budget. If `engine` is `ai-studio-handoff`, your job is only to prepare the handoff prompt (step 5) — do not fetch.

## Steps

### 1. Check the tools first — never assume they exist

```bash
which ffmpeg ffprobe; ffmpeg -version | head -n 1
python3 -c "import youtube_transcript_api; print('yta ok')" 2>&1 | head -n 1
which yt-dlp 2>&1 | head -n 1
```

Record the first version line of each tool found (`ffmpeg -version`, `yt-dlp --version`) in the return schema under `tool_versions` — a run nobody can reproduce from "ffmpeg was there" is a run nobody can debug. The binaries matter only for the local engine; an AI Studio handoff needs none of them, so a missing binary never blocks a handoff.

- **Verified 2026-11-16 in this VM:** `ffmpeg`/`ffprobe` ARE present (`/usr/bin/ffmpeg`); `yt-dlp` and `youtube_transcript_api` are NOT preinstalled. Both install cleanly via pip — but only into a venv under `/tmp`, never system-wide, never into the workspace:
  ```bash
  python3 -m venv /tmp/watch-venv && /tmp/watch-venv/bin/pip install --quiet yt-dlp youtube-transcript-api
  ```
- **If a tool cannot be installed or found:** stop that rung, record `tool_missing: <name>`, and move on or report — never claim a fetch that did not run.
- **Known VM limit (verified 2026-11-16):** live YouTube traffic from this VM is blocked — yt-dlp fails with `SSL: CERTIFICATE_VERIFY_FAILED` (self-signed certificate in chain) and the transcript API fails with a proxy disconnect. If you hit exactly that, record `blocked_by_vm_proxy: true` and stop the ladder for that video. Do NOT retry more than twice, do NOT try to bypass the proxy, do NOT disable TLS verification, and do NOT fabricate a transcript. The deliver phase will hand the user the exact commands to run on their own machine.

### 2. Transcript — official first, delegate the ladder

Do not re-implement the transcript ladder. Delegate it to the `video-transcript-downloader` skill (its fetch phase), passing the scope plan's source and language chain. Its rungs, in order: platform's own transcript / official captions → transcript API → yt-dlp subtitles (human first, then auto) → next language in the chain. Stop at the first rung that returns non-empty captions.

- **Local file with no captions:** use the `transcribe-recordings` skill to transcribe it. Its helper writes `complete.json` and `transcript.txt` — treat chunk files as partial work until those exist. A `needs_review` result means disputed boundaries: flag the marked passages as unverified, never present them as verified text.
  - **Audio extraction spec (for the local transcription route):** extract mono 16 kHz, 64 kbps mp3 (`ffmpeg -vn -acodec libmp3lame -ar 16000 -ac 1 -b:a 64k`) — about 480 kB per minute. If ffmpeg produces no audio, the video has no audio track: record `no_speech` if the transcript is empty because nothing was said, which is a result, not a failure — never the same as a failed fetch.
  - **Long-audio chunking:** when the extracted audio is too large for one transcription pass, split it into contiguous, even time slices (the last slice absorbs any rounding remainder) with ffmpeg stream copy (`-c copy`, no re-encode), transcribe each slice, and shift every slice's segments by its slice offset so timestamps stay in source time. A slice that fails after its own retries is logged and skipped, and the gap (start–end) is recorded — one bad slice never discards the whole transcript. Only if every slice fails is the transcription a failure.
  - **Retry discipline for transcription uploads:** at most 4 attempts total; a 429 rate-limit gets at most 2 retries (honour `Retry-After` when present, otherwise back off 2×2^attempt + 1 seconds); other 4xx errors are not retried; network errors back off 2×(attempt + 1) seconds.
  - **Segment validity (check any transcript before it counts):** every segment needs finite, non-negative, non-decreasing start times, end ≥ start, and non-empty text. A segment that fails any of these is malformed — report it, do not quote it.
- **Captions are assessed before focus filtering:** a quiet focus interval is not a missing track. Check full-track caption availability first, then filter to the range.
- **Record provenance for every track:** language actually fetched, manual vs auto-generated, original vs translated. Unknown provenance is not proof of original language — say so.
- **No captions + no transcription fallback allowed:** if the scope plan says captions only, stop here with `transcript: none`. Never switch to a cloud transcription provider on your own.

### 3. Frames — ffmpeg from a local or downloaded file

Frames come only from a file on disk. A caption-only pass has no local video and cannot supply pixels; an audio-only download cannot either — record that instead of faking frames.

- **Probe first:** `ffprobe -v error -show_entries format=duration -show_entries stream=width,height,codec_name,duration -of json <file>`. Record duration, width, height, codec. Take the duration from the video/audio **stream** durations (the longest), not the container's format duration — a nonzero start PTS in the container can overstate a short clip. If duration is 0 or probing fails, record `visual_error` and continue with transcript-only evidence.
- **Frame budget — auto fps by duration (full-video scan).** The fps is chosen to hit a frame target, never a fixed rate, and never above 2 fps:

  | Video length | Target frames |
  |---|---|
  | ≤ 30 s | min(cap, max(12, duration in seconds)) |
  | ≤ 60 s | min(cap, 40) |
  | ≤ 3 min | min(cap, 60) |
  | ≤ 10 min | min(cap, 80) |
  | longer | cap |

  **Focus range (user gave a start/end): budget denser**, because they are zooming in for detail:

  | Range length | Target frames |
  |---|---|
  | ≤ 5 s | min(cap, max(10, duration × 6)) |
  | ≤ 15 s | min(cap, max(30, duration × 4)) |
  | ≤ 30 s | min(cap, 60) |
  | ≤ 60 s | min(cap, 80) |
  | ≤ 3 min and longer | cap |

  A range outside the video duration is an error — stop and report it, do not sample an empty range.
- **Detail selection (from the original's method):**
  - `transcript`: no frames, except cue frames (step 4).
  - `efficient`: keyframes first (decode keyframes only), fall back to uniform sampling when fewer than **4** keyframes are found; cap 50.
  - `balanced` (default): scene-change detection, fall back to uniform when fewer than **8** scene frames are found (a nearly static clip — screen recording, talking head); cap 100.
  - `token-burner`: scene-aware, uncapped — only on explicit user ask.
  - Uniform sampling keeps the first actual source frame per time bucket across the focus range. The 2 fps cap applies to the uniform sampler; scene/keyframe and cue selections follow their own candidate times.
- **Extraction command shapes** (adjust the filter to the chosen method; `-q:v 4` for quality; scale keeps the width at most the chosen resolution and the height at most 1998 px, preserves aspect ratio, and forces even dimensions — `scale=w='min(<res>,iw)':h='min(1998,ih)':force_original_aspect_ratio=decrease:force_divisible_by=2`. Use `-fps_mode vfr` on ffmpeg 9+, `-vsync vfr` on older ffmpeg — check `ffmpeg -h full` for which the install advertises):
  ```bash
  # uniform (fallback): first real frame per time bucket across the focus range
  ffmpeg -hide_banner -loglevel info -y -ss <start> -to <end> -i <file> \
    -vf "select='isnan(prev_selected_t)+gt(floor(t*<rate>),floor(prev_selected_t*<rate>))',scale=...,showinfo" \
    -fps_mode vfr -frames:v <cap> -q:v 4 /tmp/watch-<id>/frame_%04d.jpg
  # scene-aware (balanced / token-burner): first frame plus every scene change, threshold 0.2
  ffmpeg -hide_banner -loglevel info -y -ss <start> -to <end> -i <file> \
    -vf "select='eq(n\,0)+gt(scene\,0.2)',scale=...,showinfo" \
    -fps_mode vfr -q:v 4 /tmp/watch-<id>/frame_%04d.jpg
  # keyframes only (efficient): decode keyframes only — cheaper than filtering all frames
  ffmpeg -hide_banner -loglevel info -y -ss <start> -to <end> -i <file> \
    -skip_frame nokey -vf "scale=...,showinfo" \
    -fps_mode vfr -q:v 4 /tmp/watch-<id>/frame_%04d.jpg
  ```
  Default frame width 512; raise to 1024 only when the frame needs to show text.
- **Every frame gets a real source timestamp — verified, never assumed.** Read the `pts_time` values ffmpeg prints via `showinfo` in its stderr and match them to the emitted files in order. If timestamps are missing or not monotonically increasing, refuse to label the frames: record `visual_error: "frame timestamps unverifiable"` and do not guess times. Frames are chronological; record each frame's path + its actual source-relative timestamp in the manifest. Never renumber or relabel a timestamp.
- **Dedup (near-duplicate removal):** after extraction, downscale each frame to a 16×16 RGB thumbnail and drop a frame whose mean per-channel difference from the last *kept* frame is at or below 2.0 (on a 0–255 scale) — this catches held slides and static shots. Delete the dropped JPEGs and reindex the survivors. If thumbnailing fails for any reason, skip dedup and keep all frames (fail-open) rather than breaking the run. Record `deduped_count`. Subtle code/text changes can be missed at 16×16, so keep `--no-dedup` behaviour (preserve near-identical frames) for screen recordings and held slides. Record which mode was used.
- **Over-cap sampling:** detect candidates across the whole range first, then thin down to the cap by even sampling that always keeps the first and last frame — never by cutting the tail off a long video. Cue frames are reserved first and never sampled out (step 4).

### 4. Cue timestamps — reserve budget first

For each cue timestamp in the scope plan:

1. Extract that exact moment: `ffmpeg -hide_banner -loglevel info -y -ss <time> -i <file> -frames:v 1 -vf "scale=...,showinfo" -fps_mode vfr -q:v 4 /tmp/watch-<id>/cue_<n>.jpg` — one file per cue, `cue_*.jpg` prefix so cue frames never clobber detail frames.
2. Record both the requested timestamp and the decoded frame's actual time (from `showinfo`, as in step 3).
3. **Cue frames reserve their budget first:** the detail cap applies to detail frames *after* the cue count is reserved. Merge cue and detail frames into one chronological list and reindex from 0. If more cues survive than the reserved budget allows, even-sample them, always keeping the first and last cue.
4. **Cues outside the focus range are dropped and counted**, not silently ignored: record `dropped_out_of_window: <n>` in the return schema.
5. If there is no local video (caption-only pass), cue frames are unavailable — record that, do not claim a cue frame that does not exist, and do not re-run a download only for a cue frame.

### 5. AI Studio handoff (only when the scope plan says so)

If `engine` is `ai-studio-handoff`, do not fetch. Prepare the handoff text for the deliver phase: the video URL or file name, the user's verbatim question (or the default summary question — "Give a thorough summary of this video: what is shown, any on-screen text or code, and what is said, in chronological order."), the focus range / cue timestamps, and the output language — followed by the suffix: "Cite an MM:SS (or H:MM:SS) timestamp for every claim about a specific moment. Separate what is seen from what is heard when it matters. If the video does not show or say something needed to answer, say so plainly instead of guessing." Nothing is uploaded by Muse; the user pastes the prompt into AI Studio himself. A YouTube URL goes to Gemini directly with no upload; a local file is uploaded by the user in AI Studio and Google deletes such uploads on its own within about 48 hours.

### 6. Failure handling — bounded, honest

- **Download failure:** report the bounded original error and its diagnostic hint — keep error text to the last ~3000 characters, never paste unbounded tool output into a report. A 403 has no generic fix — update yt-dlp once, retry once, then stop. Do not hardcode alternate clients, cycle cookies, or disable TLS verification. For YouTube on the user's own machine, yt-dlp also wants Deno installed (the deliver phase's commands note this).
- **Preserve available captions when media/probing fails.** A transcript with no frames is still evidence — transcript-only evidence, labelled as such.
- **Reports distinguish:** no speech vs disabled fallback vs failed modality vs missing cloud-chunk interval. Do not collapse them into one "failed". A transcript that is empty because the video has no speech is `no_speech: true`, not a failure.
- **Cleanup rule:** remove only the disposable work dir created by this invocation when no longer needed. Never delete a user source file, a parent `--out-dir`, or model caches.

## Return schema

```yaml
transcript:
  status: ok | none | failed
  source: captions | transcript_api | yt_dlp_subs | local_transcription | none
  language: <actually fetched, or null>
  provenance: manual | auto | original | translated | unknown
  segments: <count>
  path: /tmp/watch-<id>/transcript.json   # raw segments, text + offset
  needs_review_passages: [<text or timestamp>, ...]  # from transcribe-recordings, if any
  no_speech: true | false                 # empty because nothing was said — a result, not a failure
  gaps: [{start: <s>, end: <s or null>}, ...]  # transcription slices that failed and were skipped
frames:
  status: ok | none | failed
  detail: transcript | efficient | balanced | token-burner
  count: <int>
  deduped_count: <int>                    # near-duplicate frames removed
  dropped_out_of_window: <int>            # cue timestamps outside the focus range
  manifest: /tmp/watch-<id>/frames.json  # [{path, requested_time, actual_time}]
  visual_error: <text or null>
tool_versions: {ffmpeg: <first version line or null>, yt-dlp: <version or null>}
blocked_by_vm_proxy: true | false
tool_missing: [<name>, ...]
errors: [<bounded original error + hint>, ...]   # error text capped at the last ~3000 chars
ai_studio_handoff: <prompt text or null>
work_dir: /tmp/watch-<id>
```

## Rules that never bend

- Never fetch before scope clears the request. Never run a download command with a URL scope has not cleared.
- Never invent transcript text or a frame. Every item in the return schema must exist on disk and have been read back (transcript file parsed, frame files listed with sizes).
- Never use credentials, logins, or cookies. Never inspect a browser session.
- Two attempts per rung, then move on. Never retry the same failing command endlessly.
- No secrets in any command, file, or message, ever.
