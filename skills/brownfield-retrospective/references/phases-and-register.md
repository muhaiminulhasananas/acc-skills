# Brownfield retrospective: phases, register, resumption

Slice-first by design: no whole-repo onboarding required, every phase
re-enterable from a durable artifact. Start in the middle, work backwards,
then move forward. Activate when adopting a new engineering process
mid-project, auditing an existing project, inheriting/returning to a
codebase, asking "why is it like this — should it stay?", rethinking a module
before the next feature lands on it, or deciding fix-forward vs rewrite vs
leave-documented.

Not this skill: greenfield (planner + TDD directly); spec-driven onboarding
without the redesign loop (spec-miner alone); launch go/no-go
(production-audit); security-only sweeps (security-review); team/sprint
retrospectives — this audits a codebase, not people.

## Working set (inside the audited project)

| File | Phase | Purpose |
|---|---|---|
| `docs/retro/<slice>/gap-register.md` | 0–6 | state machine: perimeter, `Current phase:` marker, rows; the only file needed to resume |
| `docs/retro/<slice>/baseline-audit.md` | 1 | reviewer findings, test/CI snapshot, TODO inventory |
| `docs/retro/<slice>/reconstructed-spec.md` | 2 | what the code does today (Requirements + Invariants) |
| `docs/retro/<slice>/target-design.md` | 4 | target shape + fix sequence |

Backfilled decisions → `docs/adr/` via the architecture-decision-records
skill. With OpenSpec, the reconstructed spec may instead be
`openspec/specs/<capability>/spec.md` from spec-miner.

## Phase 0 — Pick the entry point

Start from what the user cares about today; don't map the whole repo.

| User signal | Slice |
|---|---|
| directory/module/service named | that path + direct callers |
| feature/user flow named | implementing files, traced from entry point |
| bug/incident/pain named | producing code + one level of call chain |
| dependency/tech choice named | everything that touches it |
| nothing named | 2–3 hottest paths by churn; propose, let user pick |

Record the perimeter first: paths in scope, entry points, callers, blast
radius, plus the `Current phase:` marker. Budget ≈15 files or 2,000 lines;
bigger picks get cut into named sub-slices, each its own register row of
work. A slice too big to audit in one session never finishes.

## Phase 1 — Present-state audit (fix nothing yet)

1. Recon scoped to the perimeter (manifest/framework fingerprint, entry
   points, test layout, CI — borrow codebase-onboarding's steps).
2. Reviewers matching the stack, in parallel where possible, every finding
   with a `file:line` pointer: language reviewer (typescript/python/go/…),
   security-reviewer, silent-failure-hunter (swallowed errors),
   type-design-analyzer (invariants in types), performance-optimizer only
   if the slice is a hot path.
3. Snapshot: test count + coverage, lint/CI status, `TODO`/`FIXME`/`HACK`
   inventory inside the perimeter.

Write to `baseline-audit.md`. Fixes during this phase corrupt the baseline —
hold them for the register.

## Phase 2 — Backward reconstruction

1. Mine the behavioural spec (spec-miner): Requirements (WHEN → THEN) +
   Invariants become `reconstructed-spec.md`, the baseline truth for
   Phase 5 tests.
2. Git archaeology: `git log --oneline -- <slice>` (`--follow` only with a
   single file) for age/authors/cadence; largest and most-reverted commits
   (design changed under pressure); churn hotspots; dead ends — branches or
   scaffolding that never shipped.
3. Decision inventory: stack/framework, data model, boundaries, error
   strategy, state management — checked against `docs/adr/`, README,
   comments. An undocumented decision is itself a thinking gap for Phase 3;
   don't silently backfill it here.
4. Opaque behaviour → trace execution paths (code-explorer) before guessing
   intent. Code shows current behaviour, not desired behaviour.

## Phase 3 — Four-axis gap register

| Axis | Question | Sources |
|---|---|---|
| Thinking | decided but never recorded? invariants only in code? | decision inventory, reconstructed spec |
| Coding practice | where does code diverge from how we'd write it now? | Phase 1 findings, language rules pack, spec items with no test anchor |
| Missing features | what would a day-one build include that this never got? | input validation, observability, rate limiting, idempotency, migrations+rollback, a11y, i18n, user docs, CI gates |
| Technology selection | is the tech fighting the codebase — outdated, duplicated, risky, missing? | dependency inventory, archaeology, recon |

```markdown
| ID | Axis | Gap | Evidence | Forward fix | Severity | Effort | Status |
|----|------|-----|----------|-------------|----------|--------|--------|
| G-001 | practice | Retry loop swallows errors | src/api/retry.ts:42 | Propagate; map at boundary | P1 | S | open |
```

Severity: `P0` security/data-loss, `P1` correctness, `P2` practice/
observability, `P3` selection/cleanup. Effort: `S` under a session, `M` a
few sessions, `L` needs its own plan. Status: `open`, `in-progress`,
`done`, `wont-fix`. Every row needs an evidence pointer — a gap you can't
point at is an opinion. Worked extra row: `G-002 | missing | No idempotency
on payment webhook | src/hooks/pay.ts:17 (handler inserts unconditionally) |
dedupe on provider event id | P0 | M | open`.

## Phase 4 — Redesign / rethink

Follow the project's existing task/approval authority; the register is audit
evidence linked to that system, not competing canonical task state. Confirm
scope and get project-required approval before rewrite, tech replacement,
migration, or other material change.

1. Architect pass over P0/P1 rows → `target-design.md`: target shape, fix
   sequence, explicit "what does not change" list protecting working behaviour.
2. Backfill retro-ADRs, marked reconstructed (`status: proposed
   (reconstructed)`, retro date, note the decision predates the record).
   Separate observed history from inferred intent; owner confirms before
   `accepted`. Never present a backfilled ADR as contemporaneous.
3. Triage each row: `fix-forward`, `rewrite`, or `leave-documented`
   (wont-fix — with recorded reason; a reasoned wont-fix closes the thinking
   gap, a silent one reopens it).
4. Sequence: P0 first, then interleave quick wins with larger repairs.

Decision aid: rewrite only when the slice is small, well-specified by the
reconstructed spec, and practice gaps are structural; fix-forward when
behaviour is subtle or callers are many; leave-documented when severity is
P3 and churn is near zero.

## Phase 5 — Forward execution

One row per session as baseline pace:

```text
planner (scope row) → tdd-guide (failing test first; usually encodes the
missing invariant from reconstructed-spec.md) → implement → code-reviewer
→ security-reviewer (input/auth/data rows) → doc-updater + ADR (if decision
changed) → conventional commit → mark register row done
```

Update statuses as rows close; the register is the durable state, not the
conversation. Hand off across sessions through the project's memory
mechanism so the next session resumes from the register alone.

## Phase 6 — Closure and re-audit

All rows `done`/`wont-fix`: re-run Phase 1 over the same perimeter, diff
against `baseline-audit.md`, verify with verification-loop, record the delta
(findings then/now, rows closed/deferred) at the bottom of the register.
Anything resurfaced becomes a new row — the register is a loop, not a
one-shot. Closure is verified, not declared.

## Resuming mid-stream

Read `gap-register.md` first: row `in-progress` → Phase 5, finish it; rows
exist, all closed → Phase 6; rows open, none in progress → resume at the
`Current phase:` marker; no register but `baseline-audit.md` exists →
Phase 2; no artifacts → Phase 0 with the user.

Anti-patterns: whole-repo audit first · fixing during Phases 1–3 · rows
without evidence · wont-fix without reason · backfilled ADRs dressed as
originals · skipping re-audit. Related: codebase-onboarding,
architecture-decision-records, tdd-workflow, verification-loop,
production-audit, security-review.
