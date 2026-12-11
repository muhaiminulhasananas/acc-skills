---
name: compose-render
description: "Use when a video project's assets and audio exist and the scenes must be built and rendered: compose in Remotion, HyperFrames or moviepy, apply the video-design rules, prepare media with FFmpeg, preview, and render the MP4 only after the user approves. Do NOT use for generating footage, recording voiceover or music, or publishing a finished video — those are other phases' jobs."
---

# Compose & Render (Video Toolkit, Phase 4)

Your job: build the scenes from the shot list, the asset manifest, and the audio manifest — then render an MP4. You generate no new footage and no new audio. You return a verified render report, or a preview plus the exact render command when the render cannot run here.

## What you receive

`project.json`, `assets/manifest.json`, `public/audio/scenes/manifest.json`, `VOICEOVER-SCRIPT.md`, `design.md` if one exists. Scene lengths come from the audio manifest in frames (`ceil(duration_s × fps)`); never re-estimate them.

## Route first — pick the composition tool

| Need | Tool | Rules live in |
|---|---|---|
| Long-form, design-heavy video (sprint review, product demo, explainer) | **Remotion** (React, `Series` + `Sequence`, frame-based) | `remotion-best-practices` |
| HTML-composition video (animated cards, kinetic type, template-driven promo) | **HyperFrames CLI** (`npx hyperframes`) | `hyperframes-cli` |
| Sub-30 s spot, or deterministic text on AI footage (news plate, lower third, caption, price callout) | **moviepy 2.x + PIL** (single `build.py`) | This file, "moviepy patterns" below |
| One-off file work (trim, concat, resize, compress, burn subtitles) | **FFmpeg directly** | This file, "FFmpeg prep" below |

Never apply one framework's rules to another: Remotion's frame rules do not govern a HyperFrames composition, and moviepy's `VideoFileClip` is not Remotion's `OffthreadVideo`.

## Before building — the prerequisites gate

Run the gate and record the result; a failed gate stops the build, it never gets worked around with a substitute:

- `ffmpeg -version` — FFmpeg 8.1 is present in this VM. If it is absent, stop and report.
- Remotion/HyperFrames: Node 24 is present in this VM. HyperFrames also needs Chrome — run `npx hyperframes doctor --json` first; if Chrome is missing, `npx hyperframes browser ensure` downloads the pinned build. If the browser cannot be obtained here, say so plainly and deliver the checked composition — never pretend a render ran.
- moviepy: Python with `moviepy`, `Pillow`, `matplotlib` (the original installs them with `uv sync`). If a dependency is missing, report it and hand over the install command.

## Design — the video-design rules

These hold whatever the design source says, because they come from how video is watched, not from taste:

- **Colour follows the story.** Two or three fields at most; a field changes only at an act turn, never every scene. Neighbouring fields differ in lightness (light, mid, dark), not only hue. Fields meet with a hard cut — content may fade, the ground never cross-fades.
- **One data accent.** The brand colour goes on the thing the narration names (the bar, the line, the number) and nowhere else. Everything else is ink or one neutral step. Never a tint of the ground.
- **Type.** Five sizes per video, decided once. At 1080p: display 200–260, figure 112–132, title 64–72, label 32–36, note 28. Phone floor is 28 px at 1080p. One family, two weights at most. A title is two lines at most, broken by hand at the phrase — count it: ~32 characters a line at display size on 1920 px. Numbers in tabular figures so a counting number does not jitter.
- **Layout.** One left edge for every title in the video (the same x in every scene). One dominant thing per scene. No row of identical tiles — use one shape with stops, a sentence, or a reveal on the narration. No gradients, glows, drop shadows on things at rest, glass panels, or decorative shapes. Footnotes: one line, note size, bottom left.
- **A ground from the subject.** When a flat field reads dull, draw the subject's own structure (a calendar's week grid, a chat's message column, a spreadsheet's cells) as hairlines in the field's ink at 10–16%. Never noise, stock imagery, blobs, or a generated background.
- **Charts.** Flat area fill at 15% or less, square columns, no legend on a single series, 3–7 gridlines or none. The accent lands on the narrated bar on its word. Every number on screen comes from the data file, and every number the narration says is checked against it.
- **Transitions.** An act change is a hard cut, or `wipe()` when a moving edge helps; never a cross-fade between fields. Effect transitions (glitch, light leak, zoom blur) are a brand choice, not a default — record one in `design.md` if used.
- **Motion.** Every change on screen lands on the word that names it, so a held scene always has a next action. In Remotion, all motion derives from the frame number — no `Math.random()`, `Date.now()`, `setTimeout`, or CSS transitions; clamp every `interpolate()` unless overshoot is intentional.
- Write the decisions into `design.md`: a field per act, ink, the one accent, the five type steps, the ground, rules turned off with a reason.

## moviepy patterns — deterministic text on AI footage

AI models cannot render text reliably, so text goes on with PIL, never inside a generated frame:

```python
from moviepy import VideoFileClip, ImageClip, CompositeVideoClip
bg = VideoFileClip("ltx_hero.mp4").without_audio()
# text rendered to a transparent PNG via PIL, cached by content hash —
# moviepy 2.x TextClip(method='label') clips ascenders and descenders, so never use it.
caption = ImageClip("text_cache/intro_title.png").with_duration(bg.duration).with_position(("center", 880))
CompositeVideoClip([bg, caption], size=(1920, 1080)).write_videofile("captioned.mp4", fps=30, codec="libx264")
```

- **Lower third:** semi-transparent bar (`ColorClip`, RGB tuple, opacity 0.75) plus name and title as PIL images.
- **Busy footage:** a semi-transparent navy tint (`ColorClip`, opacity 0.55) between video and text.
- **Audio mix:** music ducked to 0.22 under voiceover, 0.5 s fade-in, 1.5 s fade-out; per-scene voiceover files placed at absolute start times (audio-anchored timeline).
- **moviepy 2.x names:** `subclipped` (not `subclip`), `with_duration` / `with_start` / `with_position` (not `set_*`), `with_effects([...])` for fades. Always set `size=(W, H)` on `CompositeVideoClip`. Call `.without_audio()` when only the visual is wanted.

## FFmpeg prep — assets into the edit, and the master out

- **GIF to MP4 (Remotion-compatible):** `ffmpeg -i input.gif -movflags faststart -pix_fmt yuv420p -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2" output.mp4`
- **Demo to 1080p/30fps:** `ffmpeg -i raw.mp4 -vf "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=30" -c:v libx264 -crf 18 -preset slow -c:a aac -b:a 192k -movflags faststart public/demos/demo.mp4`
- **Speed to fit a scene:** speed = source seconds ÷ scene seconds; `setpts=(1/speed)*PTS` for video, `atempo=speed` for audio (chain `atempo=2.0,atempo=2.0` past 2×). Constant speed only — Remotion `playbackRate` must be constant too.
- **Trim:** re-encode (`-ss` + `-t` with `libx264`/`aac`); stream copy (`-c copy`) silently drops frames when the seek point misses a keyframe.
- **Quality table:** master CRF 18 / slow, production 20–22 / medium, web preview 23–25 / fast, draft 28+ / veryfast.
- **Platform exports from the master** (`out/video.mp4`): YouTube CRF 18 slow, AAC 192k 48 kHz; Shorts/Reels/TikTok vertical 1080×1920 padded; X/Twitter CRF 24, max 1280×720, `-fs 15M`; LinkedIn CRF 22; web embed CRF 26, 1280×720, `+faststart`. Verify each export with `ffprobe` before handing it over.

## Preview before rendering

- Open the preview (Remotion Studio, HyperFrames Studio, or a still render of affected frames) and confirm it loads before any render.
- **Render only when the user explicitly asks** ("render it", "export", "give me the MP4") or when the brief-plan phase already recorded approval to render. Passing checks alone is not a reason to render.

## Return contract

Return exactly this, nothing else:

- **render_file:** path to the MP4, or "not rendered here" with the exact render command and the reason.
- **verification:** `ffprobe` output — file non-empty, duration_s, resolution, fps — matched against the brief; plus the stills or contact sheet actually looked at.
- **design_file:** path to `design.md`, with the act fields and the one accent named.
- **exports[]:** platform files produced, each with its `ffprobe` check.
- **known_flaws[]:** anything visible in the preview that is not yet fixed.
- **needs[]:** any `[NEED: ...]` asset that blocked a scene.

## Rules

- Never claim a render ran here. A code read is never a PASS; only a verified output file counts.
- Never render merely because checks pass — preview first, wait for approval, then render.
- Never invent assets. Missing logos, photos, audio, or fonts are flagged `[NEED: ...]`.
- Preserve user changes. If the user edited the project outside the conversation, build on the edits.
- Durations in frames: `fps × seconds`, never magic frame counts, so the video stays correct if the frame rate changes.
