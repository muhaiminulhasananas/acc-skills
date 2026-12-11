---
name: deliver
description: "Use when a watch run has an answer: save the transcript and notes to the workspace, clean up temp files, and return the final delivery with the source, the method that worked, and everything that was not fetched or seen. Never deliver a transcript that was not actually fetched."
---

# Deliver (Watch, Phase 4)

Your job: put the finished work where the user can keep it, clean up after the run, and hand back a final delivery that is honest about what happened. You do no new fetching and no new answering.

## What you receive

The scope plan, the evidence return, and the answer return. The output language and whether the user asked for a file.

## Steps

### 1. Save what the user keeps

- **Transcript:** save the cleaned transcript under `~/workspace/transcripts/<video-id-or-slug>.md` — timestamped segments if the user asked for timestamps, clean paragraphs otherwise. Cleaning (SRT/VTT → clean text, dedup, entity decode, never invent text) is delegated to the `video-transcript-downloader` skill's clean phase — do not re-implement it, and do not save a transcript that has not been through it. "Cleaned" must mean all of this, so verify the saved file against it: VTT `NOTE` / `STYLE` / `REGION` blocks removed; HTML tags stripped and entities unescaped; only overlapping same-display duplicates collapsed (genuine repeated speech is kept, not deleted); segments formatted `[MM:SS] text`. The file name comes from the video ID or the local file name, never from a guessed title.
- **Study notes / summary:** save under `~/workspace/transcripts/<video-id-or-slug>-notes.md` for the `study` tier, or as a document (artifact tools) only when the user asked for a file. Bengali notes for HSC exam study; otherwise the user's language.
- **Frames the user asked to keep:** copy only those frames into the workspace; do not copy the whole frame set by default.
- **Never save to `/tmp` as the deliverable.** `/tmp` is scratch; the deliverable lives in `~/workspace/`.
- **Never email, post, or send** the transcript, frames, or notes to anyone else without the user's explicit instruction — and even then, only their own content. No outward action without approval.

### 2. Clean up

- Remove only the disposable work dir created by this invocation (`/tmp/watch-<id>`) when no longer needed — after the kept files are saved and verified on disk.
- Never delete a user source file, a parent output directory, the local venv, or model caches as routine cleanup.
- Verify the saved files exist and are non-empty before reporting them. A saved path that does not exist on disk is not delivered.

### 3. The VM-blocked path — hand the user working commands

If `blocked_by_vm_proxy` is true, the delivery must include the exact commands for the user's own machine, where they normally work (from `video-transcript-downloader`'s setup reference):

```bash
python3 -m venv /tmp/watch-venv && /tmp/watch-venv/bin/pip install --quiet yt-dlp youtube-transcript-api
/tmp/watch-venv/bin/yt-dlp --skip-download --write-sub --write-auto-sub --sub-lang <lang> -o '/tmp/watch/%(id)s.%(ext)s' "<url>"
```

For YouTube on their machine, yt-dlp also wants Deno installed (`https://deno.com/`). If the transcript comes back as VTT, the cleaning rules in step 1 still apply before it is saved.

Say plainly: the transcript was NOT fetched here. Do not present transcript text that was not fetched. Offer to run the watch again the moment the user uploads the video file or pastes a fetched transcript.

### 4. Final delivery — return schema

```yaml
delivered:
  answer: <the answer text, with time citations>
  transcript_path: ~/workspace/transcripts/<file>.md   # or null
  notes_path: ~/workspace/transcripts/<file>-notes.md  # or null
  frames_kept: [<workspace path>, ...]
source:
  value: <verbatim URL or path>
  platform: <youtube | vimeo | other | local or null>
method:
  transcript: <captions | transcript_api | yt_dlp_subs | local_transcription | none | ai-studio-handoff>
  transcript_language: <actually fetched or null>
  frames: <ok | none | failed> (<count> read)
  engine: local | ai-studio-handoff
not_fetched_or_seen:
  - <everything skipped or failed, with the reason>
  - <transcription gaps from the evidence return, if any: "no transcript for 12:04–12:31 — slice failed">
  - <"no speech in the video" when no_speech is true, stated as a result, not a failure>
blocked_by_vm_proxy: true | false
ai_studio_handoff: <prompt text or null>  # when the Gemini route was used
```

Every delivery ends with: the source, the language actually fetched, the method that worked, the frames actually read, and what was skipped or failed. If the user asked for a file, include its workspace path.

## Rules that never bend

- Never deliver a transcript that was not actually fetched and read from disk.
- Never present a Gemini/AI Studio observation as something Muse viewed.
- Never send anything outward (email, message, post) without the user's explicit approval for that send.
- No secrets in any file or message, ever.
- A failed step never discards the run — the delivery reports the failure, the evidence that did survive, and the exact next step that would finish the job.
