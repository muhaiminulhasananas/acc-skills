# Offline Contract (tasteforge-video reference)

The schemas and validation rules that make offline plans and receipts
trustworthy. Adapt field names to the installed tooling; keep the semantics.

## Core schemas
- **Taste profile:** genre, palette, grain, lighting, focal-length feel,
  camera motion, subject framing, grade notes, mood adjectives, avoid list,
  content brief (separate object). No provider fields.
- **Pack manifest:** genre, references (path, digest, duration, fps),
  grade/cadence/spec presence, stills/plates inventory, tool versions,
  measured-vs-absent field list.
- **Grade:** zone table (edges, per-zone median a*/b*, MAD, pixel share),
  contrast std(L*), black/white points, background share. Measured zero is
  a value; missing key means absent.
- **Cadence:** boundaries, shot lengths, mean/median/percentiles/std,
  cuts-per-minute, detector threshold and sweep summary.
- **Spec (dry-run):** profile fields plus embedded grounding; provider field
  enum-locked to "none"; dry_run locked true. Any other value is invalid in
  this lane, not a warning.
- **Timeline events:** clip source, in/out, timeline start, duration, fps
  basis. Rational times for NTSC rates (e.g. 30000/1001) — float seconds
  drift over long timelines.
- **Application report:** plan parameters (seed, fps, duration target and
  actual), selected sources, events, warnings, fail-closed fields.

## Fail-closed fields
Every manifest, nested request, genre spec, and effects recipe carries:
provider_calls exactly integer 0 (boolean false is invalid — type matters),
provider_execution false, dry_run true, submit false, and per-request
provider_call_mode "disabled". Validation order matters: check these before
writing any output, so a rejected bundle leaves no partial artifacts that
look valid.

## Numeric validation
- Reject booleans in numeric fields everywhere (timeline, evidence, probe,
  durations): in many languages `true` coerces to 1 and would pass naive
  checks.
- Reject NaN, infinities, negative event starts, non-positive durations,
  out-of-range evidence times, events ending beyond declared timeline length.
- Reference durations keyed by SHA-256; duplicate digest occurrences must
  agree on duration. Effect evidence times and subject-anchor durations must
  equal the digest's validated duration, not merely contain the cited time.
- Probe integrity: byte count, digest, and ffprobe measurements must
  describe the same stable bytes; re-hash after probing when the file is
  still available and fail on mismatch (source mutated mid-probe).

## Receipt binding
Receipt lists every emitted artifact: relative path, byte size, SHA-256,
genre, modality, provider_execution false, reference/time provenance.
Whole-file evidence uses an explicit whole-file time basis; never invent
timestamps. Validation re-walks the bundle: missing modality manifests,
unbound files, size drift, digest mismatch, symlinks anywhere in output
roots/intermediates/artifacts, and special files (FIFOs, devices) all fail.
Outputs must be regular files under a real directory tree.

## Multimodal bundle rules
- One spec per genre; genres distinct and named; duplicate or genericized
  genre entries fail.
- Separate manifests per modality (image, video, 3D asset); a missing one
  fails closed even if others are present.
- Effects recipe: seeded aperiodic schedule (test for periodicity),
  placement constraints preserving faces and readable type, subject anchor
  with lost-track policy exactly "disable until track recovers".
- 3D manifests are plans: fields describe intended asset, views, materials;
  nothing in the bundle may claim a mesh exists.

## Export validation
- EDL: event count, reel/source names resolvable, timecode arithmetic at
  declared fps, total duration equals sum of events.
- FCPXML: asset declarations for every clip reference, offsets equal running
  sums (no gaps/overlaps unless intentional and documented), media paths
  exist, format/fps matches planning fps.
- Round-trip check where possible: re-parse the export and compare event
  list to the plan.

## Provenance report
Lineage per artifact: measured locally (tool, version, inputs, digests),
dry-run planned (seed, parameters), provider-generated (only as historical
record with request evidence — never produced in this lane), fixture or
example data labeled as such. Recovered-source lineage and deliberate
exclusions are recorded, not smoothed over. Before resuming a checkout:
record commit, inspect branches/worktrees, run the package tests and CLI
help to confirm the installed implementation matches this contract —
documentation and fixtures alone do not prove it.

## Error behavior
- Missing ffmpeg/ffprobe: bounded nonzero exit with a clear local-media
  error, no traceback, no fabricated measurements.
- Invalid bundle: report every violation found in one pass where feasible,
  write no partial "valid-looking" output, and never suggest weakening
  validation or deleting evidence as a repair.
- Ambiguity (genre, fps, duration basis): ask or fail with the question
  stated; defaults that silently reconform plans are defects.

## Chaining with sibling skills
| Stage | Owner | Reviewable result |
| --- | --- | --- |
| Creative direction | taste | named genres, references, chosen look, avoid list |
| Distillation + planning | tasteforge-video / taste-distillation | measured evidence, per-genre specs, dry-run manifests, cadence plan |
| Editing and effects | video-editing + chosen renderer | applied footage, actual tracks, editable effects, timeline |
| Optional generated assets/voice | taste-application / audio workflow, own authorization | provider receipt + inspected output |
| Delivery | editing workflow, then distribution | reviewed exact export + copy |
Use only the stages the project needs. Historical example palettes/beat
grammars from direction work are optional examples; they never override the
current brief or merge distinct genres. Genre signatures keep materials,
geometry, wireframe behavior, motion, and composition explicit for 3D looks.

## Implementation verification before trusting a checkout
Record commit; inspect branches/worktrees for later fixes; run the package
test suite; check CLI help for the exact flags the plan depends on
(no-repeat selection, explicit fps, live-refusal behavior). Text/fixture
tests in a skill repo do not prove a selected checkout implements the
contract. Live flags in the offline CLI exit nonzero and refuse — verify
that behavior rather than assuming it.

## Genre separation examples
Numbered looks (e.g. a flash-ethereal look, a 3D cyber-glitch look, a fluid
sketch look) each get their own spec, manifests, and measurements. A bundle
that genericizes them into one aesthetic, or reuses one look's grounding
for another, fails validation even if every file is schema-valid.
