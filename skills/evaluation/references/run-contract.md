# Evaluation — Run Contract

The deterministic spine of every evaluation run. Every phase reads this file and follows it exactly — it is what makes runs checkable instead of vibes.

## Effort tiers — scale to the question

| Tier | When | Golden cases | Scoring | Pairwise | Human check |
|---|---|---|---|---|---|
| spot | One output, user wants a fast measured read | 5 cases, deterministic checks only | Deterministic gates + keyword coverage | No | No |
| standard | The default: a real quality question | 20–30 cases, stratified | Deterministic + judge scoring per dimension | Only for the top 3 disputed cases | 3 spot-checks |
| full | High-stakes, a change ships to production, or the user asked for proof | 50+ cases, stratified, versioned | Full scoring + blind pairwise on all subjective cases | Yes, position-swapped, blind | 10% sample, agreement measured |

Never run a full tier on a spot question. Never present a spot tier as a full verdict.

## Constants — fixed for every run

- `CASES_SPOT = 5`, `CASES_STANDARD_MIN = 20`, `CASES_STANDARD_MAX = 30`, `CASES_FULL_MIN = 50`
- `PASS_OVERALL = 0.70` — general use; `PASS_HIGH_STAKES = 0.90` — safety-critical or submission work (SME grant form, exam packs)
- `PER_DIMENSION_MIN = 0.60` — general use; a dimension below its minimum fails the run even when the overall score passes
- `STRATA = simple / medium / complex / very_complex` — every standard and full set covers at least 3 strata; no stratum holds more than 50% of cases
- `JUDGE_PASSES_PAIRWISE = 2` — one pass per position order; disagreement returns TIE with confidence 0.5
- `HUMAN_SPOT_STANDARD = 3`, `HUMAN_SPOT_FULL_FRACTION = 0.10` — human spot-check sample sizes
- `MAX_ITERATIONS_PER_RUN = 3` — after 3 iterate cycles without a SHIP verdict, stop and report INVESTIGATE with the blocker named
- `BUDGET` — stated up front per run as `cases × scoring passes`; a run that exceeds its budget is INCOMPLETE, not extrapolated

## Score levels — fixed for every dimension

| Level | Score | Meaning |
|---|---|---|
| excellent | 1.0 | All checks pass, no errors |
| good | 0.8 | Minor errors that do not affect main conclusions |
| acceptable | 0.6 | Major points correct, minor inaccuracies present |
| poor | 0.3 | Significant errors in key points |
| failed | 0.0 | Fundamental errors that invalidate the output |

A level with no quoted evidence is UNMEASURED. There is no default score: the original's 0.7/0.8 defaults are forbidden here.

## Default rubric weights

Weights sum to 1.0. Rubric-design may re-weight per use case and must record the reason.

| Dimension | Weight | When to raise it |
|---|---|---|
| factual_accuracy | 0.30 | Knowledge tasks, ShopExample briefings, exam packs → 0.40 |
| completeness | 0.25 | Research tasks, reports |
| citation_accuracy | 0.15 | Trust-sensitive contexts, sourced reports |
| source_quality | 0.10 | Authoritative outputs |
| tool_efficiency | 0.20 | Cost-sensitive systems |

## Structured returns — every agent returns exactly these fields

Prose is not a return contract. Each phase's sub-skill repeats its own schema; the shapes below are the shared vocabulary.

**Rubric return:** `dimensions[]` (each: `name`, `weight`, `description`, `levels[]` with `score`, `label`, `description`, `observable_signs[]`, `edge_cases[]`), `pass_overall`, `per_dimension_minima{}`, `rationale` (one line per weight choice).

**Golden-set return:** `version` (e.g. `v1`), `cases[]` (each: `id`, `prompt`, `complexity`, `tags[]`, `expected_claims[]`, `required_keywords[]`, `must_not_contain[]`, `golden_answer` or `golden_answer_path`), `stratum_counts{}`, `contamination_notes`, `path` (where the set lives on disk).

**Scoring return (per case):** `case_id`, `gate` (PASS / FAIL with the failed check named), `dimension_scores{}` (each: `score`, `level`, `evidence[]` — quotes from the output), `overall`, `verdict` (PASS / FAIL / UNMEASURED), `judge_notes`.

**Regression return:** `baseline_run`, `current_run`, `overall_delta`, `per_dimension_deltas{}`, `per_stratum_deltas{}`, `regressions[]` (case ids that passed before and fail now), `improvements[]`, `verdict` (SHIP / FIX / INVESTIGATE).

**Iterate return:** `diagnosis` (worst dimension + worst 3 cases, with evidence), `change` (exactly ONE change, stated as a diff), `rerun` (new scores vs baseline), `decision` (SHIP / another cycle / INVESTIGATE), `log_path`.

**Report return:** the eval report format from the main SKILL.md, plus `run_dir` (where `report.md` and `results.json` live).

## Run directories

Every run persists under `~/workspace/evals/<slug>/run-<YYYY-MM-DD>/`:

- `rubric.json` — the rubric as scored (weights, levels, thresholds)
- `golden-set.jsonl` — the cases as run (version stamped)
- `results.jsonl` — one line per case: case id, output reference, dimension scores, evidence
- `report.md` — the eval report in the main SKILL.md format
- `baseline.json` — the baseline this run compared against (copied, never edited in place)

A run with no persisted files did not happen. Scores quoted from memory alone are not evidence.

## Bias checks — full tier only

- **Position consistency:** fraction of pairwise comparisons where both position orders agree. Below 0.80 is a bias warning; below 0.70 blocks SHIP.
- **Length-score correlation:** correlation between output length and score across cases. Above 0.40 is a length-bias warning.
- **Judge–human agreement:** fraction of human spot-checks where the judge verdict matches the human verdict. Below 0.70 means the judge is uncalibrated — recalibrate before the next run.
- **Self-enhancement check:** the judge must not be the same model family that produced the output under test. When that cannot be avoided, say so in the report and cap confidence at 0.7.

## Coverage rule — the mean is never quoted alone

`score.py` computes each case's overall over scored dimensions only, so a
case missing judge dimensions can still score 1.00 from deterministic
checks alone. The aggregate therefore reports `fully_measured_cases`,
`measured_coverage` (fraction of cases with no missing dimension),
`overall_mean_fully_measured` (mean over fully measured cases only), and
`coverage_gate` (COMPLETE only when every case is fully measured).

- Never quote `overall_mean` without its measured coverage
  (`fully_measured_cases / total_cases`). A mean with coverage below 1.00
  is not a quality verdict on the run — it is a partial measurement.
- Standard and full tiers require judge coverage of 100% of the golden
  set: every case judge-scored on every judge dimension. A run that stops
  short is INCOMPLETE at its tier, whatever its mean says.
- Spot tier is exempt for judge dimensions by design (deterministic
  checks only), but its deterministic coverage must still be 100% — a
  case the deterministic checks could not run is UNMEASURED, never passed.
- The regression SHIP gate already requires zero UNMEASURED cases; the
  coverage fields are what make that gate visible in the headline.

## Stop conditions

- Budget exceeded → stop, report INCOMPLETE with the cases run so far.
- Gate failure → stop, verdict FAILED, no judge scoring.
- 3 iterate cycles without SHIP → stop, verdict INVESTIGATE.
- Golden set contamination found → stop, remove the leaked cases, discard their scores, re-run.
- A check cannot run (tool down, access missing, rate-limited) → the affected cases are UNMEASURED, never passed. A blocked check is never a passed check.
