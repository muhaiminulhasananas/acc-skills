---
name: slack-gif-creator-validate-deliver
description: Use when the GIF file exists and must be checked against Slack's limits and handed over — Phase 3 of slack-gif-creator: validate dimensions, size, frame count, duration and FPS, shrink the file if it fails, then deliver the file path plus the exact Slack upload steps. Do NOT use to decide the design (use idea) or to draw frames (use build).
---

# Validate & Deliver (Slack GIF Creator, Phase 3)

Check the GIF against Slack's real constraints, shrink it if it fails, and hand it over with the exact steps to use it. This phase never redraws — if the design itself is wrong, send it back to the idea phase with the reason.

## Inputs

- The GIF file from the build phase (path, dimensions, frame count, fps, duration, size KB).
- The animation spec's kind: emoji or message GIF.

## Steps

1. **Measure the file yourself.** Open it with Pillow and read the real numbers — do not trust the build phase's report alone:
   ```python
   from PIL import Image
   with Image.open(path) as img:
       width, height = img.size
       frames = 0
       try:
           while True:
               img.seek(frames); frames += 1
       except EOFError:
           pass
       duration_ms = img.info.get("duration", 100)
   ```
   File size from the filesystem. Duration = `frames × duration_ms / 1000`; fps = `frames / duration`.
2. **Check against the spec.** Emoji: square, 64–128 px a side (128 optimal), under 3 s, 10–15 fps. Message GIF: aspect ratio ≤ 2:1, shortest side 320–640 px, 10–20 fps. Emoji files should be tens of KB; message GIFs under ~5 MB. Write PASS / FAIL per check with the measured number next to it.
3. **Shrink if it fails, in this order** (stop at the first step that passes):
   1. Fewer frames — drop fps (20 → 10) or shorten the loop; never below 8 fps or the motion stutters.
   2. Fewer colors — re-quantize to 48 (emoji) or 64 (message).
   3. Smaller dimensions — emoji to 128×128; message GIF down one step, keeping aspect ratio.
   4. Remove near-duplicate consecutive frames (pixel difference under ~0.05% mean absolute difference).
   Re-measure after each step. If it still fails after step 4, report FAIL with the numbers and send it back to the idea phase — do not silently ship a GIF that breaks Slack's limits.
4. **Deliver the file + the upload steps.** The deliverable is the file path and exactly how to use it in Slack:
   - **Custom emoji:** Slack → workspace name → Settings & administration → Customize workspace → Emoji tab → Add Emoji → upload the file, name it (lowercase, no spaces, e.g. `pulsing-star`) → Save.
   - **Message GIF:** drag the file into the channel / message box, or use the + / attachment button → upload. It plays inline as a looping GIF.
   - Say plainly: this skill did not upload anything — there is no Slack connector here, and the user does not use Slack day to day, so the upload step is always theirs (or a teammate's).

## Return contract

Per-check PASS/FAIL table with measured numbers, the final file path, its size, and the upload steps for its kind. If it fails after shrinking, the FAIL report plus the reason, and the hand-back to the idea phase.
