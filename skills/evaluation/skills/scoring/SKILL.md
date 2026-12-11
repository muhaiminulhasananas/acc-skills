---
name: scoring
description: "Use when an evaluation run has a rubric and a golden set: score each case — deterministic gates first, then deterministic checks, then judge scoring with evidence-first prompts — and blind pairwise comparison with position swap for subjective calls."
---

# Scoring (Evaluation, Phase 3)

Your job: score every case in the golden set against the rubric, in the order that never changes: gates, deterministic checks, judge scoring, pairwise. You do not compare against a baseline and you do not change anything. You return per-case scores with quoted evidence.

## What you receive

The rubric (phase 1), the golden set (phase 2), the outputs under test, the effort tier, and the run directory. Read `references/run-contract.md` first and follow it exactly.

## Steps

### 1. Run the deterministic gates

- Schema valid, required files present, no duplicate case ids, rubric weights sum to 1.0, golden set version stamped.
- A failed gate ends the run for the affected cases with verdict FAILED and the failed check named. No judge score can rescue a failed gate. Record the gate result per case before any scoring.

### 2. Run the deterministic checks

- First write one line per case to `<run_dir>/results.jsonl` with `case_id` and the full `output` (add `judge_scores` in step 3). Then run `python3 ~/.claude/skills/evaluation/scripts/score.py --rubric <run_dir>/rubric.json --cases <run_dir>/golden-set.jsonl --results <run_dir>/results.jsonl --out <run_dir>/results.json` for the machine-checkable dimensions: required-keyword coverage and forbidden-phrase gate.
- Re-run the script after step 3, once `judge_scores` are in the file, to produce the final aggregate.
- The script reports keyword coverage, labelled as coverage — a required keyword present in the output is "mentioned", never "verified". Verification of a claim belongs to `verification-before-completion`, not to a substring match.
- Any case the script cannot check is UNMEASURED with the blocker named. A blocked check is never a pass.

### 3. Judge-score the remaining dimensions

- For each dimension the deterministic checks do not cover, write one judge prompt per case: task description, the output under test, the golden answer, the dimension's level descriptions with observable signs, and a request for structured judgment.
- **Judge-score every case in the golden set on standard and full tiers — no subsample.** A judge pass that covers only part of the set leaves the rest UNMEASURED, and the run is INCOMPLETE at its tier (see the run contract's coverage rule). If the budget runs out mid-pass, stop, run `score.py` on the cases scored so far, and report INCOMPLETE with the coverage achieved — never extrapolate the unscored cases and never proceed to a SHIP verdict.
- Evidence-first prompting: the judge lists quoted evidence from the output BEFORE emitting any number. A score with no quoted evidence is discarded and re-scored once; a second failure leaves the dimension UNMEASURED.
- The judge must not be the same model family that produced the output under test. When that cannot be avoided, say so in the return and cap confidence at 0.7.
- Scale: use the rubric's 1.0 / 0.8 / 0.6 / 0.3 / 0.0 levels. Never invent a finer scale, and never return a default score (the original's 0.7/0.8 defaults are forbidden).

### 4. Blind pairwise comparison — subjective calls only

- Use pairwise comparison only when two outputs compete on a subjective dimension (tone, clarity, style) and no ground truth decides it.
- Blind: strip model names, file paths, and any label that reveals which output came from where before judging.
- Position swap: judge twice, once per position order. Agreement returns the winner with averaged confidence; disagreement returns TIE with confidence 0.5 and `bias_detected: true`.
- Length rule: the judge prompt states that length alone earns nothing and padding counts against completeness.

### 5. Persist

- The `<run_dir>/results.jsonl` file from step 2 now carries `judge_scores` per case as well: case id, gate result, dimension scores with evidence quotes, overall score, verdict (PASS / FAIL / UNMEASURED).
- The final `scripts/score.py` run writes the aggregate to `<run_dir>/results.json` (overall, per-dimension averages, per-stratum pass rates, failures list).

## Return contract

Return exactly this, nothing else:

- **scored:** number of cases scored, per stratum.
- **coverage:** fully measured cases / total cases, `measured_coverage`, `overall_mean_fully_measured`, `coverage_gate` (COMPLETE / INCOMPLETE) — copied from the final `results.json`, never re-typed from memory.
- **per_case[]:** each with `case_id`, `gate`, `dimension_scores{}` (each: `score`, `level`, `evidence[]`), `overall`, `verdict`.
- **pairwise[]:** each comparison with `winner`, `confidence`, `position_consistent`, or TIE with `bias_detected`.
- **unmeasured[]:** each case or dimension that could not be measured, with the blocker named.
- **paths:** `results.jsonl` and `results.json` locations.

## Rules

- Gates before checks before judges before pairwise. Never reorder.
- Evidence before the number, always. No evidence, no score.
- Never simulate an output or a score. A run that did not execute is UNMEASURED.
- Never score your own output as the judge when you also produced the output under test — hand that case to a different agent or mark it UNMEASURED.
- If the tier is spot, stop after step 2 and say plainly the result is a spot check, not a full verdict.
