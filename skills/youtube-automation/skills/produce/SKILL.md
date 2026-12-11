---
name: youtube-automation-produce
description: "Use when the youtube-automation pipeline needs its produce phase — turning an approved script into a real video file: narration audio, visuals, assembled MP4, and captions. Triggers inside the pipeline only, after phase 2 hands over a script and claims ledger. Do NOT use for a single video edit with no channel workflow around it (use claude-code-video-toolkit), for animating a website (use frontend-design), for downloading or reusing someone else's video (out of scope by policy), or for a video with no script (run phase 2 first)."
---

# Produce (youtube-automation phase 3)

Turn a script into a real MP4. Output is a playable video file plus captions — never a promise of a video.

## Inputs

- `<run>/script.md` and `<run>/claims.md` from phase 2.
- Channel visual style (colours, fonts, logo use) from the channel profile.
- Narration voice and language.

## Steps

1. Generate the narration from the script text with spoken-audio or generate_podcast, in the channel voice and language; refuse to continue when no usable narration exists, unless the user confirms intentional silence with a written reason.
2. Generate the visuals with claude-code-video-toolkit (Runway footage, AI images, or the local slideshow route), one visual per section, matching the script beat.
3. Compose the scenes with remotion-best-practices (frame-based, deterministic rendering), laying narration, visuals, and captions on the timeline.
4. Render the MP4 with FFmpeg and verify it plays end to end (duration matches the script, audio present throughout, captions in sync).
5. Write the video to `<run>/video.mp4` and captions to `<run>/captions.srt`, and record the production evidence (voice, visual sources, render log) in `<run>/production.md`.

## Composition

- spoken-audio owns narration files and voice notes; generate_podcast owns multi-voice narration.
- claude-code-video-toolkit owns the brief-to-MP4 production (script, footage, voiceover, music, render, quality check).
- remotion-best-practices owns programmatic composition and deterministic rendering.
- video-db-skills owns video search and indexing when the pipeline reuses existing media.

## Return contract

- `video.mp4`: a real, playable file; duration within 10% of the script target; audio present in every section.
- `captions.srt`: captions synced to the narration, in the video language.
- `production.md`: voice used, visual sources per scene, render log, and a `simulated` flag — `simulated: true` when any asset is a placeholder, a stand-in, or missing; a simulated video can never pass review.
- `status`: `ready` only for a real file; otherwise `simulated` with the exact missing piece named.

## Rules that never bend

- Never assemble a video without usable narration, unless the user confirmed intentional silence in writing.
- Never mark a placeholder or slideshow stand-in as a finished video — label it simulated and stop.
- Never use another creator's footage, music, or images; every asset is generated, licensed, or the channel's own.
- Never present a render that was not watched end to end as verified.

## Example

Input: ShopExample 6-minute Bengali script, voice "Bengali male, calm", style "clean, green accent". Output: `video.mp4` (6:04, audio throughout), `captions.srt` (Bengali, synced), `production.md` (voice: spoken-audio Bengali narration; visuals: 4 AI images + 2 Runway clips + 1 slideshow section; render log clean; `simulated: false`). A second run with no narration available returns `status: simulated` with "narration missing" and stops.
