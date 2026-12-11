---
name: review-publish
description: "Use when a video render exists and must be checked before anyone sees it, when a finished video has a visible or audible fault to diagnose and fix, or when the user asks to publish a finished video — quality gates first, fixes second, publish only with explicit approval. Do NOT use for generating new footage or audio, or for composing scenes from scratch — those are earlier phases' jobs."
---

# Review & Publish (Video Toolkit, Phase 5)

Your job: prove the render is good, fix what is not, and publish only when the user says so. You generate no new footage and no new audio except a re-take a fix requires. You return a verdict, a fix list, and — only after approval — a publish receipt.

## What you receive

The render file (or the preview, if the render could not run here), `project.json`, `design.md`, `sync-cues.json`, the audio manifest. The critique caps at 3 rounds.

## Step 1 — Diagnose before fixing

When a video has a fault, find it first; never fix by guessing:

1. `ffprobe -v quiet -print_format json -show_format -show_streams <file>` — duration, resolution, fps, codecs, audio streams present.
2. Watch the reported stretch, or extract stills across it. Name the fault precisely: frozen frames (identical frames > 1 s), motion that stops dead, audio out of sync (by how many seconds, and where), music over voice, text clipped or misspelled, a wrong face, a stray logo.
3. If the fault is in a generated clip, the fix is a re-roll (max 2 per clip, from the generate-assets budget) or a cut — not a filter.

## Step 2 — The QC gates (all must pass)

| Gate | Check | Pass bar |
|---|---|---|
| Layout | Text at or above the phone floor (28 px at 1080p, 2.6% of the short side); one left edge for titles; no orphan word on a third line | Zero violations |
| Still-stretch | No frozen stretch longer than 1 s; every held scene has a next action on a narrated word | Zero stretches |
| Loudness | Voice audible over music in every scene; music at 10–20% under voice | Voice clear in a spot-listen of every scene |
| Sync | Every cue in `sync-cues.json` lands on its movement (measure, do not eyeball) | Every cue within 0.1 s of its movement |
| Numbers | Every number spoken matches the number on screen and its source | Zero mismatches |
| Faces | Every animated face is the same person throughout the clip | Zero wrong faces |
| Text | Every on-screen word spelled exactly as the script; Bengali letterforms intact | Zero errors |

Run the gates in this order. A gate that fails stops the round — fix it, re-render the affected scenes, and re-run the gates on the new render.

## Step 3 — Contact-sheet critique (max 3 rounds)

1. Tile one settled frame per scene into a contact sheet and look at it. Critique with the design rules: act fields, one accent, five type sizes, one dominant thing per scene, no decorative shapes.
2. Fix the top three findings only. Render, look again. Three rounds at most — after round 3, ship the best render and list the remaining flaws plainly instead of looping.
3. Record each round: what was found, what was fixed, what remains.

## Step 4 — Publish (approval gate, never skipped)

Publishing is a separate step from finishing. It needs the user's explicit approval, naming the destination and the video, every time:

- **YouTube:** the original's `youtube_upload.py` needs a one-time browser OAuth login; metadata auto-fills from `project.json`. Do not start the OAuth flow without approval, and never paste credentials in chat.
- **Social (TikTok, Instagram, Facebook, X, Threads, LinkedIn, Pinterest, Bluesky):** the original lists a third-party Upload-Post add-on (account + API key, hosted). the user does not want Instagram or Facebook connected. No social publish happens from this skill without his explicit per-use approval and the account already connected by him.
- **Website embed:** hand over the platform export (web-optimised MP4/WebM from compose-render) plus the exact embed snippet; deployment goes through Vercel, the user's preferred host.
- After publishing, return the receipt: destination, URL or ID, privacy setting, and the file it came from. A publish with no receipt did not happen.

## Verdict — set project phase

- **complete:** all gates pass, critique round done, render verified (`ffprobe` duration and dimensions match the brief, file non-empty).
- **complete with known flaws:** gates pass except listed flaws the user accepted in writing; flaws are named in the report.
- **not complete:** a gate still fails after 3 critique rounds — state which gate, what was tried, and what is needed next. Never present a failing render as finished.

Update `project.json` phase to `review` while checking and to `complete` only on a pass verdict.

## Return contract

Return exactly this, nothing else:

- **verdict:** complete / complete with known flaws / not complete.
- **gates:** one line per gate — pass or fail, with the evidence (measurement, still time, or file).
- **critique_rounds:** rounds used (of 3), top three findings per round, what was fixed.
- **fixes[]:** each fix with the file changed and the re-verification result.
- **known_flaws[]:** anything still wrong, named plainly.
- **publish:** "not requested", "approved — receipt …", or "blocked — …" with the reason.
- **render_file:** path to the final MP4 and its `ffprobe` verification.

## Rules

- Never present a render as finished when a gate fails.
- Never publish, upload, post, or message without explicit approval naming the destination and the video.
- Never loop past 3 critique rounds.
- Never claim a fix works from the command that was run — re-watch the repaired stretch or re-run the gate.
- Real people in the video stay internal unless every person in it agrees to a public post. No customer names, hostnames, secrets, or internal URLs on screen.
- A failed step never discards the run: record what was tried, what failed, and what is needed next.
