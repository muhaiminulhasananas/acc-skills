---
name: brownfield-retrospective
description: Audit an existing project slice retroactively — reconstruct what the code does and why it got that way, build an evidence-backed gap register across thinking, practice, missing features, and technology choice, then fix forward in prioritised slices. Use when inheriting a codebase, adopting a new engineering process mid-project, or deciding whether legacy code should be repaired, rewritten, or left documented.
---

# Brownfield Retrospective

Inherited code carries decisions nobody wrote down. This workflow makes them visible, judges them against how you'd build today, and converts the difference into sequenced, verifiable work — without stopping the world for a whole-repo archaeology project.

## Scope: one slice, resumable artefacts

Pick the slice from what the user cares about now: a named module, a feature traced from its entry point, the code behind a bug, everything touching one dependency. If nothing is named, propose the highest-churn paths and let the user choose. Budget roughly 15 files / 2,000 lines; split anything bigger into named sub-slices.

Keep durable artefacts in the project (e.g. `docs/retro/<slice>/`):

- `gap-register.md` — perimeter, current phase marker, and the gap rows. The single file needed to resume.
- `baseline-audit.md` — present-state findings and snapshots.
- `reconstructed-spec.md` — behaviour the code actually implements.
- `target-design.md` — target shape and fix sequence.

## Phase 1 — Present-state audit (no fixing yet)

Recon the slice: manifests/framework, entry points, test layout, CI. Run the reviewers that fit the stack (language, security, silent-failure, type-design; performance only on hot paths). Snapshot test count/coverage, lint/CI status, and TODO/FIXME/HACK inventory inside the perimeter. Every finding carries a `file:line` pointer. **Fix nothing in this phase** — edits corrupt the baseline you're about to measure against.

## Phase 2 — Reconstruct backwards

- **Behavioural spec**: derive requirements (when → then) and invariants from code and tests. This becomes the truth later fixes must preserve.
- **Git archaeology**: history of the perimeter, largest/most-reverted commits, churn hotspots, abandoned scaffolding.
- **Decision inventory**: stack, data model, boundaries, error strategy, state management. Check each against ADRs/docs/comments. An undocumented decision is itself a finding — record it, don't silently backfill yet.
- Trace opaque execution paths before guessing intent.

## Phase 3 — Gap register, four axes

| Axis | Question it answers |
|---|---|
| Thinking | What was decided but never recorded? Which invariants live only in code? |
| Coding practice | Where does the code diverge from current standards? Which spec items have no test anchor? |
| Missing features | What would a day-one build include — input validation, observability, idempotency, rate limiting, migrations with rollback, accessibility, i18n, docs, CI gates? |
| Technology selection | Is the chosen tech fighting the codebase — outdated, duplicated, risky, missing? |

Row format: `ID · axis · gap · evidence (file:line) · forward fix · severity · effort · status`. Severity: P0 security/data-loss, P1 correctness, P2 practice/observability, P3 cleanup. Effort S/M/L. **A gap without an evidence pointer is an opinion — delete it or go find the evidence.**

## Phase 4 — Decide per row

Triage every row: **fix-forward** (repair in place), **rewrite** (replace the slice), or **leave-documented** (wont-fix *with a recorded reason* — a reasoned wont-fix closes the thinking gap; a silent one reopens it). Design the target shape for P0/P1 rows, including an explicit "what does not change" list protecting working behaviour. Backfill decision records for undocumented choices, clearly marked as reconstructed with the retro date, separating observed history from inferred intent; owners confirm before anything is marked accepted. Material changes (rewrite, tech replacement, migration) follow the project's normal approval authority — the register is evidence, not a competing task system.

Sequence: P0 first, then interleave quick wins with larger repairs.

## Phase 5 — Fix forward, one row at a time

Per row: scope it → write the failing test first (usually encoding a missing invariant from the reconstructed spec) → implement → review (plus security review if it touches input/auth/data) → update docs/ADR if a decision changed → commit → mark the row done in the register. The register, not the conversation, is the state; update it as rows close so any session can resume from it alone.

## Phase 6 — Verify closure

When all rows are done or wont-fix: re-run the Phase 1 audit over the same perimeter, diff against the baseline, and record findings-then vs findings-now at the foot of the register. Anything resurfaced becomes a new row — the register is a loop, not a one-shot report.

**Resuming**: register with an in-progress row → finish it. Open rows, none in progress → continue at the phase marker. No register but a baseline audit → Phase 2. Nothing → Phase 1 scoping with the user.

## When not to use this

Greenfield work, launch go/no-go audits, security-only sweeps, and team-process retrospectives each have their own tools. This audits a codebase slice, not people.

## Pitfalls

Auditing the whole repo before any slice; fixing during audit phases; evidence-free rows; wont-fix without reasons; presenting reconstructed ADRs as contemporaneous; declaring closure without the re-audit.

## Reference

Detailed patterns, worked examples, and edge cases: [references/phases-and-register.md](references/phases-and-register.md).
