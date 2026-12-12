---
name: orch-build-mvp
description: Orchestrate bootstrapping a working MVP from a design/spec document — ingest the SDD/PRD, extract locked decisions, order thin vertical slices, scaffold the first end-to-end path, then iterate slice by slice with review and gated feat commits — via the shared orch-pipeline. Use when a spec document must become running software.
---

# orch-build-mvp: from spec document to running slice

Thin wrapper over [`orch-pipeline`](../orch-pipeline/SKILL.md), and the only
operation that uses the Scaffold phase. The enemy is the horizontal build:
all models, then all APIs, then all screens, with nothing runnable until the
end and every integration surprise saved for last. This operation forces the
opposite order.

## Settings

- **Size floor:** large — full pipeline, always.
- **Phases:** Intake (read the spec) → Research → Plan (heavy) → Scaffold →
  Implement → Review → Commit, repeating Implement→Commit per slice.
- **Input:** a design/spec document path (SDD, PRD, system design). If there
  is no document, this is the wrong operation — plan a feature or write the
  spec first.

## Flow

1. **Ingest.** Read the whole document. Extract: scope and explicit
   non-goals, locked decisions (do not relitigate them silently; flag
   conflicts with reality instead), feature list, external dependencies, and
   open questions. Open questions that block slice 1 go to the user now;
   the rest are recorded, not guessed.
2. **Slice vertically.** Order the work as thin end-to-end paths — one user
   journey working through UI/API/data, however crudely — not as layers.
   Slice 1 is the smallest path that proves the architecture's riskiest
   assumption (the integration, the data model, the realtime piece), because
   an MVP that defers its riskiest assumption is a demo, not a foundation.
3. **Gate 1:** user approves the slice list and what "done" means for slice 1.
4. **Scaffold.** Stand up slice 1's skeleton: project structure, build/test
   commands that actually run, CI if the project uses it, and the walking
   skeleton of the first path. Commit the scaffold separately.
5. **Build loop per slice.** Implement with TDD; where a generator/evaluator
   harness is available, drive it against a rubric derived from the spec
   (translate the SDD into the harness's spec + evaluation criteria, run the
   iterate loop with bounded iterations and a pass threshold, use browser
   evaluation for UI slices and code-only for the rest). The rubric comes
   from the document, not from whatever got built — grading against the
   implementation is how MVPs drift from their spec while scoring well.
6. **Review each slice**, security review for slices touching auth, input,
   data, or external calls. **Gate 2** per commit: scaffold and each slice
   land as separate `feat:` commits, so progress is bisectable and any slice
   can be reverted without losing the rest.
7. **Reconcile with the spec** as slices land: note where reality forced a
   deviation, and update the document or get the deviation approved. A spec
   nobody updates becomes misinformation.

## Example

```text
orch-build-mvp: docs/SDD-v0.6.md
→ ingest: scope, locked decisions, 9 features, 2 open questions
→ slices: (1) submit+view report end-to-end, (2) auth, (3) map view …
  [Gate 1]
→ scaffold slice 1 → build/evaluate loop vs spec rubric → review
→ commit feat: slice 1  [Gate 2] → next slice
```

## Pitfalls

- Horizontal layering disguised as progress ("backend 90% done", nothing
  runnable).
- Polishing slice 1 beyond proving the path — MVP means the smallest thing
  that validates, not the smallest thing that impresses.
- Letting the evaluator rubric be written from the code instead of the spec.
- One giant commit at the end; or committing generated scaffolding nobody
  has run.
- Silently overriding a locked decision because implementation got hard.

## Verification gate

Each slice runs end-to-end and was reviewed against the spec; build/test
commands work from a clean checkout; deviations from the document are listed
and approved or documented; gates honored per slice; commits separate and
conventional.
