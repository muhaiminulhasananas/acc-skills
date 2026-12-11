---
name: regression
description: "Use when an evaluation run has fresh scores and a baseline to compare against: compute per-dimension and per-stratum deltas, list regressions by case id, and return a SHIP, FIX, or INVESTIGATE verdict."
---

# Regression (Evaluation, Phase 4)

Your job: compare the fresh scores against the baseline and decide whether the change ships. You change nothing. You return deltas and a verdict.

## What you receive

The fresh `results.json` (phase 3), the baseline run directory (copied to `<run_dir>/baseline.json` — never edited in place), the rubric thresholds, and the effort tier. Read `references/run-contract.md` first and follow it exactly.

## Steps

### 1. Confirm the baseline is comparable

- Same rubric version (or record the rubric diff), same golden-set version, same tier. A baseline from a different rubric or set is not a baseline — report NO BASELINE and stop with verdict INVESTIGATE.
- When no baseline exists (first run), record the fresh scores as the new baseline in `<run_dir>/baseline.json` and return verdict SHIP only when every dimension clears its minimum; otherwise FIX.

### 2. Compute deltas

- Overall delta: current overall minus baseline overall, to 2 decimal places.
- Per-dimension deltas: one number per rubric dimension, with the direction named (improved / regressed / unchanged).
- Per-stratum deltas: one number per complexity stratum, with the case count beside it. A stratum with fewer than 3 cases is reported as low-sample, not as a verdict.
- Never report a delta without the two numbers it came from.

### 3. List regressions by case id

- A regression is a case that passed in the baseline and fails now. List every one by id, with the dimension that dropped and the quoted evidence.
- A case that failed before and fails now is a standing failure, not a regression — list it separately.
- A case that improved is listed under improvements, with the same evidence rule.

### 4. Apply the gate

- **SHIP** — overall at or above `pass_overall`, every dimension at or above its minimum, zero regressions, zero UNMEASURED cases.
- **FIX** — overall below threshold, or any dimension below its minimum, or any regression. Name the failing dimensions and cases.
- **INVESTIGATE** — baseline not comparable, results contradictory across strata (one stratum up sharply, another down sharply), bias checks tripped (position consistency below 0.80, length-score correlation above 0.40, judge–human agreement below 0.70), or 3 iterate cycles already spent.
- **INCOMPLETE** — the run exceeded its budget or a gate failed partway. Report the cases run so far, never extrapolate the rest.

### 5. Persist

- Write `<run_dir>/regression.json`: baseline run id, current run id, deltas, regressions, improvements, verdict.
- Append one line to `~/workspace/evals/<slug>/history.md`: date, tier, overall, delta, verdict.

## Return contract

Return exactly this, nothing else:

- **baseline_run:** run id and rubric/set versions, or NO BASELINE.
- **overall_delta:** current minus baseline, with both numbers — each quoted with its measured coverage (fully measured cases / total), never as a bare mean.
- **coverage:** current run's `measured_coverage`, `fully_measured_cases`, `overall_mean_fully_measured`, `coverage_gate`; baseline's coverage beside it when a baseline exists. A delta between two runs with different coverage is flagged, not silently compared.
- **per_dimension_deltas:** one line per dimension.
- **per_stratum_deltas:** one line per stratum with case counts.
- **regressions[]:** case ids that passed before and fail now, with evidence.
- **improvements[]:** case ids that improved, with evidence.
- **verdict:** SHIP / FIX / INVESTIGATE / INCOMPLETE, with one line why.

## Rules

- Deltas without both source numbers are not deltas — they are guesses.
- A regression is never softened or omitted. One regressed case blocks SHIP.
- Never compare across different rubric or golden-set versions without naming the diff first.
- Never change the system under test to make the numbers pass — that is the next phase's job, and only one change per cycle.
