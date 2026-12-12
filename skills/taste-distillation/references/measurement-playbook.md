# Measurement Playbook (taste-distillation reference)

Concrete recipes behind the SKILL.md summary. Numbers below are starting
points measured on real reference material; re-derive them per corpus and
record what you used in the pack manifest.

## Frame sampling
- Decode each reference once; sample frames at a fixed stride (e.g. every
  6th frame at 30fps = 5 samples/sec) for color statistics, full rate only
  for shot-boundary detection.
- Exclude the first and last ~0.25s of each clip (fades, end cards) and any
  frame whose mean L* is within 2 of black or white extremes (flash frames,
  fades) unless the look is genuinely built on them — record exclusions.
- Weight clips by duration or equally? Equal weight per clip prevents one
  long reference dominating; duration weight matches screen time. Choose,
  document, and stay consistent across grade and cadence.

## UI masking details
- Temporal variance mask: per-pixel variance across sampled frames; static
  furniture sits near zero while footage moves. Threshold relative to the
  frame's variance distribution (e.g. below the 20th percentile = static),
  then intersect with "not pure letterbox" so genuinely still scenes are not
  fully masked. Typical keep rate on screen recordings: ~60–70% of pixels.
- Temporal median edge method (for crop detection): median frame across many
  samples, Sobel edge energy, then per-column/row energy profiles. Chrome
  columns show energy several times the interior background (observed ratios
  roughly 2–8x). Trim past the innermost hot line in each outer band; do not
  walk in from the edge, because letterbox lines are flat and cold.
- Always render the mask over 3 sample frames and eyeball it. A mask that
  eats faces or keeps captions invalidates everything downstream.

## Zone chroma computation
- Convert sampled, masked pixels to CIELAB with explicit dtype handling:
  float32 path gives L* in [0,100], a*/b* signed. Assert ranges in code.
- Zone edges `[0,15,35,55,75,100]`; per zone report pixel share, median a*,
  median b*, MAD of each. Zones under ~1% pixel share are unreliable: report
  them flagged, do not let them drive the LUT.
- Contrast = std(L*) over masked pixels. Also record p1/p50/p99 of L*,
  black point (p0.5), white point (p99.5), background share (L* < 10),
  highlight share (L* > 90).
- Skew check: compare mean vs median chroma per zone. Ratio far from 1
  confirms median targets; log the ratio in grade.json for auditability.

## Cadence sweep details
- Content-detector score per frame pair (histogram/edge difference). Sweep
  thresholds descending (e.g. 40, 35, 30, 25, 20, 15, 10 in detector units)
  in one decode pass sharing per-frame statistics.
- Selection rule: highest threshold recovering >= 90% of the shot count at
  the most sensitive threshold, subject to cut rate <= ~100/min and mean
  shot length >= ~0.25s. If no threshold qualifies, the material is likely
  continuous-motion; report cadence as unmeasurable rather than inventing it.
- Merge boundaries closer than ~4 frames (double-triggers on flashes).
- Store: boundary timestamps, shot lengths, mean/median/p10/p90, std,
  cuts-per-minute, chosen threshold, and the sweep table for reproducibility.

## LUT baking details
- Grid 33^3, `.cube` format, domain 0..1. For each grid color: convert to
  Lab, find its L* zone, apply that zone's chroma offset (target median
  minus neutral-source assumption), apply anchored tone curve (black/white
  points and contrast as constants), convert back by hand through linear
  sRGB with explicit gamut handling.
- Offset, not affine: `a*_out = a*_in + (target_a* - source_neutral_a*)`.
  Affine scaling by target/source spread overshoots and can flip sign.
- Out-of-gamut fraction measured on the hand conversion; if large, consider
  soft gamut compression as an opt-in (runtime cost several times higher,
  error unchanged in tests — hence opt-in).
- Validate: apply LUT to held-out reference frames, re-measure zone medians,
  contrast, background share; accept only if zone chroma error is small
  (order 2 units MAE) and background share within a few points of target.

## Plates details
- Energy map per candidate frame: brightness x chroma. Select pixels above
  ~97th percentile energy; connected components become plate candidates.
- Reject coverage > ~22% of frame, components touching masked UI, and
  components containing face-like structure when detection is available.
- Rank by separation = p99.5(energy) / median(energy). Keep top N with
  diversity (different source times), lift onto black, store with alpha or
  as screen-blend-ready RGB plus coverage metadata.
- Record per-plate: source clip/time, coverage %, separation score.

## Spec grounding details
- grounding.txt contains: zone table in words ("midtone violet cast,
  a* +25 b* -18 at L*25; shadows and highlights near neutral"), contrast,
  background share, cadence summary, palette hexes sampled from zone medians.
- Hedge ban list enforced by regex on model output; re-ask per field up to
  N=3, keep least-hedged. Log attempts; a spec that needed 3 re-asks is
  lower-confidence and should say so.
- Fields: palette, lighting, texture/grain, camera motion, subject framing,
  grade summary, avoid list. Each field concrete enough to render from.

## Pack manifest (pack.json)
Genre name, created-at, tool versions, reference list with digests and
durations, sampling/masking parameters, chosen cadence threshold, LUT grid
size, validation results, and which fields are measured vs absent. A pack
without provenance is a folder of numbers nobody can trust or regenerate.
