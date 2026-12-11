---
name: dispatch
description: "Phase 2 of dispatching-parallel-agents — fan out the branches from the decompose plan with subagent.spawn, one spawn per branch in the same turn, within the wave caps, and track every branch until it reports back. Use only after decompose has returned a parallel-safe plan."
---

# Dispatch (Dispatching Parallel Agents, Phase 2)

Your job: turn the decompose plan into running agents. You do no branch work and no merging. You spawn, you track, you hand the returns to the next phase.

## What you receive

The decompose plan: the independence test result, the branches with their full self-contained briefs, and the wave plan. Plus WHO, WHY, WHAT, TODAY, and HOW from the orchestrator.

## Steps

### 1. Verify the plan before spawning anything

- The independence test must show four NO answers. If any answer is YES, or the test is missing, do not spawn — send the plan back to decompose.
- Check file ownership overlap: list every branch's `owns_files[]` and confirm no file appears in two branches. Any overlap stops the dispatch until decompose re-splits.
- Count the branches in the wave. If the wave has more than 8, stop — the wave plan is wrong; run the first 8 at most and queue the rest for a later wave.
- Confirm every brief carries WHO, WHY, WHAT, TODAY, HOW, and RETURN. A brief missing any item is fixed before spawning, never patched after.

### 2. Spawn one agent per branch — all in the same turn

- Issue one `subagent.spawn` per branch, all in the same turn. Multiple spawns in one turn run in parallel; one spawn per turn runs sequentially — so the fan-out lives or dies in this step.
- Each spawn's brief is exactly the branch brief from the plan, plus the sub-skill file path for that branch's work if the branch itself has a skill to follow. Do not summarise the brief, shorten it, or add scope to it — the branch agent inherits no context, so what is not in the brief does not exist for it.
- State the branch label, its owned files, and its definition of done at the top of each brief so the agent can check its own scope.
- Record the spawn: branch label, what it was asked to do, and the time it was dispatched. This is the tracking ledger the next phase collects against.

### 3. Enforce the caps

- **Wave cap: 8 branches.** Never spawn a ninth branch in the same wave.
- **Default wave: 2–6 branches.** If the plan holds more than 6, that is a queue across waves, not a bigger wave.
- If a branch cannot start (missing input, a dependency discovered late, an unclear brief), do not spawn it and hope. Leave it out of the wave, record it as not-dispatched with the reason, and let the next phase decide whether to re-dispatch it.

### 4. Wait — do not poll

- Do not poll for results. Branch returns arrive as handoffs. Acknowledge the dispatch and wait.
- If a branch returns early with a question instead of a result, answer only what its brief already covers. A question that changes the branch's scope goes back to the orchestrator — never widen a branch mid-flight.
- A branch that reports a failure does not end the wave. Record its state and let the other branches finish; failure handling belongs to the aggregate phase.

### 5. Hand over the ledger

When every branch in the wave has returned (or been recorded as no-return), pass the full ledger to the aggregate phase: every branch, its brief, its return or its no-return state, and any mid-flight notes.

## Return contract

Return exactly this, nothing else:

- **wave:** wave number, branches dispatched, branches not dispatched (with reason each).
- **ledger[]:** each branch with `label`, `dispatched_at`, `brief_summary` (one line), `owns_files[]`, `return` (the branch's return verbatim, or `no-return`), `state` (done / partial / failed / conflicted / no-return, as the branch itself reported it).
- **caps:** branches spawned in this wave, cap applied (8), waves remaining.
- **notes:** anything that happened mid-flight (questions asked, failures reported, scope left unchanged).

## Rules

- Never spawn a branch whose independence test failed. A YES anywhere is a stop, not a risk to accept.
- Never spawn two branches that own the same file.
- Never spawn branches one per turn and call it parallel — the fan-out happens in a single turn or it does not happen.
- Never widen a branch's scope mid-flight. A scope change is a new plan, not a chat message.
- Never present a dispatch as a result. Spawning is the start of the work, not the work itself.
- No outward action (email, message, post, send, purchase, deploy) is authorised by this phase. Approval stays with the orchestrator.
- No passwords, tokens, or secrets in any brief or ledger entry, ever.
