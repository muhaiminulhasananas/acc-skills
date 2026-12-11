---
name: continuous-agent-loop
description: Design autonomous agent loops that iterate safely — clear stop conditions, quality gates between iterations, eval checks, budgets, and recovery from failure. Use when an agent must work repeatedly toward a goal without a human steering each step.
---

# Continuous Agent Loop

An agent loop is a while-loop with judgment inside. The engineering is not in making it iterate — it's in making it stop, prove progress, and fail safely. Design those controls first; the iteration body is the easy part.

## Choose the loop shape

- **Sequential refinement** (default): one agent improves one artifact per pass — draft, critique, revise. Best when quality is the bottleneck.
- **Pipeline/DAG**: work decomposes into ordered stages or a dependency graph (spec → implement → test → review), each stage gated. Best for build tasks with natural phases.
- **Parallel exploration**: many candidate solutions generated independently, then selected/merged. Best when the solution space is wide and evaluation is cheap and reliable.
- **PR/CI loop**: agent proposes changes, automated checks and review gate merging. Best when changes must land in a shared codebase under existing controls.

Pick the simplest shape that fits. Parallelism without a trustworthy evaluator just produces more candidates to be wrong about.

## The contract every loop needs

Write these down before the first iteration:

1. **Goal and done-condition** — measurable, not vibes: "all tests pass and lint is clean", not "code is good". If done can't be checked, the loop can't stop.
2. **Iteration budget** — max passes, max wall-clock, max spend. Whichever hits first ends the loop with a report, not silence.
3. **State** — what persists between iterations (artifact, findings log, attempted approaches). Persist to disk/files, not just conversation, so a crash or restart resumes instead of restarting.
4. **Gate** — what must pass for an iteration's output to be accepted (tests, eval score, schema validation, human approval for irreversible steps).
5. **Escalation** — when the loop must stop and ask: budget exhausted, same failure twice, gate regressing, or an action outside its mandate.

## Iteration discipline

Each pass: read current state → make **one** bounded change or attempt → run the gate → record outcome (kept / reverted / failed, and why) → decide continue, pivot, or stop.

- Keep the best-so-far artifact separately; a worse iteration never overwrites a better one.
- Log attempts, including failures, so the loop doesn't retry identical approaches. "Tried X, failed because Y" is state.
- Shrink scope when stuck: if the whole goal resists, complete a verifiable slice and re-plan.

## Failure modes and recovery

| Failure | Detection | Recovery |
|---|---|---|
| Thrashing (same fix reverted/reapplied) | Attempt log shows repeats | Force a different strategy or escalate |
| Gate gaming (passing checks, worse artifact) | Eval vs. real quality diverge | Strengthen gate; add held-out checks |
| Slow drift from goal | Periodic goal restatement check | Re-anchor on done-condition; prune scope |
| Runaway cost | Budget counters | Hard stop at budget; report partial progress |
| Environment failure (tool/API down) | Repeated infra errors | Back off, then stop — don't burn budget retrying |
| Silent corruption of state | Gate passes on stale artifact | Version state; verify before each pass |

Recovery principle: a loop that stops and reports clearly beats one that keeps going hopefully. Partial progress with an honest log is a success mode.

## Safety rails

- Irreversible or external actions (sending, publishing, deleting, spending) sit behind human approval or a pre-authorized, narrowly-scoped allowance — never loop-discretion.
- Sandbox side effects where possible: branches, drafts, staging. The loop earns promotion through gates.
- Make the loop observable: a human should be able to read the log mid-run and know what it's doing, what it tried, and what it will do next.

## Example

Goal: "Migrate module M to the new API; done when its test suite passes against the new client and no old-client imports remain." Budget: 8 iterations. Each pass converts one file, runs tests, keeps or reverts. Two consecutive failures on the same file → escalate with the log. Result after 5 passes: done-condition verified by grep + test run, reported with the attempt log.

## Verification gate (before trusting a loop design)

- [ ] Done-condition is checkable by a tool or explicit criteria, not self-assessment alone.
- [ ] Budgets (iterations, time, cost) are set and enforced outside the agent's discretion.
- [ ] Best-so-far is preserved; regressions revert.
- [ ] Attempt log prevents repeats and survives restarts.
- [ ] Escalation triggers are named, and stopping produces a useful report.
