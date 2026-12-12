---
name: eval-harness
description: Eval-driven development for agent and AI features — define capability and regression evals before building, grade with deterministic code, rules, model judges, or humans, and track pass@k versus pass^k reliability with cost and latency. Use when setting pass/fail criteria for agent tasks, building regression suites for prompt or model changes, or benchmarking reliability across versions.
---

# Eval Harness

Unit tests check code. Evals check behaviour that is probabilistic: agent
tasks, prompts, model upgrades. The discipline is the same — write the
criteria before the implementation, run them on every change, and treat a
regression as a failing test, not a vibe.

## Two kinds of eval

- **Capability evals** ask "can it now do something it couldn't?" New
  feature, new tool, harder task family. Some failure is expected early;
  the trend is the signal.
- **Regression evals** ask "did we break what worked?" These guard shipped
  behaviour and should be near-absolute: a regression failure blocks release
  until understood.

Keep both, labelled. A single blended score hides exactly the trade-off you
need to see.

## Writing a good eval case

Each case states: the task/input, the environment or fixtures, success
criteria as checkable assertions, and what output is expected. Prefer
criteria a grader can decide without taste: file contains X, tests pass,
answer cites the right source, no tool call touched production data. Include
adversarial and edge inputs deliberately — the happy path is the least
informative case you own. Freeze a held-out set that prompt-tuning never
sees, or you will overfit to your own examples.

## Choosing graders

1. **Code grader** — deterministic assertions (tests, schema checks, grep,
   exact values). Cheapest and most trustworthy; use wherever possible.
2. **Rule grader** — regex/format/constraint checks for shape, not quality.
3. **Model judge** — rubric-scored evaluation for open-ended quality
   (structure, edge-case handling, clarity). Calibrate it: score a sample by
   hand, check agreement, give the judge the rubric and examples, and never
   let the model that produced output be its only judge.
4. **Human grader** — for security-sensitive, ambiguous, or high-stakes
   outputs. Slow by design; spend it where automation is not credible.

A flaky grader in a release gate trains everyone to ignore the gate. Measure
grader variance (same output, repeated grading) before trusting it.

## Metrics: pass@k vs pass^k

- **pass@k** — at least one success in k attempts. Measures capability under
  retries. Sensible target for capability evals: pass@3 ≥ 0.90.
- **pass^k** — all k attempts succeed. Measures reliability. For
  release-critical regressions, pass^3 = 1.00 is the bar.
- Always report cost and latency alongside: a pass-rate gain bought with
  3× tokens or 10× time is a trade-off, not a pure win.

## Workflow

1. **Define before building.** Write capability + regression cases and the
   thresholds that mean "done". Ten minutes here prevents arguing about
   done later.
2. **Baseline.** Run the suite against the current system; record results
   with model/prompt versions. No baseline, no claim of improvement.
3. **Implement**, running the fast subset continuously.
4. **Evaluate fully**, including held-out cases, and report per-case
   pass/fail with attempt counts — not just the aggregate.
5. **Version evals with the code** they judge; store definitions, run logs,
   and baselines in the repo so results are reproducible.

## Example

Adding authentication: capability cases — register, log in, wrong password
rejected, session persists, logout clears. Regression cases — public routes
still public, API shapes unchanged. Graders: code assertions for all of the
above; human review for the password-storage choice. Report: capability
5/5 (pass@3 100%), regression 3/3 (pass^3 100%), cost/task +4%. Ship.

## Pitfalls

- Tuning prompts against the eval set, then reporting the same set as proof.
- Model judges with vague rubrics ("rate quality 1–5") and no calibration.
- Slow suites nobody runs; keep a fast gate and a full nightly run.
- Chasing pass rate while ignoring cost/latency drift.

## Verification gate

A change is eval-verified when: baseline and new results are both recorded
with versions, regressions meet their threshold on held-out cases, grader
type is named per case, and cost/latency deltas are in the report.

## Deep-dive references

- `references/eval-mechanics.md`
