# Worked example: choosing and budgeting a loop

## Scenario

A team wants an agent to migrate 40 API endpoints from a legacy framework
to a new one over a weekend, unattended, with mergeable results Monday.

Pattern choice by elimination: endpoints are similar artefacts from a
spec (parallel generation fits the shape) but each must compile, pass
tests, and merge without breaking neighbours (continuous PR loop gates).
They are not interdependent enough for an RFC DAG — endpoints share only
the new framework's conventions. Chosen: sequential pipeline per endpoint
(implement → de-sloppify → verify → commit) driven by a continuous loop
over the endpoint list, worktrees in batches of 4, merge queue landing
one PR at a time with CI.

## Budget arithmetic (do this before starting)

- Per endpoint estimate from a timed pilot of 2 endpoints: ~$1.80 and
  25 minutes average. 40 endpoints ≈ $72, ~17 agent-hours, ~4.5 wall
  hours at batch-of-4 parallelism.
- Caps set: `--max-cost` at 1.5× estimate ($110), `--max-duration` 10h,
  per-endpoint retry cap 2, CI auto-fix cap 1. Caps are hard stops; the
  loop reports spend per endpoint so the estimate improves.
- Pilot first: run 2 endpoints attended, inspect diffs, tighten the spec
  (naming, error-envelope, auth decorator) — spec quality is the
  multiplier on every later iteration.

## State files

`SPEC.md` (migration rules + examples), `ENDPOINTS.md` (checklist with
status per endpoint), `SHARED_TASK_NOTES.md` (conventions discovered,
dead ends, framework quirks). The loop updates ENDPOINTS.md and notes at
each iteration end; a human checking in Sunday reads two files, not 40
transcripts.

## Failure handling in the run

Endpoint 17 fails CI twice (auth middleware difference): loop marks it
blocked in ENDPOINTS.md with the failing test name, moves on — one
blocked unit must not stall 23 remaining. Endpoint 23's PR conflicts
with 21's shared helper: merge queue rebases 23, re-runs CI, lands.
Cost cap warning at 80% spend posts to the team channel; loop continues
to the hard cap then stops cleanly with a summary, mid-list if needed.

Monday result shape: 36 merged, 3 blocked with reasons, 1 not attempted
(cost cap), total spend reported, notes file capturing conventions for
the remaining manual work. That is a successful loop: bounded, auditable,
and honest about what it did not do.

## Budget/stop-condition checklist for any loop

- [ ] Pilot iteration timed and costed attended.
- [ ] Hard caps: cost, duration, iterations — at least two of three.
- [ ] Per-unit retry caps; blocked units skipped, not looped on.
- [ ] Verification gate independent of implementer (tests/CI/review).
- [ ] State files updated per iteration; human-steerable.
- [ ] Spend/progress reporting channel chosen.
- [ ] Least-privilege credentials; sandbox/worktree isolation.
- [ ] Completion signal external and checkable.
