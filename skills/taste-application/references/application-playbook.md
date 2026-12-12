# Application Playbook (taste-application reference)

Implementation-level notes behind the SKILL.md. Provider specifics drift —
verify endpoint schemas, model IDs, limits, and prices live before any paid
run; treat remembered values as hypotheses.

## Prompt compilation
- Two inputs, kept separate until compilation: `brief` (subject, action,
  place, story beat) and `style_steer` (framing, light structure, motion,
  motif). Compiled prompt sections in order: WHAT (brief), HOW (style
  steering), GRADE ("Colour: none. Render neutral. Grading is applied
  afterwards."), TAKE SHAPE (continuous take, will be cut into N pieces of
  ~Xs, every window must stand alone), NEGATIVES (no text, no watermark, no
  UI chrome, no hard cuts inside the take).
- Validate that every compiled field actually reaches the provider request.
  A schema field that is accepted but not wired into the prompt is a silent
  no-op; test with a dry-run manifest diff.
- Generated audio: disable explicitly where the endpoint supports it, and
  verify the returned media streams — a silent-but-present audio track and
  generated music are different deliverables.

## Take planning arithmetic
- Inputs: target duration D, reference mean shot length s, generator minimum
  duration and price per second.
- Shots needed ~ D/s. Takes: group shots so each take is ~4–6s; takes =
  ceil(D / take_length). Generated seconds = takes x take_length (rounded up
  to provider increments); efficiency = D / generated.
- Example: D=10, s=0.78, 4s floor. Per-shot: 13 shots -> 13 calls, 52s
  generated, ~19% efficiency. Takes of 5s: 2–3 calls, ~13–15s, ~70–77%.
- Budget check before authorization: calls x price, plus retries headroom,
  stated to the user in currency, not credits.

## Provider platform behavior (verify live)
- Hosted 3D endpoints emit meshes, not renders; there may be no
  mesh-to-video path on the same platform. Plan local rendering.
- Hosted compose/ffmpeg endpoints may reject multiple video tracks (image
  tracks can count as video tracks): overlay compositing belongs locally.
- Time units in compose keyframes may be milliseconds where seconds are
  expected; a wrong unit returns a video 1000x too short without error.
  Probe with a 1-second test manifest in dry-run/staging.
- Frame-extraction endpoints may offer only first/middle/last; use those as
  three distinct conditioning images rather than fighting for arbitrary
  timestamps.
- DAG/workflow systems may lack loops and string concatenation: per-shot
  fan-out is authored node by node or kept local. Compile prompts locally.
- Model families differ in reference support (e.g. reference-to-video may
  exist on one product line and not its successor). Check the exact endpoint,
  not the brand.
- Endpoint ID prefixes are not uniform across providers/vendors; copy IDs
  from live docs, never construct them by pattern.
- Price/fidelity tradeoff: multi-reference endpoints can cost ~4x single-
  reference ones per second; they earn it only with many references.

## Cutting implementation
- Decode, cut, re-encode with frame-accurate seeks (input seeking plus
  re-encode, not stream copy). Keep graded shot files; timelines reference them.
- Shot-length sampler: draw from the empirical distribution (inverse-CDF on
  stored lengths) with a recorded seed; clamp to take boundaries; last shot
  absorbs remainder only within a frame or two, else report duration delta.
- Base-footage mode: detect boundaries with the distillation cadence method,
  choose every Nth segment for discontinuity, verify detected cadence of the
  assembly against target before grading.
- UI crop: temporal-median edge energy per column/row; trim past innermost
  hot line per outer band; scale-to-cover into target aspect; re-check
  background metric after crop (bars removed should move it toward pack).

## Grading implementation
- Per clip: measure masked statistics in batches of ~6 frames (memory),
  compute anchored tone mapping (match black/white anchors and contrast,
  preserve background), apply per-zone chroma offsets, write graded shots.
- Direct-measure mode vs LUT mode: direct when clip statistics are
  available; LUT for editor handoff and quick normalization. Never both.
- Verify per shot and for the assembly: background share vs pack, zone
  chroma MAE (median-based), contrast, banding (empty bins between occupied
  bins), cadence of final assembly via boundary detection.

## Overlay geometry
- Tighten plate to alpha bbox; coverage after tightening decides wash
  (<~10%: full-frame, low opacity) vs element (scale 35–70% frame width).
- Placement from seeded RNG: position within safe margins, scale jitter,
  small rotation; avoid faces/text regions when detection data exists.
- Compute final pixel geometry in code and build filter graphs from numbers;
  avoid expression-based padding that rejects negative offsets.

## 3D prop branch details
- Plate first: text-to-image single object, simple background, object >50%
  of frame, neutral color language consistent with grade-later policy.
- Multi-view fields are per-angle named inputs on current endpoints
  (front required; back/left/right/front-diagonals/top/bottom optional).
  Wrong angle labels poison reconstruction; omit uncertain views.
- Response parsing by key: model URL vs thumbnail vs PBR maps. Download and
  verify magic bytes/format before handing to Blender.
- Preserve full textured source GLB; retopology/remesh and part-split are
  derivatives with their own names and receipts. Saving a Blender scene is
  distinct from rendering it; receipts state which happened, with packed
  texture verification.
- Blender: transparent film, black world, key + rim (rim from pack peak
  chroma zone, Lab to linear sRGB), Standard view transform, explicit
  width/height/fps, no in-Blender grade.

## Resolve / NLE handoff details
- Set timeline fps before import; verify clip offsets, asset references,
  media paths, total duration against the flattened video.
- Overlay placement via API: allocate tracks above preserved content, check
  every placement immediately and again after all appends; composite mode
  integers are version-specific — verify against the installed API (a wrong
  integer silently changes blend behavior). Source-end inclusivity is also
  version-specific; verify on the target host.
- Receipt proves in-memory placement only. Save project, verify checkpoint
  file and digest, render, inspect exact output, then report delivery.
- Handoff note: measured targets, cadence distribution with variance,
  do-not list (no LUT on supplied shots, no fps reconform, no contiguous
  re-slicing), file inventory with digests.

## Failure handling
- Ambiguous provider timeout: fetch/inspect the original request; do not
  resubmit blind. Record request IDs in the run manifest.
- Output collisions: refuse and version up; never overwrite a delivered cut.
- Partial failures: keep completed takes and graded shots; resume from the
  manifest rather than regenerating paid assets.
- Every run leaves a manifest: inputs, prompts, provider request IDs,
  costs, seeds, metrics, output paths and digests.

## End-to-end chain and caching
```text
mint/distill (pack) -> [mint3d] -> generate takes -> grade -> cut ->
composite plates -> verify -> export timeline + video + manifest
```
Pack measurement stages are cached: iterating on briefs never re-measures
references. Dry-run stubs every network call while exercising plan, prompts,
track layout, and manifest. Existing-take mode skips generation entirely:
```bash
# Shape: cut existing takes against a pack, no provider calls
pipeline --genre <name> --root stylepacks \
  --takes take-a.mp4 take-b.mp4 --duration 12 --fps 30 --out out/review-v1.mp4
```
Output manifest retains actual duration plus a duration contract (requested,
actual, shortfall, overrun, cadence-target policy). Graded shot files are
kept because timelines reference them; output collisions are refused;
timeline export failures are reported, never swallowed.

## Workflow-graph templates (hosted, optional)
Clone-ready hosted workflow graphs (apply, apply-with-motion-reference,
distill, prop-3D) can encode the same contracts: compiled prompt binding
brief + style steering to every generator, explicit fps on merge, generated
audio disabled, blank required inputs, no account identifiers or example
media. Compile inputs locally from a private config (source URL, brief,
style steering / genre, references, measured grounding) — the compiler
separates WHAT/HOW/GRADE, performs no network calls, and refuses to
overwrite outputs. Validate graph wiring (input consumption, node
references, cycles) locally; that does not validate provider schemas —
verify live before any paid run. Motion-reference variants generate a
reinterpretation; they are not footage passthrough. Still-frame distill
graphs cannot measure cadence/motion; those come from local analysis.
Private compiled inputs (media URLs) are never committed.

## Interview-to-application continuity
Where a taste interview preceded the pack, carry its avoid list and mood
axes into style steering verbatim; drift between interview, spec, and prompt
is a defect to diff, not a creative choice to discover at review.

## Cost ledger
Per run: provider calls by endpoint, generated seconds, unit prices at run
time, total, efficiency ratio (used/generated seconds), retries and why.
The ledger is part of the manifest; "it cost about X" from memory is not.

## Resolve overlay placement specifics
Use injected adapter objects from an explicitly selected, versioned target;
set source-end mode to the convention verified on that host (inclusive vs
exclusive differs across versions); allocate overlapping effects on tracks
above preserved content; verify every placement immediately and again after
all appends (start, end, duration, track); composite-mode integers must
match the installed API (verify — historical values have been wrong, e.g.
Screen mode differing between builder assumptions and the verified host).
The receipt proves in-memory placement only: save the project, verify its
checkpoint digest, render, and inspect the exact output before delivery.

## Blender prop specifics
Full textured source GLB is the asset; retopology is a named derivative.
Render with explicit width/height/fps and a receipt; preserve pack-derived
rim lighting and material textures (packed images verified in the saved
scene); saving a scene and rendering it are distinct states in the receipt.
