---
name: money-printer-turbo-footage
description: "Use when the money-printer-turbo pipeline needs its footage phase — passing the rights gate, then matching video clips or stills to the script's search terms with enough total duration to cover the narration. Triggers inside the pipeline only, after phase 1 hands over a script and search terms. Do NOT use for downloading someone else's video to keep or re-upload (out of scope by policy), for footage with no script to match (run phase 1 first), or for AI-generated footage from a prompt (use claude-code-video-toolkit with Runway, credits and approval first)."
---

# Footage (money-printer-turbo phase 2)

Pass the rights gate, then match footage to the script: enough clips, in the right order, covering the narration with a safety margin. Output is a footage list with licences, never a download of someone else's work.

## Inputs

- `<run>/script.md` and `<run>/terms.md` from phase 1.
- The measured narration duration from phase 3 when it already ran; otherwise the phase-1 target length, marked as an estimate.
- The user's own footage files, when he supplied any.

## Steps

1. Run the rights gate first, before any search or download: for each planned source, state the rights basis — user's own file, openly licensed (licence named), or licensed generation route. A source with no rights basis is removed from the plan and the removal is recorded. A rights STOP ends this phase.
2. Check the stock connections: Pexels, Pixabay, and Coverr each need the user's own free API key. When a key is absent, record `not connected` for that source with the exact signup step and continue with the sources that are available. Never fake a search result.
3. Search one term at a time, max 3 searches per term: prefer clips whose aspect matches the output format, reject clips under 480 px on the short side, and record each candidate's source, URL, duration, resolution, and licence. Take the file URL from the provider API response, never guess a storage path — a guessed Wikimedia hash path returns an error page, not the file. Check candidates visually with a contact sheet before selecting: a title and a duration do not show that a clip is a talking head, and a 9:16 centre crop makes a talking head worse.
4. Match clips to script sections in order: one clip per section at minimum, longest matching clip first per source so the same source video does not repeat in the opening and the middle.
5. Check coverage: total selected footage duration must reach the narration duration + 0.1 s safety margin. When it falls short, search the next term, reuse a clip only after every unique clip has played once, and record the reuse.
6. Download the selected clips into `<run>/footage/` (stock downloads through the provider API only, never a rip of a video page), verify each file exists and plays with `ffprobe`, and write `<run>/footage.md` (clip, section, source, URL, licence, duration, resolution, file path).

## Composition

- video-downloader owns the rights gate (own content or openly licensed material only) and the blocked-extraction rule: a blocked fetch is reported as blocked, never worked around.
- claude-code-video-toolkit owns AI-generated footage through Runway (credits checked first, approval before spend).
- video-db-skills owns searching inside an existing video library when the pipeline reuses the user's own footage.

## Return contract

- `footage.md`: one row per selected clip (section, file, source, URL, licence, duration, resolution); coverage total vs narration duration + 0.1 s; every `not connected` source listed with its unblock step; every rights removal listed with its reason.
- `<run>/footage/`: the downloaded or copied clip files, each verified with `ffprobe`.
- `status`: `ready` only when coverage is met with verified files; otherwise `blocked` with the exact missing piece named (rights, connection, or coverage).

## Rules that never bend

- Never search or download before the rights gate passes for that source.
- Never use another creator's video, watermark, or music as footage.
- Never present a search that did not run as a result. A `not connected` source is a gate, not a failure to hide.
- Never reuse a clip before every unique clip has played once, unless the coverage check forces it and the reuse is recorded.
- Never accept a clip under 480 px on the short side, and never upscale a rejected clip into the timeline.
- Never download from YouTube: extraction is blocked in this VM for some fetches, and a rip is out of scope by policy.

## Example

Input: ShopExample medicine script, 5 terms, narration 30.8 s. Output: `footage.md` — 6 clips from Wikimedia Commons (pharmacy shelves 7.2 s, medicine bottles 6.1 s, delivery rider 8.4 s, Dhaka street 5.9 s, doorstep handover 4.8 s, title card still 5.0 s rendered as a Ken Burns clip), each with CC licence and source URL recorded, coverage 37.4 s against 30.9 s required, `not connected`: Pexels, Pixabay, Coverr (no keys set up — signup steps listed). A second run with a term that returns only another creator's re-uploaded video returns that candidate removed with the reason recorded and the term searched again.
