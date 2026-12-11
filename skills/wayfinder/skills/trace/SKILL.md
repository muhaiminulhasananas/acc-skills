---
name: trace
description: "Phase 2 of wayfinder — follow a call path and data flow through unfamiliar code from an entry point to the change site, naming candidates with file and line citations. Use after orient, when a specific question or change needs its path traced."
---

# Trace (Wayfinder, Phase 2)

Your job: answer "how does this actually flow?" for one question, by following the code — not by reasoning about what it ought to do. You read. You never edit.

## What you receive

The orient return (entry points, layout, ownership), plus the one question to trace — for example "how does a streak update reach Firestore?" or "where is the delivery fee computed?".

## Steps

### 1. Pick the starting point

- Start from the entry point orient named for this surface. If orient named none, find it now (one file read) and record it; if there are several candidates, pick the one the question names and list the others as alternatives.
- State the question in one line and the starting file:line before following anything.

### 2. Follow the path, at most 3 hops per path

- One hop = following one call, import, route, event, or query to the next function, module, or store.
- Record each hop: `from file:line → to file:line, via <call / import / route / event / query>`.
- Stop at 3 hops. If the path continues, the remainder becomes a ticket for charting, not a longer trace. Depth beyond 3 hops is where traces go stale and eat the budget.

### 3. Trace at most 2 paths in depth per session

- The main path and one alternative (the error path, or the second candidate entry point). Further paths become tickets.
- For each path, record where data changes shape (parsed, mapped, validated, persisted) and where it crosses a boundary (network, database, file, external service).

### 4. Name the change-site candidates

- Rank at most 3 candidate files or functions where the requested change belongs, with a one-line reason and a file:line citation each.
- For each candidate, name its owner from orient (or `unowned`) and whether tests cover it.
- If no candidate is credible, say so — a trace that finds nothing is a result, and it becomes a `research` ticket, not a guessed candidate.

### 5. Record dead ends

- Every path that ended in a stub, a TODO, a generated file, or a dependency outside the repo is listed as a dead end with its file:line. Dead ends are findings: they tell charting where the fog is.

## Return contract

Return exactly this, nothing else:

- **question:** the one question traced, verbatim.
- **start:** entry point file:line.
- **paths[]:** each with `label` (main / alternative), `hops[]` (`from`, `to`, `via`), `data_shape_changes[]`, `boundaries_crossed[]`.
- **change_site_candidates[]:** at most 3, each with `file`, `line`, `reason`, `owner`, `tests` (covered / uncovered).
- **dead_ends[]:** each with `file`, `line`, `why_it_ends`.
- **unverified:** anything the trace could not confirm (a hop it could not follow within budget, a file it did not open).
- **fog:** questions the trace raised that it could not answer.

## Rules

- Read-only. Never edit, never run the code to see what it does — a runtime probe is a `task` ticket, not a trace step.
- Every hop cites both ends. A hop with a missing end is marked `unverified`, never bridged by assumption.
- At most 3 hops per path, at most 2 paths, at most 3 candidates. Budgets are hard stops, not targets.
- Never propose an implementation. Naming a change site is the end of this phase.
