---
name: clean
description: "Use when a video-transcript-downloader run has fetched raw captions on disk: turn SRT/VTT or API segments into a clean paragraph or timestamped text, decode entities, dedupe repeated lines, and verify the result before it is delivered. Never invent transcript text."
---

# Clean (Video Transcript Downloader, Phase 3)

Your job: turn the raw captions the fetch phase saved under `/tmp` into clean text, and prove the result is real before anyone delivers it. You fetch nothing and contact no video site.

## What you receive

The fetch return per video: `raw_path` (API segments JSON, `.vtt`, `.srt`, pasted `.txt`,
or similar), `language_fetched`, `caption_kind` (human/auto), `route` (`A` | `B` | `C`),
and the scope flags `timestamps` and `keep_brackets`.

## Steps

### 1. Read the raw file — from disk, in full

- Read the whole file with `muse.read`. Never clean from a snippet, a summary, or memory.
- If `raw_path` is null or the file is missing/empty, return `status: failed` with `error: "no raw captions to clean"` — do not proceed, do not invent.
- Parse by format: `.srt` — drop index numbers and ` --> ` timing lines, keep cue text. `.vtt` — drop `WEBVTT`, `Kind:`/`Language:` headers, ` --> ` lines, cue settings (`align:`/`position:`/`size:`/`line:`), and inline timestamps like `<00:00:00.000>`. API JSON — use each segment's `text` and `offset`. **`.txt` (Route C paste-back)** — one caption line per line, saved verbatim by the fetch phase; the cleaner reads it as plain lines with no timing info.

### 2. Clean, in this order

Use the bundled cleaner — `scripts/clean_subs.py` (original code written for this skill; it does not copy the GitHub original's script, but implements the same cleaning ideas: dedup, bracket strip, entity decode):

```bash
python3 <skill-dir>/scripts/clean_subs.py --in /tmp/vtd-<id>/raw.vtt --out /tmp/vtd-<id>/clean.txt
python3 <skill-dir>/scripts/clean_subs.py --in /tmp/vtd-<id>/raw.vtt --out /tmp/vtd-<id>/clean.txt --timestamps
python3 <skill-dir>/scripts/clean_subs.py --in /tmp/vtd-<id>/raw.vtt --out /tmp/vtd-<id>/clean.txt --keep-brackets
# Route C paste-back (pasted text, one caption line per line):
python3 <skill-dir>/scripts/clean_subs.py --in /tmp/vtd-<id>/pasted.txt --out /tmp/vtd-<id>/clean.txt
```

What cleaning does, and what it must never do:

- **Collapse whitespace** and join segments into one paragraph (default) or one `[mm:ss] line` per segment (`--timestamps` only when the user asked).
- **Strip HTML-ish tags** (`<...>`), curly-brace cues (`{...}`), and music notes (`♪`).
- **Strip bracketed cues** (`[Music]`, `[Applause]`) by default; keep them only with `--keep-brackets`.
- **Decode HTML entities**, including double-encoded ones (`&amp;#39;` → `'`), up to 2 passes, stopping when stable. Leave out-of-range numeric entities (`&#9999999;`) untouched — never guess a character.
- **Dedupe repeated caption lines:** drop a line identical to the previous one; if a line starts with the previous line, keep only the new suffix; if it contains the previous line, remove the repeated part. Auto-captions repeat constantly — without this the paragraph is unreadable.
- **Never add, reword, summarise, or "fix" the words.** Cleaning removes noise; it does not write new sentences. A word that is not in the captions does not appear in the output.

### 3. Verification gate — the result must earn delivery

Check all four; any failure fails the run for that video:

1. **Non-empty:** cleaned text is not empty. Empty after cleaning → `status: failed`, `error: "empty transcript from subtitles"`, and the temp files are deleted. (This matches the original's own behaviour — its tests assert exactly this.)
2. **Sane size:** word count is plausible for the video length (roughly 100–200 words per minute of video; if the video length is known and the count is off by more than 3×, flag `size_suspicious: true` and say so — do not silently deliver).
3. **No invention:** spot-check 3 lines against the raw file — each must appear verbatim (modulo whitespace/entity decoding) in the raw captions. If any line cannot be found, the cleaning is wrong: fix the cleaner call, never edit the text by hand. For Route C paste-back, the spot-check runs against the pasted file — and the delivery must record the source as `pasted_by_user`, because the text was typed/copied by the user, not fetched from the platform.
4. **Language matches:** the cleaned text is in `language_fetched`. If it is clearly another language, report the actual language instead of the requested one.

### 4. Hand off

Write the cleaned text to `/tmp/vtd-<id>/clean.txt` (and `clean-timestamped.txt` when timestamps were requested). Do not write the final deliverable — the deliver phase saves it to the workspace. Delete nothing yet; the deliver phase deletes temp files after saving.

## Return schema

Return exactly this per video, no extra prose:

```json
{
  "video_id": "<id>",
  "status": "clean | failed",
  "clean_path": "/tmp/vtd-<id>/clean.txt",
  "word_count": 1234,
  "segment_count": 87,
  "language": "en",
  "caption_kind": "human | auto",
  "size_suspicious": false,
  "spot_check_passed": true,
  "error": "<decisive error line or null>"
}
```

## Rules that never bend

- Every delivered line must trace to the raw captions on disk. If you cannot trace it, it does not go out.
- An empty cleaned transcript is a failed run, never a short transcript.
- Never "improve" the wording, never summarise here — that is the deliver phase's job, clearly labelled as a summary, not as transcript.
