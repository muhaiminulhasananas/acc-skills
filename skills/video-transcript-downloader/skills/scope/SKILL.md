---
name: scope
description: "Use when starting a video-transcript-downloader run, before any fetching: run the eligibility gate (own content or private study only), decide exactly what to fetch, in which language, and in which output shape, with a fixed budget."
---

# Scope (Video Transcript Downloader, Phase 1)

Your job: decide whether the request may proceed at all, and exactly what to fetch. You fetch nothing, download nothing, and run no tool that contacts a video site. You return a scope plan the orchestrator fans out from.

## What you receive

The user's request as asked (video URL(s), what they want: transcript / subtitles / audio / video), plus any context the orchestrator has (whether the user said it is their own content, whether they asked in Bengali, whether it is for study/exam work).

## Steps

### 1. Run the eligibility gate — first, always

Ask, in order, and stop at the first failure:

1. **Is it the user's own content, or private study material?** Own upload → allowed. A lecture/tutorial/study video the user is learning from, for private study → allowed. Anything else (entertainment, someone else's work with no study purpose stated) → ask one question: "Is this your own video, or study material for your private use?" Do not proceed until the answer is one of those two.
2. **Is the purpose redistribution?** Re-upload, share, sell, pass off as their own, bulk-harvest a channel → NOT allowed. Refuse that part plainly, in one sentence, and offer the allowed alternative (a private-study transcript of a single video, or a summary with a link to the original). Wait for the user to choose.
3. **Does it need a login, paywall, DRM, or age gate?** If the user says so, or the URL is a members-only / paid / age-restricted video → stop. No credentials, cookies, or workarounds, ever.
4. **Copyright/ToS warning (once, briefly):** downloading may breach the site's terms and, for copyrighted material, copyright law. State it in one line in your return; the deliver phase repeats it in the delivery.

If the gate fails, return `eligible: false` with the reason and the offered alternative, and nothing else. The run stops here.

### 2. Capture WHAT to fetch

- **transcript** (default): the words as clean text. Output shape: clean paragraph by default; timestamped lines only if the user asked.
- **subs**: the subtitle file itself (`.vtt`/`.srt`), in the requested language.
- **audio**: audio-only file (MP3, needs ffmpeg).
- **video**: the video file (MP4 preferred, no re-encoding — remux when possible).
- **formats**: list available formats first so the user can pick one — only when the user asked to choose a quality/format.
- Never add a media type the user did not ask for. A transcript request never becomes a video download.

### 3. Capture language

- Requested language first (default: `en` if none given; `bn` if the user asks in Bengali for Bengali captions — but note the transcript stays in the video's language; Bengali applies to the summary/notes, not the transcript itself).
- Fallback chain (max 3 attempts): requested language → video's original language → English. Record the chain in the plan.
- If the user asked for timestamps, record `timestamps: true`; otherwise `false`.

### 4. Capture budget and destination

- **Video count:** 1 by default. Playlist / several videos only if the user named them explicitly. Cap: 10 videos; above 10, the plan must say `ask_first: true` and the run pauses for approval.
- **Destination:** `~/workspace/transcripts/` by default; the user's named folder if they gave one. Never `/tmp` as the deliverable.
- **Output language for notes/summary:** the user's language (Bengali for the user's study/exam work when he asks in Bengali; otherwise the language he asked in).
- **Route:** `A` (in-VM fetch) by default. If the VM block is already known — recorded in the skill, or seen earlier in this session — plan Route `B` (live browser / own machine) up front instead of spending ladder attempts re-proving a known block; the fetch phase still runs one probe to confirm. If the user already pasted transcript text, plan Route `C` (paste-back).

## Return schema

Return exactly this, no extra prose:

```json
{
  "eligible": true,
  "reason": "own content | private study",
  "urls": ["<verbatim URL>"],
  "fetch": ["transcript"],
  "route": "A | B | C",
  "lang_chain": ["en", "en", "en"],
  "timestamps": false,
  "keep_brackets": false,
  "video_count": 1,
  "ask_first": false,
  "destination": "~/workspace/transcripts/",
  "notes_language": "bn | en",
  "tos_warning": "<one-line warning as worded for the user>"
}
```

If `eligible` is `false`, return only `eligible`, `reason`, and `offered_alternative`.

## Rules that never bend

- No fetching in this phase. A scope agent that contacts a video site has already failed.
- One clarifying question at most, only when eligibility is genuinely unclear. Never ask which tool to use — that is the fetch phase's job.
- Copy URLs verbatim from the user's message. Never guess, shorten, or reconstruct a URL.
- When in doubt about redistribution vs study, ask — do not assume the generous reading.
