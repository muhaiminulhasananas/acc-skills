---
name: slack-gif-creator-idea
description: Use when starting a Slack GIF, when the request is an idea or a few words, or when a user-uploaded image needs interpreting — Phase 1 of slack-gif-creator: decide emoji vs message GIF, pin the subject, the motion concept, and the palette, and settle whether an uploaded image is used directly or only as inspiration. Do NOT use to draw frames (use build) or to check the finished file (use validate-deliver).
---

# Idea (Slack GIF Creator, Phase 1)

Turn a loose request into a one-page animation spec the build phase can execute without guessing. Nothing is drawn here — this phase only decides.

## Inputs

- The user's request, in their words ("a star pulsing", "animate this image", "a GIF of a cat waving for Slack").
- A user-uploaded image, if any. Ask nothing extra — decide from the request whether it is used directly or as inspiration (see below).
- The kind, if the user said it: custom emoji or message GIF. If they did not say, decide from the use: a reaction / emoji name → emoji; a channel message / something to share → message GIF.

## Steps

1. **Fix the kind and the numbers.** Emoji: 128×128, under 3 s, 10–15 fps, 48 colors. Message GIF: ~480×480, aspect ratio ≤ 2:1, 10–20 fps, 48–128 colors. Write the numbers down — the build phase must not re-decide them.
2. **Pin the subject in one line.** What is on screen, exactly: "a 5-pointed gold star on dark navy", "the uploaded photo of the cat, cropped square". If the request is vague ("something fun"), pick the most literal reading and say so in the spec — never build two versions to hedge.
3. **Pick ONE motion concept** from the build phase's catalog (pulse, bounce, spin, shake, fade, slide, zoom, burst — combinations of two at most, e.g. bounce + spin). Name the motion, the range (e.g. scale 0.85 → 1.15), and the easing (ease-in-out by default). A GIF with three motions at once reads as noise — one motion, done well.
4. **Fix the palette.** Two to four colors, each with a hex value and a role (background, subject, outline, accent). Dark outlines on light shapes, light outlines on dark shapes. If the brand has a palette (brand-guidelines brand sheet), read it and use those colors — do not invent a competing palette.
5. **Settle an uploaded image.** If the user uploaded one, decide from their words: "animate this" / "use this" → use directly (crop/resize to the frame, keep its colors); "like this" / "something like this" → inspiration only (take its colors and subject, draw from scratch). If the words do not settle it, default to inspiration and say so — redrawing is safer than mangling their photo. Never invent a photo that was not uploaded.
6. **Write the spec.** One short block, in this order: kind + numbers, subject, motion + range + easing, palette with hexes, image handling, output file name. The build phase reads this block and nothing else — if a decision is missing from the spec, it is not decided.

## Return contract

The animation spec block (kind, numbers, subject, motion, palette, image handling, output path). No frames, no code, no file yet.

## Example

User: "a GIF of a cat waving for Slack" (no image uploaded, no kind stated).

- **Kind:** message GIF — it is for sharing in a channel, not a reaction emoji. Numbers: 480×480, 15 fps, 2 s (30 frames), 128 colors.
- **Subject:** a simple orange cat face, drawn from scratch, one paw raised.
- **Motion:** slide + wave — the paw rotates ±20° with a sine wave (one wave per second), `ease_in_out`; the head stays fixed.
- **Palette:** orange `#F2994A` (cat), cream `#FFF3E0` (muzzle), dark brown `#4E342E` (outline), white background.
- **Image handling:** no upload — drawn from scratch.
- **Output:** `~/workspace/slack-gifs/waving-cat.gif`.
