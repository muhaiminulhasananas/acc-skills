# Execution Contract (Implement Spec)

The deterministic spine every phase follows exactly. Constants, schemas, and checklists live here so the main skill and the sub-skills cannot drift apart.

## Constants — fixed budgets

| Constant | Value | On breach |
|---|---|---|
| Clarification rounds (S1) | At most 2 | STOP the run |
| Fix attempts per failed gate (S2) | At most 2 | STOP that step |
| Parallel implementers | At most 3 | Queue the rest |
| Milestone size (large tier) | At most 10 steps | Split and re-map |
| Steps per tier boundary | small ≤ 5, standard 6–20, large > 20 | Re-tier when the map grows past a boundary |

## Tracker — `~/workspace/impl/<slug>/tracker.md`

Created by intake, owned by mapping, updated by execution, closed by verification-close. One file, the single source of truth for the run. Schema:

```markdown
# Implementation tracker — <spec title>
- spec source: <file path, pasted text, or repo path + commit>
- tier: small | standard | large
- date started: <YYYY-MM-DD>
- status: running | stopped-<code> | complete

## Step map
| # | Spec section | Step | Depends on | Acceptance | Verification command | Status | Evidence |
|---|---|---|---|---|---|---|---|
| 1 | §2.1 | ... | — | ... | ... | open \| done \| blocked-<code> | <quoted output, or —> |

## Stops
- <code>: <step>, <quoted evidence>, <date>

## Out of scope
- <anything the spec does not ask for, noted when it appears>

## Run stats
- steps done: X / Y | gates passed: X | gates failed: X | fix attempts used: X | stops: <codes>
```

Rules for the tracker:

- Every step from the map appears as one row. No step is added during execution — a new step goes through mapping first, or the run stops under S3.
- Status `done` requires the Evidence cell to hold quoted verification output. An empty Evidence cell with status `done` is a tracker defect; verification-close must flag it.
- Status `blocked-<code>` uses the stop codes S1–S6 from the main skill.

## The verification gate — after every step, no exceptions

1. **IDENTIFY:** the verification command from the step's map row. No command in the map means the step was never ready — send it back to mapping.
2. **RUN:** execute the full command fresh with `muse.exec`. Read the full output and the exit code.
3. **READ:** count failures. A nonzero exit code is a fail. Output that "looks right" with no exit code is not a pass.
4. **DECIDE:** pass → quote the output in the tracker and mark the step done. Fail → one fix attempt (at most 2 per step), then re-run the gate from step 1.
5. **STOP:** after the second failed fix attempt, mark the step `blocked-S2`, keep the failing output in the tracker, and report. Do not start the next dependent step.

What counts as evidence, by claim:

| Claim | Requires | Not sufficient |
|---|---|---|
| Tests pass | Test command output: 0 failures | A previous run, "should pass" |
| Build succeeds | Build command: exit 0 | Linter passing |
| Linter clean | Linter output: 0 errors | Partial check |
| Behaviour works | The named check run and quoted (function output, screen state, API response) | Code changed |
| Requirement met | Line-by-line check against the spec section | Tests passing alone |
| Step done | Gate evidence quoted in the tracker | Agent reports "success" |

## Stop codes — S1–S6

Defined in the main skill. Every stop records: code, step number, quoted evidence, date, and the exact next question for the user. A stopped run still gets a close-out report from verification-close.

## Brief discipline

Every `subagent.spawn` brief carries WHO, WHY, WHAT (with boundaries), TODAY's date, and HOW (this contract + the sub-skill file path). A brief missing any of the five is incomplete — fix it before dispatching.

## Return schemas

- **Intake returns:** `spec_source`, `readiness` (go / stop), `ambiguities[]` (spec section + verbatim quote), `effort_tier` with one line why, `tracker_path`, `out_of_scope[]`.
- **Mapping returns:** the completed step-map table (every row with acceptance + verification command), `task_graph` (step → depends-on), `frontier[]` (steps ready now), `unmappable[]` (spec sections with no testable step, quoted).
- **Execution returns, per step:** `step`, `files_changed[]`, `gate` (pass / fail), `evidence` (quoted output), `fix_attempts_used`, `status` (done / blocked-<code>).
- **Verification-close returns:** `steps_verified` (X / Y), `reverification[]` (per step: command re-run, result), `defects[]` (tracker rows marked done without evidence, gates skipped), `close_out_report_path`, `not_verified[]`.

## Salvage rules

- A failed step never discards the run: completed steps keep their evidence in the tracker, and the close-out report lists them as done.
- A failed gate never blocks an independent step: execution continues with frontier steps that do not depend on the blocked one, and reports the blocker.
- If the spec file itself changes mid-run, STOP under S6, re-run intake on the new version, and say so in the report.
