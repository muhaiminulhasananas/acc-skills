---
name: taste-distillation
description: Measure reference videos into a reusable style pack — per-luminance-zone chroma, contrast and background-share statistics, a baked 3D LUT, shot-cadence distribution, hero stills, screen-blend overlay plates, and a measurement-grounded text spec. Use when capturing the look and pacing of reference footage so it can be reproduced deterministically instead of described in a prompt.
---

# Taste Distillation

Prompting cannot deliver a grade; measurement can. In controlled tests,
escalating color direction in generation prompts barely moved measured
midtone chroma (a few units against a target in the mid-twenties) and never
reached target contrast, while applying a measured pack hit the targets in
one deterministic, free pass. The division of labor follows: **the model
supplies content, motion, and lighting structure; the pack supplies color
and rhythm.** Color words in a generation prompt are worse than useless —
they push the render away from the neutral base the grade needs. Say so in
the prompt: "Colour: none. Render neutral. Grading is applied afterwards."

Detailed measurement recipes, thresholds, and failure data are in
`references/measurement-playbook.md`. Read it before implementing.

## What a style pack contains

```text
stylepacks/<genre>/
  grade.json      measured color statistics (zones, contrast, background)
  cadence.json    every detected shot boundary + derived distribution
  look.cube       33^3 LUT for Resolve or ffmpeg lut3d
  spec.json       text description grounded in the measurements
  grounding.txt   the measured facts fed to the describing model
  stills/         full-res frames from the longest shots (conditioning)
  plates/         screen-blend overlay elements lifted onto black
  props/          optional minted 3D meshes
  pack.json       manifest: provenance, versions, reference list
```

One pack per named genre/look. Never silently reuse measurements from one
reference set for another look, and distinguish a measured zero (valid data)
from an absent field (not measured) in every schema and report.

## Workflow

### 1. Curate references
Pick clips that actually share the look; one off-look clip poisons every
statistic. Note rights: measuring references to reproduce a *grade and
pacing* is analysis; redistributing the footage or its recognizable frames
is a rights question — keep reference media out of shipped artifacts unless
licensed. Record provenance (source, duration, resolution, fps) in the manifest.

### 2. Mask the interface before measuring
Screen-recorded references carry static furniture — letterbox bars, status
bars, like icons, counters, burned-in captions. Unmasked, black bars inflate
shadow weight and a red heart skews chroma toward magenta. Two signals
separate furniture from footage: **temporal variance** (footage moves,
interface does not) for measurement masking, and **temporal median edge
energy** (chrome edges survive in the median frame; moving content averages
to mush) for detecting UI columns to crop. Expect to keep roughly two-thirds
of pixels on typical screen recordings. Validate the mask visually on a few
frames before trusting statistics from it.

### 3. Measure color correctly
- **Chroma by luminance zone, not globally.** Color identity usually lives
  in one luminance band (split-toning); a global offset cannot represent it.
  Use L* zone edges such as `[0,15,35,55,75,100]` and always print the whole
  curve — endpoints are near-neutral by construction, so reporting only
  darkest/lightest zones mislabels a strong midtone cast as "uniform".
  Signature example: violet at L*25 (a* about +25, b* about −18), neutral at
  both ends.
- **Median + MAD, never mean + std, for chroma.** Real reference chroma is
  strongly right-skewed; mean-based targets have overshot by roughly 3x.
- **Contrast is std(L*)**, not white-minus-black (which is ~100 on almost
  any real footage and discriminates nothing).
- **Background share is first-class:** record the share of pixels below
  L*10. No moment of the distribution sees lifted blacks; a grade can score
  excellent error/contrast while the frame is muddy grey-purple. This single
  statistic catches that failure.
- Mind units: OpenCV Lab differs by dtype (float32: L* 0–100, signed a*/b*;
  uint8: L* 0–255, a*/b* biased +128). Mixing conventions reports chroma
  errors in the hundreds. Convert once, explicitly, and unit-test the ranges.

### 4. Measure cadence with an adaptive threshold
Shot-boundary detector thresholds are material-dependent: high-contrast
action cuts hard; moody footage hides cuts under a fixed threshold. Sweep
descending thresholds in **one decode pass** with shared frame statistics,
and take the highest threshold that still recovers at least ~90% of the shots
the most sensitive setting finds — biasing toward real cuts over noise.
Reject thresholds implying an absurd cut rate (over ~100 cuts/minute);
continuous camera moves trip detectors every frame. Store every boundary
plus the distribution (mean, median, percentiles, variance) — rhythm
variance is part of the look, not noise around the mean.

### 5. Bake the LUT carefully
- A LUT encodes a per-pixel RGB function only. Anything distribution-
  dependent (histogram matching, percentile anchors) must be reduced to
  constants **before** baking, or it silently measures the uniform LUT grid
  instead of the footage.
- Use **offset** chroma transfer per zone, not affine scaling: affine divides
  by source spread and overshoots, in one measured case flipping b* sign
  against target; offset cut chroma error roughly threefold.
- Out-of-gamut checks must convert Lab to linear sRGB by hand; library
  Lab-to-RGB conversions clamp internally and report a false 0% out-of-gamut
  (a real case measured over 80% by hand). Gamut compression is expensive
  (several times runtime) for identical error in tests — make it opt-in.
- Validate the baked LUT by applying it to held-out reference frames and
  re-measuring: zone chroma, contrast, background share. A LUT that cannot
  reproduce its own references will not grade new footage.

### 6. Extract stills and overlay plates
Hero stills come from the longest shots (stable, representative) at full
resolution, UI-masked/cropped. Plates are the reference's graphic vocabulary
— flares, streaks, glitch fragments — lifted onto black so they screen-blend
without keying. Two traps, both observed on real material:
- Absolute brightness/chroma thresholds fail on bright references (selecting
  most of the frame, including a recognizable face). Select by percentile
  (about the top 3%) and reject any plate covering more than ~22% of frame.
- Rank plates by **separation** (peak energy over median energy), not raw
  brightness; brightness ranking promotes washed-out frames and buries the
  black frame with one intense flare that is the actual signature.
Mask before scoring, or burned-in typography becomes a perfect plate of
someone else's title card.

### 7. Ground the text spec in measurements
Feed the measured facts into the describing model's prompt before asking for
a description; ungrounded, vision models report "neutral, no apparent grade"
on footage with a strong measured cast. Ban hedging vocabulary (`varied`,
`mixed`, `dynamic`, `some`, `often`, `neutral`) — a generator cannot render
"varied lighting" — and enforce the ban in code with re-asks per field,
keeping the least-hedged answer after N attempts rather than failing the
run; prompt-only bans leak regularly. State the caveat to the user: a spec
grounded in measurements is not an independent check on them.

## Provider and cost boundaries
Measurement itself is local, deterministic, and free — no API key, and a pack
can be regenerated instead of backed up. Any provider step (vision-model
spec generation, generation, 3D minting) requires explicit user authorization
for that run, credentials supplied through the environment (never pasted in
chat or committed), and a dry-run mode that exercises plan/manifest without
spending. An ambiguous provider timeout is never auto-retried as a new paid
job; inspect the original request first.

## Anti-patterns
| Don't | Why |
| --- | --- |
| Tune against synthetic test footage | Real footage overturns synthetic conclusions |
| Trust mean error alone | Low MAE coexists with lifted, muddy blacks — check background share |
| Mean/std chroma targets | Right-skewed data; overshoots ~3x |
| Endpoint-only zone reporting | Ends are neutral by construction; the cast lives midtone |
| Describe the look and stop | Spec is for content/structure; pack carries color |
| Merge two genres into one pack | Measurements contaminate each other silently |

## Verification gate
- [ ] References curated, provenance recorded, one look per pack
- [ ] UI masked/cropped and mask visually validated before statistics
- [ ] Whole zone curve printed; median/MAD; contrast as std(L*); background share recorded
- [ ] Cadence sweep adaptive, single-pass, absurd cut rates rejected
- [ ] LUT validated on held-out frames; out-of-gamut measured without clamping
- [ ] Plates percentile-selected, coverage-capped, separation-ranked, masked
- [ ] Spec grounded, hedge-ban enforced in code; provider steps authorized or dry-run

## Deep-dive references

- `references/measurement-deep-dive.md`
- `scripts/measure.py`
