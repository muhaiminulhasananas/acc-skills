---
name: taste-application
description: Generate or reuse footage against a distilled style pack and cut a finished piece — plan longer takes from the reference cadence, generate neutral, grade with measured targets, cut at the measured rhythm, weave existing footage, composite overlay plates, optionally mint and render 3D props, export an editable timeline, and verify the result numerically. Use when making a video in a captured style or supplementing existing footage.
---

# Taste Application

The second half of the pipeline: `taste-distillation` measures references
into a style pack; this skill generates against that pack and cuts the
result. The governing split, established by measurement: **the model
supplies content, motion, framing, and lighting structure; the pack supplies
color and rhythm.**

Deep implementation notes — provider platform behavior, grading math,
overlay geometry, Resolve/Blender handoff — are in
`references/application-playbook.md`. Read it before building or running a
pipeline.

## Inputs and authorization
- A style pack (grade, cadence, LUT, spec, stills, plates) for one genre.
- A **brief** (what happens: subject, action, place) kept strictly separate
  from **style steering** (how it looks: framing, light structure, motion).
  Merging them leaks style words into the scene ("teal" becomes a teal
  object) and subject words into the grade. Compile both into the prompt
  explicitly; a disconnected schema field does not affect a model.
- Provider generation is paid and outward: it runs only with the user's
  explicit authorization for that run, credentials from the environment,
  and a dry-run first that produces labeled placeholders and a manifest.
  Existing completed takes can be cut with zero provider calls — prefer that
  path when footage already exists. Never auto-retry an ambiguous provider
  timeout as a new paid job; inspect the original request first. Verify
  current endpoint fields, model IDs, and prices against the provider before
  promising any of them; they drift.

## Generate takes, not shots
Matching a sub-second cadence with one generation per shot is economically
absurd and editorially wrong. Worked numbers: a reference averaging 0.78s per
shot against a generator with a 4-second floor turns a 10s piece into about
12 calls and 48 generated seconds for 10 used (~21% efficiency), stitched
from unrelated clips. Grouping shots into ~5s takes: about 3 calls, 13
generated seconds, ~77% efficiency, and consecutive shots that belong
together because they came from one generation — the way editors roll a
longer take and cut inside it.

Tell the model the shape explicitly, or it renders a slow locked-off push
and six cuts inside it read as a stutter:

> "Filmed as ONE continuous take with no hard cuts inside it. It will be cut
> into 6 pieces of roughly 0.8s in the edit, so framing, subject, and light
> must keep changing throughout — any 0.8s window has to stand alone as its
> own shot."

Generation prompt rules:
- **Zero color language.** Add "Colour: none. Render neutral. Grading is
  applied afterwards." The pack's grade needs a neutral base.
- **Local, checkable rules beat global ones.** "Backgrounds pure black and
  unlit; subjects blowing toward white" works; "extreme contrast" does not.
- Condition on hero stills from the pack where the endpoint supports
  reference images/video; multi-reference fidelity is what premium endpoints
  charge for — do not pay it when conditioning on a single still.

## Cutting rules
- **Re-encode, never stream-copy.** Stream copy cuts only on keyframes; at
  sub-second mean shot length that rounds every boundary to the nearest GOP
  and destroys the rhythm the pipeline exists to preserve.
- **Sample shot lengths from the reference distribution**, not its mean, so
  the cut inherits rhythm variance instead of flattening to even clips.
  Seed the sampling so a cut is reproducible.
- **Supplementing existing footage: use its own shot boundaries.** Slicing a
  base video contiguously and playing the pieces in order reassembles the
  original — every "cut" lands mid-shot and is invisible (measured: a
  20-shot assembly registering only 12 detected cuts). Detect real
  boundaries and take every Nth so consecutive picks are discontinuous; this
  moved measured cadence from 1.29s to 0.83s against a 0.78s target.
- **Duration is a cadence target, not an exact runtime**, unless the user
  requires exact: complete shots may land shorter or longer; do not duplicate
  clips or pad to hit a number. Report requested vs actual duration,
  shortfall/overrun, and warn on differences of a frame or more. If exact
  runtime is required, inspect the receipt and revise or reject the cut.
- **Crop capture-app UI from borrowed footage.** Screen-recorded base
  footage carries like buttons, counters, and comment bubbles; temporal
  variance masks keep them because chrome animates. Use temporal-median edge
  energy to find fixed chrome, trim past the innermost outlier in each outer
  band (letterbox edges are flat black, so walking in from the edge stops
  immediately), and scale-to-cover rather than pad when portrait source lands
  in a landscape cut — padding poisons the background metric with pure-black bars.

## Grading rules
- **Direct measurement beats a baked LUT when you have the clip:** measure
  it, match lightness distribution, apply per-zone chroma. Reserve the LUT
  for editors and new material normalization.
- **Anchor, do not histogram-match, when the clip's histogram differs from
  the reference's.** Forcing a mostly-black generated clip onto a busy
  reference histogram lifts the background out of black (background
  preservation collapsed to ~26% vs ~69% anchored, while error and contrast
  still looked excellent). Default to anchored tone.
- **Batch frames small.** Grading dozens of frames at once can OOM; single
  digits per batch is safe. Watch Lab units by dtype (see distillation).
- Delivered shots are already graded: the pack LUT is a normalizing LUT for
  new material. Applying it to supplied shots double-grades them.

## Overlay plates
A glow plate is a few percent covered by construction; composited at frame
size it reads as a sticker. Tighten each plate to its alpha bounding box
first (coverage rises to a usable range), choose wash vs element by coverage
(diffuse plates stretched full-frame at low opacity; concentrated ones scaled
to roughly 35–70% of frame width and placed), and vary placement/scale/
rotation per shot from a seeded RNG so no two stamped shots share a mark.
Resolve element geometry in code, not filter expressions: pad operations
reject negative offsets and cannot pad below input size, so an oversized or
off-frame element kills the whole filter graph.

## 3D props branch (optional)
- Generate a clean single-object plate first (simple background, object over
  half the frame); lifting meshes from reference stills — collages, wide
  shots, burned-in graphics — produces sculpted noise. The extra plate costs
  little and decides usable vs discarded.
- Multi-view inputs are named per-angle fields on current endpoints, not a
  list; inventing list fields silently degrades to single-view. A wrong angle
  label is worse than omitting the view. Verify the live schema.
- Address returned assets by key, not position: responses carry thumbnails
  alongside model URLs, and taking the first URL eventually downloads a PNG
  where a mesh was expected. Request PBR maps or the mesh lights like
  cardboard. Keep the full textured source mesh; retopology is a separately
  named derivative, never a replacement.
- Render locally (Blender or a dependency-light rasterizer) to close the
  loop: hosted 3D endpoints emit meshes, not video, so a minted prop cannot
  re-enter a hosted video graph directly. Once rendered to frames it is
  footage and every downstream stage handles it. In Blender: black world,
  transparent film, key plus rim light (rim color derived from the pack's
  peak-chroma zone), Standard view transform, no grading in Blender — tone
  mapping before the grade compounds.

## Verify, then believe
Check distribution shape, not just averages, against the **pack**:
- `background`: share below L*10 vs the pack's figure — not vs the source
  clip, which may be blacker than any reference.
- `chroma_mae`: per-zone a*/b* error using the median, matching how targets
  were measured.
- `contrast`, black point, white point.
- `banding`: empty L* histogram bins *between* occupied ones; total empty
  bins misleads on legitimately dark clips.
- `cadence`: detected mean shot length and variance vs the reference.
Plus visual inspection full-screen: UI chrome, plate stickers, double
grading, and watermark/text artifacts are visible defects metrics miss.

## Editable handoff
Always ship an editable timeline beside the flattened video (FCPXML and/or
CMX3600 EDL referencing the individual graded shot files, which must be kept
for that reason). Validate the export: clip offsets equal the running sum of
prior durations, every reference resolves to a declared asset, every media
path exists, total matches the video. Set project frame rate before import
in the NLE — timelines lock fps on creation and conform cadence silently.
Include a handoff note with measured targets, the cadence distribution
including variance, and an explicit do-not list (including "do not re-apply
the LUT to supplied shots"). A completed render is not creative approval;
preserve source assets and versioned checkpoints, and record saved paths
separately from in-memory receipts. Refuse output collisions rather than
overwriting previous versions.

## Anti-patterns
| Don't | Why |
| --- | --- |
| One generation per shot | ~21% efficiency, unrelated clips |
| Color words in the prompt | Measured not to work; ruins the neutral base |
| Stream-copy cuts | Keyframe boundaries destroy sub-second rhythm |
| Contiguous base-video slicing | Reassembles the original; cuts invisible |
| Trust hosted compose to overlay | Verify track support; composite locally if rejected |
| Ship on error metric alone | Add background-share and visual checks |
| Auto-retry ambiguous paid submissions | Double-spend risk; inspect first |

## Verification gate
- [ ] Brief and style steering separate; prompt color-free and take-shaped
- [ ] Provider run explicitly authorized, dry-run first, schema/prices verified
- [ ] Cuts re-encoded, distribution-sampled, seeded; UI chrome cropped
- [ ] Grade anchored where histograms differ; no double-grading
- [ ] Metrics vs pack (background, chroma, contrast, banding, cadence) + visual pass
- [ ] Editable timeline validated; duration contract reported; versions preserved

## Deep-dive references

- `references/engine-and-contracts.md`
- `scripts/plan_and_verify.py`
