---
name: fal-ai-media
description: Generate and edit AI media through fal.ai — text-to-image and image editing, text/image-to-video, text-to-speech, and video-to-audio — choosing models by speed, fidelity, and cost. Use when the user wants an image, clip, voiceover, or sound generated or transformed with AI. Confirm the currently available models and pricing before committing to a run.
---

# fal.ai Media Generation

fal.ai hosts many media models behind one API/MCP surface. The skill is not
"call the endpoint" — it is picking the right model tier for the job,
writing a prompt that survives the model, and not spending video money on a
draft that a still image could have approved.

## Choose by job, then by tier

- **Image**: fast models for drafts, variations, and layout exploration;
  high-fidelity models for final assets, text-in-image, and brand work.
  Editing (image-to-image) when composition must be preserved — product
  shots, character consistency, style transfer.
- **Video**: text-to-video for new scenes; image-to-video when the first
  frame must match an approved still (the reliable path for product and
  character work). Longer, higher-resolution, audio-synced models cost
  multiples more — earn them with an approved storyboard.
- **Audio**: text-to-speech for narration (check language/voice fit with a
  short sample first); video-to-audio for ambience/effects matched to
  picture; music generation where licensing terms fit the use.

Model names, limits, and prices change often. Discover what is currently
available through the connected tools/docs rather than reciting a list from
memory, and state the expected cost before an expensive run.

## Workflow

1. **Pin the brief**: subject, style, aspect ratio, duration/resolution,
   where it will be used, and what "good" looks like. One reference image
   beats three adjectives.
2. **Draft cheap**: generate stills or short low-res clips, several seeds.
   Select direction before spending on fidelity.
3. **Refine the winner**: edit/upscale the chosen draft, or animate the
   approved still. Change one variable per iteration (prompt, seed, model)
   so you know what helped.
4. **Check the output like an editor**: hands/faces/text artifacts, brand
   colours, audio sync, loop points, safe margins for captions.
5. **Deliver with provenance**: file, model, prompt, seed/settings, and cost,
   so the result is reproducible and licensable questions can be answered.

## Prompt craft

Describe subject, action, environment, lighting, camera/framing, and style
in that order; keep one clear focal subject per generation. For video, add
motion explicitly ("slow push-in", "hair moves in wind") — models otherwise
invent camera work. Negative prompts help where supported, but rewriting
positively ("empty street") beats forbidding ("no people") on many models.
Text in images: keep it short, quote it exactly, and verify spelling in the
output; regenerate rather than accept near-miss lettering.

## Cost discipline

Estimate before generating: images are cheap, video seconds are not, and
retries multiply. Batch drafts at low settings, cap attempts per concept,
and confirm with the user before a run that is an order of magnitude above
the drafts. Upload source media through the provider's storage flow; never
expose API keys in prompts, filenames, or shared links.

## Rights and safety

Only transform media the user has rights to; do not generate deceptive
likenesses of real people or pass AI output off as documentary footage.
Check the model's licence for commercial use before delivering client work.

## Example

"Launch teaser for our app": draft 6 stills (fast image model, 16:9) →
pick composition → high-fidelity render → image-to-video, 5 s, slow
push-in → TTS voiceover sampled first at one sentence, then full line →
assemble, check caption-safe area, deliver with settings and total cost.

## Pitfalls

- Starting at maximum quality/duration; you pay final prices for exploration.
- Prompting a scene with five subjects and blaming the model for mush.
- Accepting garbled in-image text because the rest looks great.
- Losing the seed/prompt, making the approved result unreproducible.

## Verification gate

Output inspected at full size (not thumbnail), brief requirements checked
one by one, cost and settings recorded, licence fit confirmed for the
intended use.

## Deep reference

See `references/deep-reference.md` for worked examples, decision tables, edge cases, and verification procedures that expand this skill.
