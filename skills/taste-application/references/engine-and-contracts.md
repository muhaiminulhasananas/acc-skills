# Taste Application: Engine, Contracts, and Delivery

## Execution and delivery contract

The pipeline ships as scripts; no separate project checkout is
required. Install local requirements for processing, live
requirements only for provider execution. Live uploads, submissions,
and downloads require explicit `TASTE_FORGE_ALLOW_LIVE=1` in addition
to credentials, set only for the user's authorized run. `--dry-run`
is credential-free and produces labelled placeholders. An ambiguous
provider timeout is never retried as a new paid job: inspect the
provider request before deciding whether another submission is
warranted. A local Fal reference never means a provider workflow was
saved; raw media, signed provider responses, and project files stay
out of version control.

Existing completed takes need no provider calls:

```bash
python scripts/pipeline.py --genre example --root stylepacks \
  --takes media/take-a.mp4 media/take-b.mp4 --duration 12 --fps 30 \
  --out out/review-v1.mp4
```

`--duration` is a **best-effort cadence target**, not an exact
runtime. Complete shots may produce a shorter or longer edit; the
assembler does not duplicate clips or add padding to meet the
target. The manifest retains actual `duration` and adds
`duration_contract` (requested/actual seconds, shortfall, overrun,
`cadence_target` policy); differences of at least one output frame
are warned explicitly. No exact-duration mode exists: when exact
runtime is required, inspect the receipt and revise or reject the
cut before delivery. Graded shot files are retained because the
editable FCPXML/EDL reference them; output collisions are refused
and timeline export failures reported. A completed render is not a
saved editor project or creative approval: preserve source assets
and versioned checkpoints before/after live edits, and record the
saved path and digest separately from the in-memory timeline receipt.

Full chain: mint → distill → (mint3d) → apply → forge → verify.
Stages 1–3 are cached, so iterating on briefs never re-measures.
`pipeline.py` flags: `--genre --root --refs --brief --style-steer
--duration --fps --base-video --base-ratio --takes --take-len
--prompt --prop --source --tier --remint --no-distill --dry-run
--out`.

## Division of labour, enforced in prompts

The model supplies content, motion, framing, lighting structure;
the pack supplies colour and rhythm (measured — see
taste-distillation). Two separate flags carry the two axes:
`--brief` (what happens: subject, action, place) and
`--style-steer` (how it looks: a per-run nudge on the pack's spec —
"push the teal harder", "longer lens", "less grain"). Merging them
leaks style words into the scene ("teal" becomes a teal object) and
subject words into the grade. The generation prompt contains zero
colour language and says so: "Colour: none. Render neutral. Grading
is applied afterwards." The model responds to local, checkable rules
("backgrounds pure black and unlit; subjects blowing toward white")
far better than global ones ("extreme contrast").

Prompt assembly order: structure/motion from spec + take shape,
then brief, then avoid list. Nothing about colour or contrast —
deliberately, per the measured conclusion.

## Generate takes, not shots

One generation per shot is economically absurd: a reference
averaging 0.78s/shot against a 4-second endpoint floor turns a 10s
piece into 12 calls, 48 generated seconds for 10 used (21%
efficiency), and twelve unrelated clips. Grouping into ~5s takes:
3 calls, 13 generated seconds, 77% efficiency, and consecutive
shots that belong together because they came from one generation.
Tell the model the shape, or it renders a slow locked-off push and
six cuts inside it read as a stutter: "Filmed as ONE continuous take
with no hard cuts inside it. It will be cut into 6 pieces of roughly
0.8s in the edit, so framing, subject, and light must keep changing
throughout — any 0.8s window has to stand alone as its own shot."
Take length, concurrency, tier, fps, strength, base ratio, and
overlays are explicit flags (`apply.py`: `--genre --style-steer
--brief --duration --root --base-video --base-ratio --overlays
--out --concurrency --take-len --no-assemble --strength --fps
--tier --dry-run --verbose`). Shot plans record index, start,
duration, still, cuts, generation duration; generation runs on
worker threads and a failed shot is reported, never silently
dropped from the plan.

Strict local application (no provider): each source used at most
once under `--no-repeat`; frame-exact planning at explicit `--fps`
(overrides pack fps); insufficient unique material, short sources,
subframe targets, and invalid cadence are rejected before any
report is written; quantization never rounds source capacity up;
manifest order is preserved rather than reassigning short sources;
deterministic and non-mutating. Default mode may repeat a still —
know which mode you are in before promising uniqueness.

## Cutting rules

- **Re-encode, never stream-copy.** Stream copy cuts on keyframes;
  at 0.78s mean shot length every boundary rounds to the nearest
  GOP, destroying the rhythm the pipeline exists to preserve.
- **Supplementing existing footage: use its own shot boundaries.**
  Slicing a base video contiguously and playing in order reassembles
  the original; every "cut" lands mid-shot and is invisible
  (measured: 20-shot assembly registered 12 detected cuts). Detect
  real boundaries, take every Nth so picks are discontinuous
  (measured cut 1.29s → 0.83s against a 0.78s target).
- **Sample shot lengths from the reference distribution**, not its
  mean, inheriting rhythm variance instead of flattening to even clips.
- Weave generated and base material at the stated ratio; normalize
  geometry/fps by scale-to-cover (below), not padding.

## Grading rules

- **Direct measurement beats a baked LUT** when you have the clip:
  measure it, match/anchor tone, apply zone chroma (measured MAE
  1.58, contrast 34.0 vs 34.7 target).
- **Anchor, do not CDF-match, when histograms differ in shape.**
  Forcing a 68%-black generated clip onto a busy reference histogram
  lifted the background out of black: background preservation 26.0%
  (CDF) vs 69.0% (anchor), while MAE/contrast still looked
  excellent. Default to anchored tone.
- **Batch size matters**: 48 frames at once OOM-killed grading;
  6 is safe.
- Offset chroma transfer, median statistics, background-share check
  — as specified in taste-distillation.

## Provider platform behaviour (verify live; prices drift)

| Limit | Detail |
|---|---|
| No 3D renderer | fal has image-to-3d, text-to-3d, 3d-to-3d only; no 3d-to-image/video. A GLB cannot re-enter a video graph: render locally, then images-to-video |
| Compose cannot overlay | `fal-ai/ffmpeg-api/compose` rejects a second track ("Multiple video tracks are not supported"), counting image tracks as video. Composite locally with ffmpeg |
| Compose keyframes are milliseconds | Seconds are accepted and return a video 1000x too short |
| Extract-frame: first/middle/last only | No arbitrary timestamp; use the three as distinct conditioning images |
| No loops/string concat in the DAG | Per-shot fan-out authored node by node, or kept local |
| Kling 3.0 has no reference-to-video | v3 is text/image/motion-control; reference-to-video is the o3 line |
| Prefixes not uniform | `bytedance/* tripo3d/* meshy/* minimax/* openai/*` have no `fal-ai/` prefix; `kling-video veo3.1 flux-* hunyuan-3d ffmpeg-api` do |

Endpoint picks (recheck current metadata and pricing before any
paid run): reference→video `bytedance/seedance-2.5/reference-to-video`
(~$0.473/s @720p, up to 50 mixed refs) vs
`fal-ai/kling-video/o3/pro/reference-to-video` (~$0.112/s) — Seedance
earns ~4x on multi-reference fidelity, not on a single still.
Image→3D `fal-ai/hunyuan-3d/v3.1/pro/image-to-3d` ($0.375, up to 8
views) vs `tripo3d/h3.1/image-to-3d` ($0.20); text→3D equivalents;
retopology `fal-ai/hunyuan-3d/v3.1/smart-topology` ($0.75) vs
`tripo3d/tripo/remesh` (~75x cheaper); part split hunyuan `part`
(FBX only) vs `tripo3d/tripo/segment`; text→image
`fal-ai/nano-banana-pro` ($0.15 flat) vs `fal-ai/flux-2-pro`
($0.03/MP). Tier selection (`--tier`) forwards explicitly to the
endpoint slot; a disconnected schema field does not affect a model
prompt — validate current endpoint fields before submission.

Provider boundary rules: dry-run stubs from endpoint schemas with
labelled placeholder URLs; live requires opt-in + key; uploads
cached by content digest under a lock; downloads validated (scheme,
redirects, 2 GiB cap); result URLs parsed by key, never position;
transient statuses (408/409/425/429/5xx) distinguished from
permanent failures, with max attempts deliberately 1 for paid
submissions unless acceptance is known; payload previews redacted.

## The 3D branch

```bash
python mint3d.py --genre <name> --from-stills 4 --retopo --render
python mint3d.py --genre <name> --prompt "a cracked chrome visor" --render
```

Flags: `--genre --root --from-stills --prompt --plate --name
--no-pbr --retopo --split --no-render --frames --size --backend
--face-count --tier --dry-run`.

- **Generate a clean plate first; do not lift from reference stills.**
  Endpoint input requirements: simple background, single object,
  object >50% of frame. Reference reels are collages with burnt-in
  graphics and produce sculpted noise. Text → plate → mesh costs
  ~$0.15 extra and is the difference between usable and discarded.
- **Multi-view is named per-angle fields, not a list**:
  `input_image_url` (front, required), `back_image_url`,
  `left_image_url`, `right_image_url`, `left_front_image_url`,
  `right_front_image_url`, `top_image_url`, `bottom_image_url`.
  Invented `input_image_urls`/`multi_view` fields degrade every mint
  to single-view while appearing to work. A wrong angle label is
  worse than omitting the view; the model trusts it.
- **Address the GLB by key, not position**: responses carry a
  thumbnail PNG and `model_urls` beside `model_glb`; first-URL
  extraction works until keys reorder, and a preview PNG downloads
  fine — nothing fails until Blender refuses it.
- **Request PBR maps** or the mesh lights like painted cardboard;
  packed textures must survive into the scene.
- **Retopologise** for editing/rigging; generated meshes are dense
  and chaotic. Retopology is a separately named derivative and
  never replaces the full textured source GLB.
- **Render locally to close the loop**: turntable frames are
  footage — grade, cut, screen as element, or upload as reference.
  Blender when available; dependency-light software rasteriser as
  default, because headless GL is the thing containers lack.

Blender handoff (`blender_prop.py --pack … --mesh … --out …
[--render dir] [--frames n] [--width 1920 --height 1080 --fps 30]
[--size …] [--receipt receipt.json]`): black world, transparent
film (composites with no keying), key + rim (key alone lets the
silhouette die against black; references ~26% pure black), rim
colour from the pack's peak-chroma zone via Lab→linear sRGB (hand
conversion; OpenCV clamps), camera fit from bounding sphere at
50mm/36mm, view transform **Standard, not AgX/Filmic, no grading in
Blender** (AgX tone-curves before the LUT; grading twice compounds).
Legacy and slotted actions both linearized. Saving a scene is
distinct from rendering it: inspect the receipt's state, packed
images, frame count, and digests. Settings/output/bounds validated
before work; render verification counts actual frames.

## Borrowed footage carries the capture app's UI

Worst delivered defect class: someone else's like button, view
counter, comment bubble shipped in the cut. `content_mask` does not
solve it and its bbox makes it worse: chrome animates, so temporal
variance keeps it; measured mask bbox kept 100% of width on three
references while chrome sat in the right margin. The separating
signal is the temporal **median**: footage averages into mush with
little edge energy; chrome at fixed coordinates keeps its edges.
Sobel energy on the median frame lights up on chrome (right column
0.23 vs interior 0.03; 0.31 vs 0.15 on another reference).

- Trim past the innermost outlier in each outer band, not inward
  from the edge: outermost lines are letterbox (flat black, zero
  energy) and chrome sits inside at 90–95% width; the naive walk
  trimmed 1% and left the like button in shot.
- Scale to cover, not pad, portrait→landscape: padding 9:16 into
  16:9 left ~60% black bars and poisoned the background metric.
  Covering loses sides — right trade for centre-framed material.

## Overlay plates are elements, not washes

A glow plate is ~4% covered by construction; composited at frame
size it is a small bright dot mid-shot — a sticker, visible in a
delivered cut as an unexplained blob.

- Tighten each plate to its alpha bbox first: coverage 4% → 15–35%,
  size control to the caller.
- Wash vs element by coverage: diffuse (<10% after tightening)
  stretched full-frame at low opacity; concentrated scaled to
  35–70% of frame width and placed.
- Vary placement/scale/rotation per shot from a seeded RNG:
  reproducible, but no two stamped shots share a mark. One plate in
  one spot every Nth shot reads as a watermark.
- Resolve geometry in Python, not ffmpeg expressions: `pad()`
  rejects negative offsets and cannot pad below input size, so an
  oversized/off-frame element kills the whole filtergraph.
- `forge.py` controls: `--genre --takes --out --root --base-video
  --base-ratio --overlays --overlay-every --overlay-opacity
  --duration --strength --no-grade-base --width --height --work
  --take-len --fps`. Output collisions refused; work directory
  retained for editable timeline references.

## Verify, then believe

Check distribution shape, not just moments (`verify.py --genre
--root [--source] [--no-cadence] [--json]`, tolerances for
background/chroma/contrast/cadence):

- `background`: share below L*10 vs the **pack's** figure — not the
  source clip's (a 68%-black generated source is blacker than any
  reference in a 24–55% band; "preserve source blacks" demands the
  wrong thing and excuses a lifted grade).
- `chroma_mae`: per-zone a*/b* error using the **median**.
- `contrast`, `black_point`, `white_point`.
- `banding`: empty L* histogram bins *between occupied ones* —
  total empty bins fails legitimately dark clips.
- `cadence`: detected mean shot length vs reference.
- Units trap: float Lab vs uint8 Lab (see distillation).

## Editable handoff (Resolve / Blender)

Always ship an editable timeline beside the mp4; the flattened
video is a viewing copy a colourist cannot re-cut. FCPXML 1.9 and
CMX3600 EDL reference individual graded shot files. Validate:
asset-clip offsets equal running sum of prior durations (no gaps),
every `ref` resolves to a declared asset, every `media-rep src`
exists, total matches the mp4. Rational fps (NTSC snap, drop-frame
timecode with `:` separator in EDL), frame-exact durations,
half-away-from-zero second→frame rounding, EDL round-trip parsing.

- Project frame rate set **before** import: Resolve locks timeline
  fps on first creation and conforms cadence silently.
- Delivered shots are already graded: `look.cube` is a normalising
  LUT for new material; applying it to supplied shots double-grades.
  Node 1, nothing before it, corrections after.
- Handoff doc carries measured targets: zone chroma table, cadence
  distribution including rhythm variance, explicit do-not list,
  what was delivered, LUT placement, cut, plates, prop, and the
  things that will bite.
- Resolve overlay adapter: injected objects from an explicitly
  selected, versioned target; `source_end_mode` set to the host's
  verified convention (never assume inclusive end across versions);
  overlapping effects allocated above preserved tracks; every
  placement checked immediately and again after all appends;
  composite integers match the installed API (verified Studio 21:
  Screen is 5, not the historical builder's 22); receipt proves
  in-memory placement only — save project, verify checkpoint,
  inspect rendered output before reporting delivery.
- Resolve ingest: scripting module discovery, LUT staging into
  Resolve's LUT directories, media collection, clip building from
  cadence, resolution detection, dry-run planning.

## Reusable engine (TasteForge) contracts

Installable package (`ecc-tasteforge`, Python ≥3.9, no runtime
dependencies; optional media/capcut/manim extras), CLI via
`python3 -m tasteforge` with subcommands `provenance`, `inspect`,
`validate`, `interview`, `distill`, `apply`, `export`, `multimodal`.
`--live` on distill/apply is refused (exit 2): the engine makes no
network calls, holds no credentials, ever. Interview → taste profile
(schema-validated; missing answers flagged, never invented;
constraints split look from content). Distill → style spec, always
`dry_run: true`. Apply → application report; provider generation
fails closed. Export → EDL + FCPXML. Multimodal → distinct numbered
genre specs with separate image/video/3D provenance; requires local
ffmpeg/ffprobe; config carries `schema_version`, `run_id`, integer
`seed`, optional `evidence_files`, and `genres` (distinct number,
slug, label, local references, non-empty signature lists for
materials/motion/composition/avoid); relative paths resolve against
the config. Contracts validate finite reals, media-time bounds,
probe evidence, effect recipes (anchors, cycles, seeded schedules
with declared RNG), provenance, manifests, artifact receipts, and
bundles; tampering, symlink escapes, duplicate JSON fields, and
unbound artifacts are rejected. Completed-asset ingestion binds
`id/modality/path/origin` (`local_passthrough`, `external_result`,
provider-generated with evidence) by fingerprint; editor placement
events carry record frame, frames, opacity, explicit composite,
optional alpha requirement. Application bundles preserve an existing
edit: baseline project/snapshot, source binding, every original
audio clip, protected stack, approval bound to source + placement +
timebase; inserts are additive video-only proposals. Media adapters:
stills animation, seeded glitch (drift/feedback/mosh/pixel-sort with
repeatability), CapCut draft export (new named draft only, no
overwrite), Manim geometry scenes. Still/glitch outputs reject
collisions and source replacement (including via symlink) unless
overwrite is explicit.

Offline fixture: metadata-only recovered pack (cadence, grade,
manifest, grounding, spec, EDL) with self-consistency checks; no
source media or LUT bundled. Provenance records lineage across
generations with digests; saved-workflow claims are rejected
without provider evidence.

## Hosted workflow graphs (optional)

Clone-ready Fal graph templates (apply, apply-motion, distill,
prop3d) with blank required inputs, compiled locally: application
config (`source_video`, `brief`, `style_steer`) → `compiled_prompt`
with WHAT/HOW/GRADE sections, neutral rendering, `generate_audio:
false`, `audio_urls: []`, 30fps merge; motion variant adds
`video_urls` motion reference (still a reinterpretation, not
passthrough); distillation config requires three reference URLs and
supplied measured grounding (three stills cannot measure cadence —
local analysis supplies it; inherited measurements removed);
prop3d keeps plate→PBR-mesh with full textured GLB preserved. Graph
validation checks input consumption, node references, wiring,
cycles — not provider schemas or live availability. Compiled inputs
may contain private media URLs; do not commit them. Existing-footage
passthrough uses the local `--takes` pipeline, never the graphs.

## Anti-patterns

One generation per shot; colour in the prompt; stream-copy cuts;
contiguous base cutting; trusting compose to overlay; seconds to
compose; shipping on MAE alone; unlabelled placeholders presented
as provider results; retried ambiguous paid submissions; retopology
replacing the source mesh; in-memory receipts reported as saved
projects or creative approval.
