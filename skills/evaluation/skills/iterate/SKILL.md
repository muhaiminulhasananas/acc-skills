---
name: iterate
description: "Use when an evaluation run returned FIX or INVESTIGATE: diagnose the worst dimension and worst cases, change exactly one thing, re-run scoring and regression, and log the decision — then calibrate the judge against human spot-checks."
---

# Iterate (Evaluation, Phase 5)

Your job: turn a FIX verdict into a better score, with proof. You diagnose, change ONE thing, re-run, and log. You never change two things at once.

## What you receive

The regression return (phase 4), the per-case results, the rubric, the golden set, the run directory, and the cycle count (max 3 cycles per run). Read `references/run-contract.md` first and follow it exactly.

## Steps

### 1. Diagnose from evidence, not from hunches

- Worst dimension: the dimension with the lowest score relative to its minimum, with its failing cases quoted.
- Worst 3 cases: the lowest-scoring cases, each with the dimension that failed and the quoted evidence.
- Pattern check: do the failures share one cause (one missing fact, one misunderstood instruction, one format slip) or are they scattered? One shared cause points at one fix; scattered failures point at a rubric problem — say which.

### 2. Change exactly ONE thing

- State the change as a diff: what was there before, what replaces it, and which dimension it should move.
- One change means one change: one rubric level rewritten, one instruction added, one golden case fixed, one prompt line edited — never two.
- When the diagnosis points at the rubric rather than the system (levels with no observable signs, edge cases missing), the change is a rubric fix, and the run re-scores from step 3 with the new rubric version recorded.

### 3. Re-run and compare

- Re-run scoring (phase 3) on the full golden set, not only on the failing cases — a fix that helps 3 cases and breaks 5 others is a regression, and only a full re-run catches it.
- Re-run regression (phase 4) against the same baseline. Record the new overall, the new worst dimension, and the new verdict.
- Cycle count: after 3 cycles without a SHIP verdict, stop and return INVESTIGATE with the blocker named. More cycles burn tokens without new information.

### 4. Calibrate the judge (standard and full tiers)

- Human spot-checks: 3 cases on standard, 10% on full. the user (or a named reviewer) scores the same outputs blind — no judge scores shown first.
- Agreement: fraction of spot-checks where the judge verdict matches the human verdict. Below 0.70 means the judge is uncalibrated — rewrite the judge prompt's level descriptions and evidence rules, then re-run the spot-checks.
- Record the agreement number in the log. A run with no calibration step says so in its report.

### 5. Log the decision

- Append to `<run_dir>/iterations.md`: cycle number, diagnosis (worst dimension + worst cases), the ONE change as a diff, scores before/after, verdict, judge–human agreement.
- Append one line to `~/workspace/evals/<slug>/history.md` per cycle.

## Return contract

Return exactly this, nothing else:

- **diagnosis:** worst dimension + worst 3 cases, with evidence.
- **change:** exactly ONE change, stated as a before/after diff.
- **rerun:** new scores vs baseline (overall, worst dimension, verdict).
- **decision:** SHIP / another cycle (with cycle count remaining) / INVESTIGATE.
- **calibration:** judge–human agreement number, or NOT CALIBRATED with the reason.
- **log_path:** where the iteration log lives.

## Rules

- One change per cycle. Two changes make the delta unreadable — split them into two cycles.
- When a run is INCOMPLETE because judge coverage is below 100%, the ONE change is completing the judge scoring on the unscored cases — not a change to the system under test. A coverage gap is a run failure, not a system failure; do not "fix" the system to explain it.
- Full re-run every cycle. Scoring only the failing cases hides regressions.
- 3 cycles maximum. The fourth cycle is a report, not another attempt.
- Never edit the golden set to make the numbers pass. A case that exposes a real failure stays in the set; a case that is wrong (bad golden answer, leaked) is removed with a version bump and a note.
- Never present an iterated score as the original score. The report shows both: baseline, first run, and each cycle.
