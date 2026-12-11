---
name: money-printer-turbo-assemble
description: "Use when the money-printer-turbo pipeline needs its assemble phase — slicing the footage to the narration, fitting every clip to the canvas, burning in the subtitles, mixing the final audio, and rendering and verifying the finished HD video file. Triggers inside the pipeline only, after phases 2 and 3 hand over verified footage, narration, music, and captions. Do NOT use for a Remotion code-driven render (use remotion-best-practices), for an HTML-composition render (use hyperframes-cli), or for a single quick conversion with no video project around it (run ffmpeg directly)."
---

# Assemble (money-printer-turbo phase 4)

Slice the footage to the narration, burn in the subtitles, mix the audio, render the HD file, and verify it with measurements. Output is a playable video file — never a promise of one.

## Inputs

- `<run>/footage/` and `<run>/footage.md` from phase 2.
- `<run>/narration.mp3`, `<run>/bgm.mp3`, `<run>/captions.srt`, `<run>/audio.md` from phase 3.
- Format from `<run>/script.md` (default 9:16, 1080×1920, 30 fps).

## Steps

1. Slice every footage clip into segments of max 5 s, in script order, and keep only the segments the narration needs: total footage must reach narration duration + 0.1 s, then stop. Loop clips only after every unique clip has played once.
2. Fit every segment to the canvas: cover mode by default (fill the canvas, crop the excess symmetrically); contain mode only when the user asks for the full frame with black bars. Reject any segment under 480 px on the short side.
3. Render stills as video with a slow zoom (`zoompan`, about 3% per second, centred) — the FFmpeg equivalent of the original's image-motion zoom. Never hold a still frame without motion for more than 2 s.
4. Concatenate the segments with the FFmpeg filter concat and explicit per-input durations, with `setsar=1` on every input: sliced clips and `zoompan` stills carry different sample aspect ratios, and the concat filter refuses to configure without the normalization (proven in the money-printer-turbo test). Do not use the concat demuxer's `duration` directive: in this FFmpeg build it binds to the next file and shifts every segment by one (proven in the youtube-automation test notes).
5. Burn in the subtitles with the FFmpeg `subtitles` filter and a font that holds the script's glyphs (Noto Sans Bengali for Bengali, DejaVu Sans for Latin). Convert the SRT to ASS first, with PlayResX/PlayResY equal to the canvas (1080×1920) and an explicit style, and burn in the ASS file. Never burn in SRT with `force_style` at vertical resolutions: libass scales from its default 384×288 play resolution (about 6.7× at 1080×1920) and the text overflows the frame — proven in the money-printer-turbo test, where size-44 text rendered at about 300 px per line. All subtitle text must be in one script per line: Latin words inside a Bengali line render as tofu boxes with Noto Sans Bengali, so translate or transliterate them first (proven in the youtube-automation test notes). Split long cues into short lines in the SRT (about 15–20 Bengali characters per line) so no line reaches the frame edge.
6. Mix the final audio: narration at volume 1.0, music at 0.2 with a 3 s fade-out. Render with libx264, AAC 192k, BT.709 colour tags, 30 fps, to `<run>/video.mp4`.
7. Verify with `scripts/check_render.py`: file exists and is non-empty, duration within 0.5 s of the narration duration, dimensions match the brief, video codec is h264, an audio stream is present through the whole duration, and `captions.srt` parses with one cue per script section. Read frames at the start, middle, and end and confirm the subtitles are visible and legible. Write `<run>/render.json` with the measured values and the frame-check notes.

## Composition

- remotion-best-practices owns programmatic composition; hyperframes-cli owns HTML composition. This phase uses plain FFmpeg and does not re-teach either framework.
- claude-code-video-toolkit owns the design rules (colour by act, one data accent, contact-sheet critique) when a render needs a design pass.

## Return contract

- `video.mp4`: a real, playable file; duration within 0.5 s of the narration duration; dimensions match the brief; audio present throughout; subtitles burned in and legible on the checked frames.
- `render.json`: measured duration, dimensions, codecs, audio presence, subtitle check, frame-check notes, ffmpeg command used.
- `status`: `ready` only when `check_render.py` passes and the frames were read; otherwise `failed` with the exact failing check named.

## Rules that never bend

- Never render without verified footage, measured narration, and parsed captions.
- Never claim a render passed without `check_render.py` passing and frames actually read.
- Never use the concat demuxer's `duration` directive in this FFmpeg build.
- Never burn in a subtitle line that mixes scripts in a way the chosen font cannot draw.
- Never ship a video whose duration is shorter than the narration — a cut-off last word is a failed render, not a short video.
- Never upscale a rejected low-resolution clip into the timeline.

## Example

Input: 6 footage clips (37.4 s), narration 30.8 s, captions 4 cues, 9:16. Output: `video.mp4` (1080×1920, 30 fps, libx264 + AAC, 30.9 s), `render.json` (`check_render: PASS`, duration 30.9 s vs narration 30.8 s, audio present 0–30.9 s, 4/4 cues parsed, frames at 2 s / 15 s / 28 s read: subtitles visible and legible). A second run where the render comes out 2 s short returns `failed` with "duration 28.8 s vs narration 30.8 s" and the phase re-runs with the coverage fixed, not shipped.
