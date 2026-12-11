---
name: multi-agent-patterns-dispatch
description: Phase 3 of multi-agent-patterns — spawn workers per the topology with subagent.spawn, fan-out workers in one turn and pipeline or supervisor workers in dependency order, and track every worker's state in the ledger.
---

# Dispatch (Multi-Agent Patterns, Phase 3)

Spawn the workers phase 2 designed. The topology decides the order:
fan-out spawns together, everything with a dependency spawns in order.

## Inputs

- `plan.md` (topology, budget), the briefs in `briefs/`, `ledger.md`.

## Steps

1. **Verify before spawning.** Read every brief once: all six parts
   present, file ownership disjoint, deliverable path named. A brief
   that fails this check is fixed before dispatch, never after.
2. **Spawn per the topology:**
   - **Fan-out / fan-in:** one `subagent.spawn` per worker, all in the
     same turn. Workers are independent by construction.
   - **Pipeline:** spawn stage 1 only. Spawn stage N+1 only after stage
     N's deliverable is on disk and its stage gate passed. Never spawn
     a later stage on a promise.
   - **Supervisor:** spawn workers in waves of at most 5. The supervisor
     is the orchestrator, not a spawned worker — it reads worker files
     and synthesises.
   - **Debate:** spawn the debaters in one turn with the same evidence
     file. Spawn the verdict agent only after the debate rounds end.
   - **Hierarchical:** spawn one layer at a time, top down. A lower
     layer never spawns before the layer above signed off.
   - **Shared blackboard:** spawn writers first, then readers. A reader
     that starts before its input file exists reads nothing.
3. **Write a ledger line per worker** the moment it spawns:
   `Worker <name>: spawned (<brief path>, owns <files>)`. Update the
   line when its return arrives: `Worker <name>: <state> (<deliverable
   path>)`.
4. **While workers run, do local work** — ledger updates, reading returns
   as they arrive, preparing the merge. Never poll with short timeouts,
   and never sit in one silent open-ended wait: when genuinely idle,
   wait in bounded stretches (five to ten minutes), post one line of
   status between stretches, and reconcile live workers — list them,
   chase any that finished without reporting.
5. **Close the phase only when every worker has a state:** done,
   partial, failed, blocked, or no-return. A worker with no state is not
   "probably done" — it is no-return, and phase 5 owns it.

## Return contract

Return to the orchestrator:

- `workers:` one line per worker — name, state, deliverable path.
- `done_count:` how many workers ended done.
- `non_done:` every worker that did not end done, with its state.
- `ledger_path:` the path of `ledger.md`.

## Rules

- Never spawn a worker without its brief file path in the spawn call.
  Workers inherit nothing; the brief file is their context.
- Never spawn past the budget in `plan.md`. Count before spawning.
- Never spawn a dependent worker before its dependency's deliverable is
  on disk and verified.
- Never let a worker spawn its own helpers or reviewers. Flag it in the
  ledger if it happens; its verdict counts for nothing.
- No outward action from inside a worker without the approval the task
  already carries.
