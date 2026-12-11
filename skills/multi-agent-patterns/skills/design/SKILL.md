---
name: multi-agent-patterns-design
description: Phase 2 of multi-agent-patterns — turn the chosen pattern into a topology, a run workspace with a shared blackboard, one self-contained brief per worker, disjoint file ownership, and a written merge rule and failure plan.
---

# Design (Multi-Agent Patterns, Phase 2)

Turn the pattern choice in `plan.md` into something dispatchable: a
topology, a workspace, briefs, ownership, a merge rule, and a failure plan.
Nothing spawns in this phase.

## Inputs

- `plan.md` from phase 1 (pattern, justification, budget).
- The user's task and its constraints.

## Steps

1. **Create the run workspace** if phase 1 has not already:
   `~/workspace/<project>/map/<run-slug>/` with `plan.md`, `ledger.md`,
   `briefs/`, `returns/`, and `blackboard/` (shared state lives here and
   nowhere else).
2. **Draw the topology.** Name every worker, its job in one sentence, and
   its position in the pattern: fan-out branches, pipeline stages in
   order, supervisor plus workers, debaters plus verdict agent, hierarchy
   layers, or blackboard readers/writers. Write it in `plan.md` under
   `Topology:`.
3. **Assign disjoint file ownership.** Every file a worker writes is
   named in its brief, and no file appears in two briefs. Shared state
   goes in `blackboard/` with one writer per file — a file with two
   writers is a conflict waiting to happen. Record the ownership table
   in `ledger.md`.
4. **Write one brief per worker** to `briefs/<worker>-brief.md`. Every
   brief carries all six parts; a brief missing any part is incomplete
   and is fixed before dispatch:
   - **WHO:** who the work is for and the relevant context.
   - **WHY:** what the result will be used for, in one line.
   - **WHAT:** exact scope — files it owns, files it must not touch,
     the concrete deliverable, and the definition of done.
   - **TODAY:** today's date.
   - **HOW:** the tools and method it should use, and the tools it must
     not use (never invent a tool).
   - **RETURN:** the return schema (see below) and the path of its
     return file, `returns/<worker>-return.md`.
5. **Write the merge rule** in `plan.md`. Copy the pattern's merge rule
   from `references/pattern-catalog.md` and fill in the task-specific
   parts: what counts as a conflict, who wins a conflict, and what the
   verification gate checks before the run is called done.
6. **Write the failure plan** in `plan.md`: per-worker retry (max 1,
   narrowed scope, failure reason in the brief), reroute target for a
   worker that fails twice, and the TTL after which a worker with no
   return is declared no-return.
7. **Check the caps.** Fan-out: 6 workers per wave, 8 absolute.
   Supervisor: 3–5 workers; a 6th worker means a second supervisor tier.
   Pipeline: 5 stages. Debate: 2–3 debaters, 3 rounds. Hierarchy:
   3 layers. A design over its cap is re-split, not dispatched.

## Worker return schema

Every worker writes `returns/<worker>-return.md` with:

- `status:` done | partial | failed | blocked
- `deliverable:` the file path(s) it wrote, verified on disk by the worker
- `findings:` what it found, each tied to its evidence file
- `not_done:` what it did not finish, with the reason
- `conflicts:` anything that clashed with another worker's scope, or
  `none`

## Return contract

Return to the orchestrator:

- `topology:` the worker list with one-line jobs.
- `briefs:` the brief file paths, one per worker.
- `ownership:` the file-ownership table (file → one owner).
- `merge_rule:` the filled-in merge rule.
- `failure_plan:` retry, reroute, TTL.
- `ledger_path:` the path of `ledger.md`.

## Rules

- Never write a brief that says "figure it out". Scope is exact or the
  brief is not done.
- Never give two workers the same file. Ownership is disjoint by
  construction.
- Never design a worker that messages another worker directly. Workers
  write files; the orchestrator reads files. The blackboard is the only
  shared state.
- No passwords, tokens, or secrets in any brief.
