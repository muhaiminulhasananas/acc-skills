---
name: benchmark-optimization-loop
description: Run a bounded, measurement-led improvement loop — define the user outcome and hard constraints, freeze a benchmark and baseline, test one-hypothesis variants, and promote only the best admissible result with reproducible commands. Use for repeated improvements to correctness, quality, completion, reliability, speed, or cost, including recursive or hyperparameter search.
---

# Benchmark Optimization Loop

Optimisation without a frozen yardstick is just editing with confidence. This skill keeps the search honest: outcome first, metric second, variants third, promotion last.

## 1. Frame before measuring

Write down, before touching code:

- **Outcome**: what the user can do better when this succeeds (not "make it faster" — faster *at what, for whom*).
- **Primary metric** with unit and direction: p95 latency, cost per resolved task, mismatch count, completion rate, rubric score…
- **Hard constraints** that must stay green regardless of the metric: correctness tests, safety checks, output completeness, budget ceilings. These are gates, not trade-offs, unless the user explicitly reclassifies one.
- **Budget**: maximum variants, wall-clock, spend, and data impact. "Try 50 recursive optimisations" still gets a bound.
- **Why this metric proxies the outcome** — and where the proxy can lie. Improving a proxy is not proof the outcome improved.

If a material threshold or trade-off is genuinely undecided, propose a concrete default and get the user's call. A plan-only request stays a plan; paid calls, production load, and deployment keep their own authorisation.

## 2. Freeze the benchmark

- Representative inputs, versioned. Expected results derived **independently** of the candidate implementation — never copied from its output.
- Evaluator/rubric versioned and frozen for the comparison. For subjective quality, calibrate the rubric on accepted examples and record reviewer disagreement; the optimiser's self-score is not acceptance evidence.
- Baseline measured under recorded conditions: implementation, inputs, evaluator, environment, exact command.
- Reserve independent acceptance cases the tuning loop never sees, where feasible. A replay of known cases is regression evidence, not generalisation evidence. Once acceptance feedback informs tuning, those cases become development data — get fresh ones for the final check, or state plainly that independent acceptance wasn't possible.

## 3. Run variants like experiments

Each variant tests **one hypothesis** ("batching cuts round trips", not "batching + caching + parallelism"). Same inputs, same evaluator, comparable conditions. Keep a ledger row per run:

`variant · hypothesis · exact command · versions · cases run · primary result · hard-constraint results · failures/timeouts/retries and their cost · decision`

Failures stay in the denominator. If a statistic covers successes only, report failure and timeout rates beside it, and distinguish single attempts from complete tasks.

Illustrative ledger (invented numbers, real shape):

```text
baseline   current path        npm run job                 120s  correct  —
batch-500  fewer round trips   npm run job -- --batch 500   42s  correct  candidate
parallel-8 more workers        npm run job -- --workers 8   31s  FAILED   rate-limited; reject
```

Note the fastest row loses: it broke a hard constraint. For a correctness goal the same logic flips — a variant that is quick because it skips hard periods is rejected for incompleteness, however clean its mismatch count looks.

## 4. Stop rules

Stop searching when any of these fires: goal reached; improvement inside measurement noise; a hard constraint fails; budget exhausted; variants start changing more variables than the ledger can explain. Keep the prior accepted winner and report the remaining gap honestly. Say "best measured admissible variant", not "optimum", unless the space was truly exhausted.

## 5. Changing the yardstick

If a sample or evaluator turns out wrong, document the evidence. A revision that changes what success *means* needs user confirmation; version it, rerun baseline and candidate under the new rules, and keep the original evidence. Never quietly lower the standard to make a variant pass.

## Promotion gate

A variant becomes the default only when all hold:

- [ ] Correctness and every hard constraint pass
- [ ] The delta repeats on rerun (baseline and winner both), or the variance is explained
- [ ] Independent acceptance supports the user outcome; proxy-only and untested paths are named
- [ ] Rollback is obvious and written down
- [ ] The winning path is codified (script, test, config, or runbook), not living in shell history
- [ ] Final summary carries exact commands, versions, measurements, and limits

Report three things separately: benchmark result, independent acceptance, and deployed user outcome. They are different claims with different evidence.

## Pitfalls

Tuning against the acceptance set; dropping failed runs from averages; comparing across changed inputs; declaring victory on a proxy; unbounded recursive search; promoting on a single noisy run.

## Deep-dive references

- `references/loop-mechanics.md`
