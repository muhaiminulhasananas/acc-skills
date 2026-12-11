---
name: slack-gif-creator-build
description: Use when the animation spec is set and frames must be drawn and assembled into a GIF — Phase 2 of slack-gif-creator: generate frames with PIL primitives, apply easing and the chosen motion concept, and save the GIF with Pillow only. Do NOT use to decide what the GIF shows (use idea) or to validate the finished file (use validate-deliver).
---

# Build (Slack GIF Creator, Phase 2)

Draw the frames and assemble the GIF. Everything here runs on **Pillow only** — no `imageio`, no `numpy`. If `import PIL` fails, install first with `pip install pillow` and verify the import before drawing anything.

## Inputs

- The animation spec from the idea phase: kind, numbers (size, fps, duration, colors), subject, motion + range + easing, palette with hexes, image handling, output path. Read it and follow it — do not re-decide the subject or the motion.

## Steps

1. **Set up the canvas.** One `Image.new("RGB", (width, height))` per frame, background from the spec (solid color, or a vertical gradient: interpolate top → bottom color row by row). Frame count = `round(duration_seconds × fps)`; emoji loops stay near 12 frames, message GIFs near 20–30.
2. **Draw with PIL primitives, thick and layered.** `ImageDraw` ellipse, polygon, rectangle, line — always `width=2` or higher for outlines and lines (width 1 looks choppy). Add depth: a gradient background, a larger semi-transparent shape behind the subject for glow, a smaller shape inside for detail. A plain circle is a placeholder — add a highlight, a ring, or a pattern. Stars are 5-pointed polygons (10 points, alternating outer/inner radius); hearts and snowflakes are polygon + ellipse combinations, calculated for symmetry.
3. **Animate with easing, never linear.** Progress `t = i / (num_frames - 1)` per frame, then ease it. Keep these helpers in the build script:
   - `ease_in_out(t)`: `t*t*(3-2*t)` — the default for pulse, slide, zoom.
   - `ease_out(t)`: `1-(1-t)**2` — landings and stops.
   - `bounce_out(t)`: piecewise quadratic bounce — landings.
   - `elastic_out(t)`: `2**(-10*t) * sin((t-0.1)*5*pi) + 1` — springy overshoot.
   - Sine motion for oscillation: `scale = 1 + amp * sin(2*pi*t)` — pulse and heartbeat (heartbeat: two quick pulses then a pause — reshape the sine wave instead of speeding it up).
4. **Apply the spec's motion concept.** One concept, or two at most:
   - **Pulse/heartbeat** — scale the subject 0.85 ↔ 1.15 with a sine wave; draw the subject at each scale by redrawing, not by resizing a raster (resizing every frame blurs edges).
   - **Bounce** — y position with `bounce_out` on the way down, `ease_in` (accelerating) on the fall; add squash on landing (scale y 0.85, x 1.15 for one frame).
   - **Spin/rotate** — `image.rotate(angle, resample=Image.BICUBIC)` on a separate layer, then paste; wobble = sine wave on the angle instead of linear.
   - **Shake/vibrate** — offset x/y by `sin`/`cos` of the frame index, a few px only.
   - **Fade in/out** — RGBA layer, alpha 0 → 255 (or `Image.blend` between two frames).
   - **Slide** — start off-frame, end at target, `ease_out` so it stops smoothly; `back_out` easing for overshoot.
   - **Zoom** — redraw the subject at increasing scale and crop the center (0.1 → 1.0); never upscale a small raster.
   - **Explode/particle burst** — particles with random angles and velocities, `x += vx`, `y += vy`, gravity on `vy`, alpha fading over frames.
5. **Text, if the spec needs it.** `ImageDraw.text` with Pillow's default font, or a real `.ttf` if one is available in the workspace. Center with `textbbox`. Never rely on emoji fonts — they render unreliably across platforms, and a missing glyph is a blank box.
6. **Assemble and save with Pillow only.** Quantize each frame to the spec's color count (`frame.quantize(colors=N, method=2, dither=1)`), then:
   ```python
   frames[0].save(output_path, save_all=True, append_images=frames[1:],
                  duration=int(1000 / fps), loop=0, optimize=True)
   ```
   `loop=0` means loop forever. Do not use `imageio` — it is not installed in this VM and the skill does not need it.
7. **Report the raw numbers.** Path, dimensions, frame count, fps, duration, file size in KB. Do not claim it passes Slack's checks — that is the validate phase's job.

## Drawing quality rules (never bend)

- Thicker lines (`width >= 2`), layered shapes, real contrast (dark outline on light, light on dark).
- Vibrant, complementary colors from the spec's palette — no new colors invented mid-build.
- Every frame fully drawn; a frame that reuses the previous frame's pixels without a change is a wasted frame — cut it or animate it.

## Return contract

The GIF file at the spec's output path, plus its raw numbers (path, dimensions, frame count, fps, duration, size KB). No validation verdict, no upload steps — those belong to the next phase.
