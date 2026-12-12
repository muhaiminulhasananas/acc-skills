---
name: ralphinho-rfc-pipeline
description: Execute a large RFC as a DAG of independently verifiable work units across multiple agents — decompose with dependencies and acceptance tests, run research/plan/implement/test/review per unit, merge through a rebased queue with integration checks, and verify the whole system at the end. Use when a feature is too large for one agent pass or merge coordination across agent-built units is the bottleneck.
---

# Ralphinho RFC Pipeline

One agent, one giant RFC, one enormous diff: unreviewable and
unrecoverable when it stalls. This pipeline splits the RFC into units
that can be built, tested, reviewed, and merged independently, with the
dependency graph — not optimism — deciding what runs in parallel.

## Stage 1 — Intake

Read the RFC end to end. Extract: goals/non-goals, constraints,
interfaces other units must respect, migration/compatibility needs, and
open questions. Open questions that block decomposition go back to the
author now; discovering them mid-merge is the expensive version.

## Stage 2 — Decompose into a DAG

Each unit is a contract:

```yaml
id: U3
depends_on: [U1]
scope: "files/modules this unit may touch"
deliverable: "observable behaviour or artifact"
acceptance_tests: ["command or scenario that proves it"]
risk: low | medium | high        # schema/auth/perf/security => high
rollback: "how to undo this unit alone"
```

Rules: a unit should be reviewable in one sitting and testable without
its dependents. Shared-file hotspots force sequencing or an interface
unit first. Tier the risk: isolated edits with deterministic tests (low),
multi-file behaviour change (medium), schema/auth/performance/security
(high — extra review, smaller units). Draw the graph; cycles mean the
decomposition is wrong, not that agents should "coordinate".

## Stage 3 — Per-unit quality loop

For each unit, in dependency order (parallel only across independent
branches): research the relevant code → short implementation plan →
implement within scope → run acceptance tests plus the affected test
suites → independent review pass (different agent/context than the
author where possible) → merge-ready report: what changed, tests run
with results, risks, rollback. A unit that grows beyond its scope gets
split, not stretched.

## Stage 4 — Merge queue

- Merge in dependency order onto the integration branch; rebase each unit
  branch on the latest integration state before merging.
- Re-run integration tests after every queued merge — unit-green plus
  unit-green does not imply combined-green.
- Never merge a unit with failing dependencies, failing acceptance tests,
  or unresolved review blockers. Conflicts are resolved by the unit owner
  with the graph in view, not by whichever agent arrives first.
- High-risk units merge one at a time with a human checkpoint if the
  project requires it.

## Stage 5 — Final system verification

Whole-RFC acceptance: end-to-end scenarios from the RFC, migration/
rollback rehearsal where relevant, performance/security checks the RFC
promised, docs updated. Produce the execution log: units, order, test
evidence, integration risks remaining, and anything descoped with reason.

## Recovery

A stalled unit (no progress, repeated test failures, scope explosion):
evict it from the active queue so dependents re-plan, snapshot findings
so the next attempt starts from knowledge, regenerate a narrower unit,
retry with updated constraints. Two stalls on the same unit means the
decomposition or the RFC assumption is wrong — escalate that insight
instead of retrying harder.

## Example

RFC "add team billing": U1 schema+migration (high, no deps) → U2 billing
service behind interface (deps U1) and U3 admin UI against a stub (deps
U1) in parallel → U4 wire UI to service + e2e (deps U2, U3) → U5 backfill
job with dry-run (deps U2). Each merges with integration tests; U1 and U5
carry explicit rollback plans.

## Pitfalls

- Units defined by file lists instead of deliverables with tests.
- Parallel units editing the same hotspot "carefully".
- Acceptance tests that are vibes ("works correctly") instead of commands.
- Merging everything at the end in one integration big-bang.

## Verification gate

- [ ] DAG acyclic; every unit has scope, acceptance tests, risk, rollback.
- [ ] Per-unit reports show tests actually run, review completed.
- [ ] Integration tests green after each merge; final RFC-level
      verification done and logged.
