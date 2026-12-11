---
name: evaluation
description: "Use when you need to measure how good an agent or skill output is — designing a scoring rubric, building a golden test set, running a blind comparison between two outputs, checking for regressions after a change, or iterating on quality with measured evidence. Use for skill audits scored 0-10, the 52-skill real-task test, ShopExample briefing checks, and HSC Chemistry pack checks. Do NOT use to verify one single deliverable before claiming it is done — that is verification-before-completion — or to audit one skill file for style — that is skill-improver."
---

# Evaluation (Muse)

Measure output quality with numbers that mean something — one phase at a time, one dedicated agent per phase, with a deterministic run contract underneath. The spine is muratcankoylan/agent-skills-for-context-engineering `evaluation` (v1.2.0) and `advanced-evaluation` (v2.1.0), read in full from GitHub on 2026-11-16: multi-dimensional rubrics, stratified test sets, deterministic gates before judge scoring, blind pairwise comparison with position swapping, and bias mitigation. This version keeps that spine and adds what the originals lack: a runnable scoring harness (`scripts/score.py`) instead of simulated outputs, golden test sets built from the user's real work, a baseline-and-regression gate on every change, judge calibration against human spot-checks, fixed token budgets, and a persistence step so each run becomes the next run's baseline.

No performance number is claimed for this skill. It is built to be stronger by method — more checks, tighter contracts, fewer ways to be wrong — not by a measured multiple.

## When to use

- The user asks "how good is this output", "did it get better or worse", or "which of these two is better".
- A skill, agent, prompt, or workflow changed and the change needs a measured before/after.
- A repeated task (ShopExample daily briefing, HSC Chemistry packs, skill audits) needs a standing quality check.
- A new rubric, golden test set, or regression gate has to be built.
- the user asks for the 52-skill real-task test, a skill audit at 10/10, or an eval-driven iteration ("make it better, and prove it").

## When NOT to use

- Verifying one single deliverable before claiming it is done — load `verification-before-completion`. That skill owns per-claim verification of one piece of work; this skill owns systematic measurement across a test set and over time.
- Auditing one skill's files for style, wording, or discoverability — load `skill-improver`. Its 0–10 audit is one input to an eval; this skill measures what the skill *produces* on real tasks.
- Checking one claim inside one report — that is deep-research verification (3-vote round), not an eval run.
- A single quick fact — answer it directly. An eval run on one fact wastes tokens and proves nothing.
- A live price, stock, availability, or account check — check the live source directly.

## Boundary with verification-before-completion

| Question | Owner |
|---|---|
| Is *this* deliverable correct, right now, before I claim it is done? | `verification-before-completion` — one work item, fresh proof commands, VERIFIED / FAILED / UNVERIFIED |
| Is this agent/skill *generally* good, and is it getting better or worse over time? | `evaluation` — a test set, a rubric, a baseline, a regression gate |
| Is this skill file well written and discoverable? | `skill-improver` — 0–10 file audit |

An eval pass never replaces per-deliverable verification: a skill can score 0.92 on its golden set and still ship one wrong file. Run `verification-before-completion` on the deliverable, then run `evaluation` on the system that produced it.

## Effort tiers — scale to the question

Read `references/run-contract.md` for the full contract. The tiers:

| Tier | When | Golden cases | Scoring | Pairwise | Human check |
|---|---|---|---|---|---|
| spot | One output, user wants a fast measured read | 5 cases, deterministic checks only | Deterministic gates + keyword coverage | No | No |
| standard | The default: a real quality question | 20–30 cases, stratified | Deterministic + judge scoring per dimension | Only for the top 3 disputed cases | 3 spot-checks |
| full | High-stakes, a change ships to production, or the user asked for proof | 50+ cases, stratified, versioned | Full scoring + blind pairwise on all subjective cases | Yes, position-swapped, blind | 10% sample, agreement measured |

Never run a full tier on a spot question. Never present a spot tier as a verified quality verdict.

## Phases — one subagent per phase

Every phase reads `references/run-contract.md` and follows it exactly. Every agent brief carries WHO, WHY, WHAT (with boundaries), TODAY's date, and HOW.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Rubric design | `skills/rubric-design/SKILL.md` | Dimensions, level descriptions, weights, per-dimension minima, pass thresholds — from what matters, not what is easy to measure |
| 2. Golden set | `skills/golden-set/SKILL.md` | Test cases from real usage, stratified by complexity, with golden answers and contamination rules; versioned on disk |
| 3. Scoring | `skills/scoring/SKILL.md` | Deterministic gates first, then judge scoring with evidence-first prompts; blind pairwise with position swap for subjective calls |
| 4. Regression | `skills/regression/SKILL.md` | Baseline comparison, per-dimension and per-stratum deltas, regression gate verdict: SHIP / FIX / INVESTIGATE |
| 5. Iterate | `skills/iterate/SKILL.md` | Diagnose the worst dimension and the worst cases, change ONE thing, re-run, log the decision; calibrate the judge against human spot-checks |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. Do not poll for results — results arrive as handoffs; acknowledge the work and wait. A subagent's "success" report is never evidence on its own — verify the files and scores on disk before the next phase starts.

## The order that never changes

```
Deterministic gates → deterministic checks → judge scoring → pairwise → human spot-check
```

1. **Gates first.** Schema valid, required files present, no duplicate ids, rubric weights sum to 1.0, golden set versioned. A failed gate ends the run with verdict FAILED — no judge score can rescue it.
2. **Deterministic checks second.** Machine-checkable facts: required keywords present, forbidden phrases absent, format and counts correct. Run `scripts/score.py` for these.
3. **Judge scoring third.** One score per dimension, evidence quoted before the number, per the scoring sub-skill.
4. **Pairwise fourth, for subjective calls only.** Blind, position-swapped, TIE on disagreement.
5. **Human spot-check fifth, on standard and full tiers.** the user (or a named reviewer) scores a sample; judge–human agreement is measured and reported.

## Rules that never bend

- **Outcomes, not paths.** Score whether the output achieves the goal, never whether it followed one specific sequence of steps. Two different valid routes to the right answer both pass.
- **One number hides failure.** Report every dimension score beside the overall score. Fail the eval when any single dimension falls below its minimum, even when the overall score passes.
- **A score with no evidence is UNMEASURED, never a pass.** Every judge score carries quoted evidence from the output. A dimension with no evidence is reported as UNMEASURED and blocks a SHIP verdict.
- **Never quote the overall mean without its measured coverage.** `score.py` computes each case's overall over scored dimensions only, so a case missing judge dimensions can still score 1.00 from deterministic checks alone. Always write the mean as "overall X.XX, measured on N/M cases (coverage Z%)" and quote `overall_mean_fully_measured` beside it. A mean with coverage below 100% is a partial measurement, never a quality verdict. Standard and full tiers require judge coverage of 100% of the golden set; a run that stops short is INCOMPLETE at its tier.
- **Never simulate a run.** The GitHub original's `evaluator.py` returned 0.7/0.8 defaults for dimensions it could not measure and its runner produced simulated outputs. This skill forbids both: a default score is a lie, and a simulated output is not a run. If a check cannot run, the case is UNMEASURED with the blocker named.
- **Never present a spot tier as a full verdict.** Say the tier, the case count, and what was not checked.
- **Golden sets stay clean.** Eval cases never appear in prompts, examples, or training data for the system under test. A leaked case is removed from the set and its scores discarded.
- **One change per iteration.** Change one thing, re-run, compare against the baseline. Two changes at once make the delta unreadable.
- **Token discipline.** Every run states its budget up front (cases × scoring passes) and stops at the budget. A run that exceeds its budget is reported as INCOMPLETE, not extrapolated.
- **Approval before any outward action.** An eval never sends, posts, or publishes anything on its own.
- **Bengali for study/exam work.** HSC Chemistry eval reports go to the user in Bengali; the report format stays the same, in Bengali.

## Worked examples

**Example 1 — skill audit at 10/10 (standard tier).** the user asks whether the rebuilt `evaluation` skill is really 10/10. Rubric-design picks dimensions: trigger accuracy, return-contract completeness, no vague language, negative boundaries, sub-skill match. Golden-set builds 24 cases from real audit tasks (6 per dimension, stratified simple/medium/complex). Scoring runs deterministic gates (validator says "Skill is valid!") then judge-scores each dimension with quoted evidence. Regression compares against the pre-audit score of 7/10. Iterate fixes the two failing dimensions and re-runs. Report: per-dimension scores, delta +3, verdict SHIP.

**Example 2 — ShopExample daily briefing (standard tier, recurring).** The 8am briefing is evaluated every week on a 20-case golden set built from past briefings: competitor moves (Alfamart store count, Foodi coverage), rollout facts (example-city first, example-port-city month 11, Gazipur month 20), and numbers (contribution per order). Factual accuracy carries weight 0.40 here — a wrong competitor fact is worse than a dull sentence. Regression compares this week's briefing against last week's baseline; a factual-accuracy drop below 0.85 triggers FIX, not SHIP.

**Example 3 — HSC Chemistry pack (spot tier, Bengali).** A Day 7 pack on 2nd Paper organic chemistry is spot-checked on 5 golden cases: IUPAC naming, isomerism, alkanes/alkenes/alkynes. Deterministic checks only — required Bengali terms present, no Roman Bengali, worked examples present. Report in Bengali, 5 minutes of tokens, labelled plainly as a spot check, not a full verdict.

**Example 4 — sample harness run (real input → real output).** Input: `references/rubric-sample.json` + `references/golden-set-sample.jsonl` (6 cases) + `references/results-sample.jsonl`. Command: `python3 scripts/score.py --rubric references/rubric-sample.json --cases references/golden-set-sample.jsonl --results references/results-sample.jsonl --out results.json`. Real output: `cases: 6 passed: 4 failed: 2 pass_rate: 67%`, `overall_mean: 0.86 (pass >= 0.70) measured on 6/6 cases (coverage 100%)`, `overall_mean_fully_measured: 0.86`, `coverage_gate: COMPLETE`, dimension averages `factual_accuracy: 0.90 (n=6), citation_accuracy: 0.65 (n=6), source_quality: 0.62 (n=6)`, failures `skill-audit-evidence: 0.83 (FAIL)` — gate failure on the forbidden phrase "looks good" despite a passing overall score — and `research-citation: 0.72 (FAIL)` — citation_accuracy 0.3 and source_quality 0.3 below the 0.60 minima, plus the forbidden phrase "according to Wikipedia". Three failure modes are visible in one run: a gate beats a passing score, per-dimension minima block a pass, and the headline mean is always printed with its measured coverage — a run with only 3 of 6 cases fully measured would print `overall_mean: 0.86 ... measured on 3/6 cases (coverage 50%)` with `coverage_gate: INCOMPLETE` instead of reading as a pass.

## Eval report format

Every run ends with this exact shape, persisted to `~/workspace/evals/<slug>/run-<date>/report.md` plus `results.json` from `scripts/score.py`. Nothing else is an eval verdict.

```
## Eval report — <what was evaluated> — <tier> — <date>

### Verdict
SHIP / FIX / INVESTIGATE / INCOMPLETE — one line why

### Scores
- overall: X.XX (pass threshold Y.YY) — measured on N/M cases (coverage Z%)
- overall (fully measured cases only): X.XX — the mean over the N fully measured cases; quote this, not the headline mean, when coverage is below 100%
- coverage_gate: COMPLETE / INCOMPLETE
- per dimension: factual_accuracy X.XX (n=N, min ...), completeness X.XX (n=N, min ...), ... (each with its measured n and its minimum)
- per stratum: simple X.XX (n=N), medium X.XX (n=N), complex X.XX (n=N)

### Baseline comparison
- previous overall: X.XX → now: X.XX (delta +/−X.XX)
- worst dimension delta: <dimension> +/−X.XX
- regressions: <case ids that passed before and fail now>

### Failures
- <case id> — <dimension> X.XX — <quoted evidence>

### Unmeasured
- <case or dimension> — <why it could not be measured>

### Bias checks (full tier)
- position consistency: X% — length-score correlation: X.XX — judge–human agreement: X.XX

### Not checked
- <anything in scope that no case covered>
```

Rules for the report:
- A dimension appears in **Scores** only with its evidence quoted in the run files.
- A case that regressed appears in **Baseline comparison** by id — never softened, never omitted.
- If **Unmeasured** is non-empty, the verdict cannot be SHIP.
- If the verdict is FIX or INVESTIGATE, the message must not open with satisfaction ("Done!", "All good!"). Lead with the actual status.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase (rubric-design, golden-set, scoring, regression, iterate).
- `muse.exec` — run `scripts/score.py` for deterministic checks and aggregation; never run a scoring script that simulates outputs.
- `muse.read` / `muse.write` — golden sets, rubrics, and reports live on disk under `~/workspace/evals/<slug>/`; synthesis reads from the persisted evidence, never from memory alone.
- `muse.skill_search` — confirm the skill under test is discoverable; a skill that cannot be found cannot be evaluated fairly.
- `muse.memory_search` — check what is already known about the system under test before building cases from scratch.
- `browser.search` / `browser.open` — ground-truth facts for golden answers come from primary sources read in full; a snippet is never ground truth.
