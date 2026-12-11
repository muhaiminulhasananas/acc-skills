---
name: blueprint
description: Turn a one-line objective into a cold-start construction plan for multi-session or multi-agent engineering work — PR-sized steps with self-contained briefs, a dependency graph with parallel lanes, per-step verification and rollback, and an adversarial review gate. Use for large features, refactors, or migrations spanning several PRs; skip for single-PR tasks.
---

# Blueprint

A plan is good if a competent agent with no memory of this conversation can pick up any ready step and execute it correctly. Everything in this skill serves that test.

## When to use / skip

Use for work spanning multiple PRs, sessions, or parallel agents, where context loss would cause rework. Skip when the task fits one PR, needs only a few tool calls, or the user said "just do it" — planning overhead must be smaller than the confusion it prevents.

## Phase 1 — Ground the plan in the repo

Before decomposing anything, establish facts: version-control state, default branch, remote/hosting and CLI availability, project layout, existing plans or decision records, test/build commands that actually pass today. Detect the workflow the repo can support — branch/PR/CI if the tooling exists, direct edit-in-place if it doesn't — and say which mode the plan assumes. A plan that invents commands is worse than no plan.

## Phase 2 — Decompose into PR-sized steps

Aim for 3–12 steps. Each step must be independently reviewable, leave the system working (or explicitly flag a coordinated break), and have a single clear outcome. For every step record:

- **Context brief** — why this step exists, relevant files/modules, decisions already made, traps discovered in Phase 1. Self-contained: no "as discussed above".
- **Scope** — files/areas touched, and explicitly what is out of scope.
- **Dependencies** — steps that must land first, by ID.
- **Verification** — exact commands or checks that prove the step, plus invariants that must hold after *every* step (tests green, no imports of X in core, migration reversible…).
- **Rollback** — how to undo this step alone.
- **Effort/model tier** — flag steps needing the strongest reasoning (interface design, data migration) vs routine implementation.

## Phase 3 — Draw the dependency graph

List edges, then identify parallel lanes: steps with no dependency path between them **and** no overlapping files can run concurrently. Shared-file overlap serialises steps even when logic doesn't. Present the graph (text or Mermaid) and the critical path; the critical path length is your honest schedule floor.

Example shape for "extract LLM providers into plugins":

```text
1 Define plugin interface ──┬─ 2 Anthropic plugin ──┐
                            ├─ 3 OpenAI plugin ─────┼─ 5 Remove old code
                            └─ 4 Config migration ──┘
```
Steps 2–4 parallelise only after 1 fixes the interface; 5 waits for all.

## Phase 4 — Adversarial review gate

Before presenting the plan as final, attack it — ideally with a fresh reviewer/agent, otherwise as a deliberate separate pass:

- Missing step? (data migration, docs, flag cleanup, deprecation window)
- Dependency edges wrong or missing? Hidden shared-file conflicts?
- Any step too big to review, or so small it's ceremony?
- Verification that can't actually fail? Rollback that isn't real?
- Invariants that a step silently violates?

Fix critical findings; record accepted risks in the plan rather than deleting the objection.

## Phase 5 — Register and hand off

Write the plan to the project's plan location (e.g. `plans/<slug>.md`), index it wherever the project tracks such things, and summarise for the user: step count, parallel lanes, critical path, riskiest step, and the first executable step.

## Plan mutation protocol

Reality will edit the plan; make edits auditable instead of silent:

- **Split** a step that grew: keep the original ID for the first part, suffix the rest, note why.
- **Insert** with a new ID; never renumber existing steps (references elsewhere break).
- **Skip/abandon** by marking status with a reason, not deleting the row.
- **Reorder** only after re-checking dependency edges.
- Log every mutation with date and trigger (discovery, failure, scope change) at the foot of the plan.

## Quality bar / verification

- [ ] A cold reader can execute any ready step from its brief alone
- [ ] Every step has verification commands verified to exist in this repo
- [ ] Graph has no cycles; parallel steps share no files
- [ ] Each step leaves the system releasable, or the break is explicit and bounded
- [ ] Rollback exists per step; riskiest step named in the summary

## Pitfalls

Planning in a vacuum without reading the repo; steps defined by layer ("do backend") instead of outcome; fake parallelism over shared files; verification written as "test thoroughly"; treating the plan as immutable once execution starts.
