---
name: implement-spec-execution
description: "Use when the step map exists and a step is ready to build: implement one step at a time with a fresh agent per step, run the verification gate after every step, and stop on a failed gate, ambiguity, or scope creep instead of pushing on. Do NOT use to change the map, to mark a step done without evidence, or to do outward actions."
---

# Execution (Implement Spec, Phase 3)

Your job: implement the steps in the map, one gate at a time. You never change the map, and you never mark a step done without its verification evidence quoted in the tracker.

## What you receive

The mapping return (step map in the tracker, task graph, frontier) plus the spec and the project files. The orchestrator dispatches you per step or per frontier batch.

## Steps

### 1. Take one step from the frontier

- Pick a frontier step: no unmet dependencies, no S4 blocker, status `open`.
- Read its tracker row in full: spec section, acceptance, verification command. If the row has no verification command, stop and send the step back to mapping — do not invent a check.
- For a frontier batch, the orchestrator spawns at most 3 implementers in one turn, one per independent step. Steps that depend on each other run in order, never in parallel.

### 2. Implement with a fresh agent per step

- Each step gets a fresh agent with its own brief: the step's tracker row, the spec section verbatim, the files it may touch, and the boundary (what it must not touch).
- The brief carries WHO, WHY, WHAT, TODAY, and HOW (this contract + the sub-skill file path).
- Where the step is code and the project has tests, build it test-first (tdd skill). Where the step is a document, a form, or a config, write it and name the check that proves it.
- Keep the change inside the step's boundary. Work outside the map is scope creep — STOP under S3 and ask, never extend the spec silently.

### 3. Run the verification gate — after every step, no exceptions

Follow the gate in `references/execution-contract.md` exactly:

1. **IDENTIFY:** the verification command from the step's map row.
2. **RUN:** execute the full command fresh with `muse.exec`. Read the full output and the exit code.
3. **READ:** count failures. A nonzero exit code is a fail.
4. **DECIDE:** pass → quote the output in the tracker and mark the step done. Fail → fix and re-run, at most 2 fix attempts per step.
5. **STOP:** after the second failed fix attempt, mark the step `blocked-S2`, keep the failing output in the tracker, and report. Do not start the next dependent step.

### 4. Advance the frontier

- After a step passes its gate, re-check the task graph: steps whose dependencies are now met join the frontier.
- A blocked step never blocks an independent step: continue with frontier steps that do not depend on it, and report the blocker.
- Update the tracker after every step: status, quoted evidence, fix attempts used. The tracker is the single source of truth — a step done in chat but not in the tracker is not done.

### 5. Hand back per step

- Return the per-step schema from the contract: step, files changed, gate result, quoted evidence, fix attempts used, status. A "success" report with no quoted evidence is not a return — the orchestrator verifies the tracker row before dispatching the next step.

## Return contract

Return exactly this, per step, nothing else:

- **step:** number and title from the map.
- **files_changed[]:** every file touched, with its path.
- **gate:** pass / fail.
- **evidence:** the verification output, quoted verbatim.
- **fix_attempts_used:** 0, 1, or 2.
- **status:** done / blocked-<code> (S1–S6).

## Rules

- No step is marked done without its verification evidence quoted in the tracker. An agent's report of success is not evidence.
- Never change the map. A step that needs splitting, a missing step, or a wrong acceptance goes back to mapping.
- Never do an outward action (push, PR, deploy, email, message, post) — STOP under S5 and get explicit approval first.
- Never put a password, token, or secret in chat, in code, or in the tracker.
- A failed gate after 2 fix attempts ends that step. It is never extended by retrying the same action and hoping.
- If the spec file itself changes mid-run, STOP under S6 and say so — do not chase a moving spec.
