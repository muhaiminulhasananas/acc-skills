# Taste Distillation: Measurement Deep Dive

## The core finding, with numbers

**Prompting cannot deliver a grade. Measurement can.** Measured on
real footage: three paid generations with escalating colour
direction moved midtone a* from +1.9 → +2.8 → +0.3 against a +24.9
target, and contrast never left ~19 against a 34.7 target. Applying
a measured pack to the same footage hit chroma MAE 1.88 and contrast
33.7 in one deterministic pass, for free. The split: **the model
supplies content, motion, and lighting structure; the pack supplies
the look.** Colour words in a generation prompt cost money and push
the render away from the neutral base the LUT wants. State it in the
prompt: "Colour: none. Render neutral. Grading is applied
afterwards." (Application detail lives in taste-application.)

Activate when capturing the look of reference clips, building a
repeatable look, minting assets from references, or reproducing a
grade and pacing — any request whose alternative answer is
"describe the style in a prompt".

## Pack layout and genre isolation

```text
stylepacks/<genre>/
  grade.json      measured colour statistics
  cadence.json    every detected shot boundary + derived distribution
  look.cube       33^3 LUT; drag into Resolve as a node LUT
  spec.json       VLM description, grounded in the measurements
  grounding.txt   the measured facts fed to the VLM
  stills/         full-res frames from longest shots (conditioning)
  plates/         screen-blend overlay elements lifted onto black
  props/          minted GLB meshes
  pack.json       manifest (version, inventory, provenance)
```

Keep each named genre in its own pack. Measurements from one genre
must never be silently reused for another — a pack that quietly
inherits another look's numbers produces confident, wrong grades.
A measured zero is valid data; distinguish it from an absent field
everywhere (manifest, grounding, verification): "background share
0%" and "background not measured" demand opposite responses.
`mint` is pure numeric analysis — no network, no key, deterministic —
so a pack can be regenerated rather than backed up; record reference
identities/hashes in the manifest so regeneration is verifiable.

## Running it

```bash
pip install -r scripts/requirements.txt        # local: numpy, opencv-headless,
                                               # scenedetect[opencv], requests, trimesh
python mint.py --genre <name> --refs a.mov b.mov c.mov   # offline, no API key
python distill.py --genre <name>                          # one VLM call
```

Provider work is separately authorized: live requirements
(`fal-client>=0.13.0` — older releases lack
`subscribe(client_timeout=...)` and would misreport job acceptance),
credentials, and explicit `TASTE_FORGE_ALLOW_LIVE=1`.
`TASTE_FORGE_DRY_RUN=1` / `--dry-run` stubs every network call: plan,
prompts, track layout, and manifest are exercised, credentials are
not read, no jobs submitted, placeholders are labelled. Never infer
a workflow was saved from a local endpoint name; use provider-side
workflow/request evidence. An ambiguous provider timeout is not
retried as a new paid job — inspect the request first.

`mint` flags: `--genre`, `--refs`, `--root` (default `stylepacks`),
`--lut-size` (default 33), `--strength`, `--frames-per-ref`,
`--max-stills`, `--no-mask-ui`. `distill` flags: `--genre`, `--root`,
`--max-stills`, `--props/--no-props`, `--dry-run`, `--verbose`.

## Colour measurement that survives contact with footage

### Chroma by luminance zone, not globally

Colour identity usually lives in one luminance band; a global a*/b*
offset mathematically cannot represent split-toning. Measure inside
zones with L* edges `[0, 15, 35, 55, 75, 100]` (five zones, centres
7.5/25/45/65/87.5). A real signature: violet at L*25 (a* +24.9,
b* −17.5), near-neutral at both ends. Reporting only darkest and
lightest zones calls that a "uniform cast" — **always print the
whole curve**, and require a minimum pixel count per zone (64)
before trusting its statistics; sparse zones report as unmeasured,
not as zero chroma. Hue naming for reports maps the a*/b* angle to
a 30° wheel (magenta, warm pink, amber, yellow-green, green,
teal-green, cyan, steel blue, blue, violet, periwinkle violet,
orchid) — a label for humans, never an input to the math.

### Median + MAD, never mean + std

Chroma in reference sets is strongly right-skewed: on one reel, mean
midtone chroma was 36.9 against a median of 17.5, so a mean-based
LUT pushed colour ~3x harder than the material warranted. Use
median for location and MAD-derived sigma for spread throughout —
including verification, where comparing a mean against median
targets reports a definition mismatch as an error.

### Contrast is std(L*), not white minus black

White−black range is ~100 on almost any real footage and
discriminates nothing. Contrast = std(L*); black/white points are
percentile anchors, reported separately.

### Background share is first-class

Record the share of pixels below L*10. No moment of the distribution
can see it: a clip can hold the right mean, std, and chroma while
its blacks lifted into grey. That is exactly how a grade scored
MAE 1.88 / contrast 33.7 on a visibly muddy purple frame. Background
share joins zone chroma and contrast in every report and gate.

### Palette and noise

Extract a small palette (k-means-style over sampled pixels) for
grounding/reporting, and estimate grain/noise from frame
differences so plates and grain synthesis match the reference's
texture rather than a default. Subsample pixels with a cap for
statistics — full-frame Lab conversion of many 4K frames is memory
and time spent for no statistical gain; batch grading frames (6 at
a time is safe; 48 OOM-killed a real process).

### Units trap

OpenCV Lab convention depends on dtype: float32 gives L* 0–100 with
signed a*/b*; uint8 gives L* 0–255 with a*/b* biased +128. Mixing
them reports chroma errors in the hundreds. Convert once, assert
ranges, and keep every statistic in float Lab.

## Masking the interface before measuring

Screen-recorded references carry static furniture — letterbox bars,
status bar, like icon, caption text. All of it lands in statistics
as if it were the look: black bars inflate shadow weight, a red
heart skews a* toward magenta. **Temporal variance separates them**:
footage moves, interface does not; no hand-tuned crop needed. On
real material this keeps ~65% of pixels. Implementation shape:
sample frames across each reference (skip edges), compute per-pixel
temporal variance, keep pixels above a variance percentile with a
minimum-keep floor, apply the mask before any statistic, and reject
outlier frames (z-score with a max-drop cap) so one anomalous frame
cannot dominate. `--no-mask-ui` exists for clean sources; using it
on screen recordings is a decision to measure the app chrome.

Caveat carried into application: animated chrome (pulsing heart,
ticking counter) has temporal variance and survives the mask, and
the mask bounding box can keep 100% of width while chrome sits in
the margin. Measurement masking and delivery cropping are different
problems; the median-frame edge-energy crop belongs to
taste-application.

## Cadence: adaptive threshold, one decode pass

The right content-detector threshold is material-dependent:
high-contrast action cuts hard enough for 30, moody material hides
cuts under it. Sweep descending thresholds `(30, 24, 19, 15, 12, 9)`
and take the **highest** that still recovers ≥90% of the shots the
most sensitive setting finds — biasing toward real cuts over noise.
Reject thresholds implying an absurd cut rate (>100 cuts/min);
continuous camera moves trip the detector every frame. Enforce a
minimum scene length in frames. Run the whole sweep in **one decode
pass** with a shared stats manager; re-decoding per threshold turns
seconds into minutes on 60fps source.

Record every shot (index, start, end, duration) plus the derived
distribution — mean, median, variance, percentiles. Rhythm variance
is part of the look: an editor (or planner) matching only the mean
produces something that reads completely differently. Merge
cadences across references by pooling shots, not by averaging
summaries. Keyframe timestamps for stills come from the longest
shots, so conditioning images represent sustained framing rather
than transitional frames. Generation durations quantize to the
provider's supported set (4–12s in the reference implementation);
plan takes against that grid instead of discovering it at submit
time.

## Overlay plates: assets, not screenshots

A still is a whole frame; compositing one puts a second picture on
top. A **plate** is the reference's graphic vocabulary (flares,
streaks, glitch fragments) lifted onto black so it screen-blends
with no keying. Three plate kinds: glow (bright saturated energy),
streak (directional smear at an angle/length/gain), grain
(synthesized at measured sigma, seeded for reproducibility).

Two traps, both hit on real material:

1. **Absolute thresholds fail.** On a bright reference, `L>55 AND
   chroma>12` selects ~90% of frame and the "plate" is the picture,
   face included. Select by percentile (~top 3%, i.e. 96.5th
   percentile of energy) and **reject any plate covering more than
   ~22% of frame**.
2. **Rank by separation, not brightness.** Share-of-bright-pixels
   ranks a washed-out frame top and a black frame with one intense
   flare — the actual signature — near the bottom. Score
   `p99.5(energy) / median(energy)`.

Mask before scoring: burnt-in typography is bright, saturated, and
high-contrast, so unmasked runs yield perfect plates of someone
else's title card. Feather selections so edges blend; write RGBA
with alpha from energy; tighten to the alpha bounding box at
application time (coverage 4% → 15–35%) so size control belongs to
the caller. Coverage is measured and recorded per plate; a plate
without a coverage number cannot be placed intelligently.

## Grounding the VLM spec

Feed measurements into the system prompt before asking for a
description. Ungrounded, a VLM reports "no apparent colour grading,
neutral" on footage with a +24.9 a* cast; grounded, it describes
the cast correctly and infers secondary accents independently.
Grounding text states zone chroma curve, contrast, background
share, cadence distribution, palette, and noise — facts, with
provenance, from this genre's references only.

Ban hedging words (`varied`, `mixed`, `dynamic`, `various`,
`inconsistent`, `some`, `often`, `sometimes`, `likely`, `neutral`,
`clinical`, `several`, `a mix of`, `ranging from`, `generally`,
`typically`, `or `) — a model cannot render "varied lighting".
**Enforce the ban in code, not just the prompt**: it was violated in
roughly one run in three. Re-ask per field with the violations
named, keep the least-hedged answer after N attempts rather than
failing the run. Validate the returned JSON structurally (balanced
object extraction, required keys, list-valued keys are lists) and
retry with a stricter suffix when parsing fails. Pick stills for
the VLM by detail score, capped by `--max-stills`. Caveat to state
to the user: once grounded in measurements, the spec is no longer
an independent check on them.

Spec schema discipline: required keys always present, list keys
always lists, no hedging, every claim either measured or clearly
structural (framing, motion, lighting geometry) — colour claims in
the spec describe the pack for humans; generation prompts stay
colour-free.

## LUT baking gotchas

- A LUT encodes only a **per-pixel RGB function**. Anything
  distribution-dependent (histogram matching, percentile anchors)
  must be reduced to constants *before* baking, or it silently
  measures the uniform LUT grid instead of the footage.
- `cv2.cvtColor(LAB2RGB)` **clamps internally**, so an out-of-gamut
  test using it reports 0%. Convert Lab→linear sRGB by hand (D65
  white point, XYZ matrix); a real measurement was 83.3% OOG.
- **Offset chroma transfer, not affine.** Affine divides by source
  σ and overshoots — on real footage it flipped b* to +11.6 against
  a −17.5 target. Offset took MAE 6.23 → 2.13.
- Tone: anchor endpoints rather than full CDF matching when source
  and reference histograms differ in shape (see application:
  background preservation 69% anchored vs 26% CDF on a 68%-black
  clip). Bake with the anchored constants.
- Gamut compression cost 3.8x runtime for identical MAE. Opt-in.
- LUT size 33^3 default; strength scales the transfer before
  baking. Identity grid + transfer per node; write `.cube` with a
  title naming genre and strength. Verify by applying the LUT to
  reference frames and re-measuring zone chroma/background/contrast
  against targets.

## Module map (what each piece owns)

| Module | Owns |
|---|---|
| `mint` | CLI: refs → grade/cadence/LUT/stills/plates + report |
| `distill` | Grounded VLM spec, hedge enforcement, optional prop minting |
| `taste.frames` | Probe, frame sampling, stills export, UI mask, outlier rejection, UI-safe crop |
| `taste.grade` | Lab stats, zones, palette, noise, transfer, LUT bake, clip grading |
| `taste.cadence` | Shot detection sweep, distribution, take planning, duration quantization |
| `taste.plates` | Glow/streak/grain plates, coverage, tightening |
| `taste.pack` | Pack paths, manifest, inventory, archive |
| `taste.assemble` | Cut/concat/normalize/weave/overlay (application side) |
| `taste.timeline` | FCPXML/EDL export, rational fps, drop-frame timecode |
| `taste.render3d` | Turntable rendering (Blender or software rasteriser) |
| `taste.falapi` | Provider boundary: dry-run, live opt-in, uploads, endpoints |

## Anti-patterns

| Don't | Why |
|---|---|
| Tune against synthetic test footage | Cost four wrong conclusions on one project; real footage overturned every one |
| Trust MAE alone | 1.88 MAE looked like success on a visibly broken frame |
| Mean/std for chroma | Right-skewed; pushes ~3x too hard |
| Compare only endpoint zones | Both ends near-neutral by construction |
| Describe the look and stop | Spec is for content/structure; pack is for colour |
| Reuse another genre's measurements | Silent cross-contamination of looks |
| Treat absent field as measured zero | Opposite responses required |

## Verification gate

- Zone curve printed whole; background share, contrast, cadence
  distribution recorded with provenance.
- Mask kept-pixel share sane (~65% on screen recordings); plates
  ≤22% coverage, ranked by separation.
- LUT re-applied to reference frames re-measures within tolerance.
- Spec hedge-free, schema-valid, grounded in this genre's numbers.
- Pack manifest complete; regeneration from recorded refs
  reproduces the pack. Handoff: taste-application, or `look.cube`
  to a colourist directly.
