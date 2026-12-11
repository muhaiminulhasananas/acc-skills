---
name: remotion-best-practices-render
description: Use when previewing or exporting a Remotion video — Phase 4 of remotion-best-practices: open Remotion Studio for preview, render to MP4/WebM/GIF or stills with the CLI, tune concurrency and performance, and diagnose the common render pitfalls. Do NOT use to write animation or media code (use the animate and media phases) or to generate AI video footage (use the Runway connector).
---

# Render (Remotion Best Practices, Phase 4)

Preview first, render only when asked, and prove the output with frames — never by reading the code again.

## Inputs

- The composition registrations from the create phase and the finished scenes from animate and media.
- Whether the user explicitly asked for a render ("render it", "export", "give me the MP4"). Without that, preview only.
- The target: file path, format (MP4/WebM/GIF/PNG sequence), codec, quality, and which frames to check.

## Steps

1. **Preview in Remotion Studio before any render.** Run `npx remotion studio` and open the preview in the browser (use `--no-open` and open the exact printed URL when the preview must go through the parent agent's browser). Keep Studio open while working so the user can watch progress and steer. Verify that Studio loads and that the composition's video preview actually plays. If the preview cannot be opened, say so and stop — do not render blind.
2. **Render only when the user explicitly asks.** The command is `npx remotion render <composition-id> out/video.mp4`. Pass props as inline JSON or a JSON file path (`--props='{"title": "Hello"}'` — props shallow-merge over `defaultProps`). Use Remotion's bundled browser for rendering and let Remotion download or update it; do not set `--browser-executable`, `browserExecutable`, or `chromeMode` unless the user explicitly requests a different browser. For a still, run `npx remotion still <id> out/frame.png --frame=120`. For several frames in one call, run `npx remotion render <id> out/frames --frames=0,30,90 --image-format=png` and list the output folder instead of guessing filenames. If a license key is available, pass it (`--license-key=$REMOTION_PRIVATE_LICENSE_KEY`); if the user qualifies for the free license, pass `free-license` instead, and add `--is-production=false` for test renders.
3. **Choose format and quality deliberately.** MP4 H.264 (`--codec=h264`, the default) is the most compatible output; H.265 (`--codec=h265`) is smaller with less support; WebM VP8/VP9 (`--codec=vp8` / `--codec=vp9`) is web-friendly; GIF (`--codec=gif`) makes large files with limited colors; a PNG sequence (`--image-format=png --sequence`) is for frame inspection. Set quality with `--crf` and render a frame range with `--frames=0-89` when only part of the video needs checking.
4. **Tune concurrency and per-frame cost.** `--concurrency` controls how many parallel browser tabs render at once (default about half the CPU cores): raise it for CPU-bound speedups, lower it when memory-constrained. Diagnose slow renders with `npx remotion render --log=verbose <id> out/video.mp4` and compare concurrency levels with `npx remotion benchmark --concurrency=1,2,4,8`. Keep per-frame work cheap: memoize heavy computation with `useMemo` keyed on inputs that actually change (never on `frame`), animate `transform` and `opacity` rather than `width`/`top`/`left`, move one-time work (parsing data, building lookup tables) outside components or into `calculateMetadata`, and keep data props small.
5. **Verify with real frames.** After a render, check real output: open the still frames (or the first seconds of the video) and confirm the title, the timing, and the audio start are correct. Only observed frames count — a code read is never a PASS.
6. **Write the report.** Save the report to `~/workspace/test-reports/<app>-<YYYY-MM-DD>.md` with a per-flow pass/fail table (smoke, each scene's timing, console/network errors if any were observed), one-line verdict (`READY` / `NOT READY`), and the top 3 fixes.
7. **Diagnose failures from the pitfall table, not from guesses.** Flicker or elements "jumping": non-deterministic data (unseeded random, fetch races across render workers) — fix with `random(seed)`, `calculateMetadata`, or `delayRender`. Black or blank frames: bare `<video>` tag or missing `staticFile` — use `<OffthreadVideo>`. Animation looks linear in output but fine in preview: CSS transitions were doing the work in the browser — replace with frame interpolation. Element visible before its animation starts: missing extrapolation clamp. Spring feels wrong at a different fps: `fps` was not passed from `useVideoConfig()`.

## Return contract

Return to the coordinator:

- `studio:` whether the Studio preview loaded and its URL.
- `render:` the exact command run (or "not rendered — preview only"), output path, format, codec, and concurrency used.
- `verification:` which frames were actually observed and what they showed.
- `verdict:` READY or NOT READY, with the top 3 fixes if NOT READY.
- `report_path:` the saved report file.

## Rules

- Never render unless the user explicitly asked. Preview is the default.
- Never report a video as rendered, previewed, or verified unless the command actually ran or the preview actually loaded and the result was observed. In this VM there is no Remotion runtime — hand the exact commands to the parent agent or the user's machine and report only what came back.
- Never set a custom browser executable unless the user explicitly requests it.
- Never guess output filenames — list the output folder.
- A code read is never a PASS. Only observed frames prove a render.
