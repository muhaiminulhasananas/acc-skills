---
name: deliver
description: "Use when a video-transcript-downloader run has a verified clean transcript: save it to the workspace, add clearly-labelled study notes or a summary in the user's language, delete temp files, and return the delivery report. Never deliver text that was not verified."
---

# Deliver (Video Transcript Downloader, Phase 4)

Your job: save what was verified, add study help that is honestly labelled as yours (not transcript), clean up, and report. You fetch nothing and contact no video site.

## What you receive

The scope plan, the fetch return, and the clean return per video: `clean_path`, `word_count`, `segment_count`, `language`, `caption_kind`, and the scope flags (`timestamps`, `notes_language`, `destination`).

## Steps

### 1. Save the transcript — only if clean passed

- If any video's clean status is `failed`, do not save a transcript for it. Report it as failed with its error.
- For each passed video, save the cleaned text to the scoped destination, default `~/workspace/transcripts/<video-id>.md`, with this header at the top (no extra commentary inside the file):

```markdown
# Transcript — <video title if known, else video ID>
- Source: <verbatim URL>
- Language: <language actually fetched> (<human | auto> captions)
- Fetched: <today's date, Asia/Dhaka> via <method: transcript_api | ytdlp_subs | browser_panel_paste | own_machine_paste>
- Words: <word_count> · Segments: <segment_count>
- Note: transcript text is the video's own captions, cleaned of repeats and cues. Study notes below are a separate summary, not transcript.

<cleaned transcript text>

## Study notes (summary — not transcript)
<notes, only if the user asked for study use>
```

- For a Route C paste-back transcript, the `Fetched:` line must read `via browser_panel_paste` or `via own_machine_paste` — never `transcript_api` or `ytdlp_subs`. The header must also carry one extra line: `- Source type: pasted by the user from the video's own transcript panel (not fetched by the agent)`.
- If timestamps were requested, save the timestamped version as `<video-id>-timestamped.md` alongside it. (Pasted text has no timing info, so a paste-back delivery has no timestamped file — say so in the report instead of inventing timestamps.)
- Media files the fetch phase downloaded (audio/video/subs) are already in the destination — verify each exists on disk with `ls` before reporting it. A path that does not exist is not reported as delivered.

### 2. Study notes — clearly labelled, in the user's language

- Only when the request was for study use (the common case for the user's HSC work): add a short summary under the `## Study notes` heading — key points, definitions, and timestamps of the key sections where available.
- **Language:** the summary/notes are in the user's language — Bengali for the user's study/exam work when he asked in Bengali (exam preparation is in Bengali, including files). The transcript itself stays in its source language; never translate the transcript and present it as the transcript.
- **Label honestly:** the notes are a summary, not the transcript. Never mix summary sentences into the transcript text.
- Keep notes short: 5–10 bullets for a lecture, fewer for a short video. If the transcript is auto-generated captions, add one line: "Auto-generated captions may contain errors — check the key terms against the video."

### 3. When the fetch was blocked in this VM

If `blocked_by_vm_proxy` is true, do not deliver an empty file. Instead, deliver a short `~/workspace/transcripts/<video-id>-how-to-fetch.md` containing:

- The exact error (one line).
- The exact setup + fetch commands from `references/setup.md` for the user to run on their own machine, where they normally work.
- **Route B — live browser:** the transcript-panel steps from `references/setup.md` §B1 (open the video, `...more` → **Show transcript**, pick the language), so the user — or an agent with live-browser access — can view the captions now, without waiting for a machine fetch. State plainly that a browser view proves captions exist but does not produce a transcript file.
- **Route C — paste-back:** the instruction to copy the visible transcript text and paste it back into chat, after which the agent saves it verbatim and runs the clean phase — the path that actually delivers a transcript file from this VM.
- The plain statement: no transcript was fetched from this VM, so nothing here is transcript text.

### 4. Clean up

- Delete every `/tmp/vtd-<video-id>/` temp directory after the final files are saved and verified. Verify deletion with `ls /tmp | grep vtd-` returning nothing.
- The venv at `/tmp/vtd-venv`, if one was created, may stay — it is reusable and harmless; note it in the return.

### 5. Report — the return schema

Return exactly this, no extra prose:

```json
{
  "delivered": [
    {
      "video_id": "<id>",
      "transcript_path": "~/workspace/transcripts/<id>.md",
      "timestamped_path": "~/workspace/transcripts/<id>-timestamped.md | null",
      "media_paths": ["<path>"],
      "language": "en",
      "caption_kind": "human | auto",
      "route": "A | B | C",
      "word_count": 1234
    }
  ],
  "failed": [
    {"video_id": "<id>", "url": "<url>", "error": "<decisive line>"}
  ],
  "blocked_by_vm_proxy": false,
  "how_to_fetch_path": null,
  "tos_warning": "<the one-line warning from the scope phase>",
  "not_fetched": "<what was asked for but not fetched, or 'none'>"
}
```

The user-facing message that accompanies this report states, in the user's language: what was delivered (file paths), the language and caption kind, the ToS warning in one line, and what was not fetched — and nothing that was not verified.

## Rules that never bend

- Never deliver a transcript that did not pass the clean phase's verification gate.
- Never present a summary as transcript, and never present a how-to-fetch note as a transcript.
- No sending, emailing, or posting the transcript or media to anyone. The files stay in the user's workspace unless the user explicitly asks otherwise — and even then, only their own content.
- Every delivery ends with what was not fetched. A silent gap is a failed delivery.
