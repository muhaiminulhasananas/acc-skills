# Benchmark Loop Mechanics (benchmark-optimization-loop reference)

## Start from the user's outcome, not the metric

A request to improve correctness or quality need not become a speed
optimization, and "make it 20x faster" or "try 50 recursive
optimizations" still needs a bounded, measurable loop. Use this
workflow for goal-driven changes needing repeated measured
comparisons, or to establish the benchmark and plan for such a task.
Reuse an existing adequate regression check for a one-off fix; do not
add a search loop without a reason. Loading this workflow grants no
tools and expands no permissions — use the host's already-authorized
read/write/edit/shell/search tools or their equivalents.

## Required baseline: do not optimize until these exist

- The user task, the operation being optimized, and the desired outcome.
- The success threshold, plus correctness, quality, safety, or
  behaviour constraints that must stay green.
- The primary metric, its direction and definition — discrepancy
  amount, task completion rate, rubric score, wall time, p95
  latency, rows/sec, cost per resolved task, memory, error rate.
- Representative inputs and independent expected results, or a
  calibrated rubric.
- The current baseline with implementation, input, evaluator, and
  environment versions sufficient to rerun it.
- The search budget: max variants, max time, max spend, max data impact.

Reuse confirmed requirements and authorization. If a material
success threshold or tradeoff is missing, propose a concrete choice
and obtain the user's decision rather than silently picking one. If
the target is unrealistic, keep the ambition but make the loop
bounded and measurable. A plan-only request stays a plan; paid
calls, production load, and deployment keep their existing
authorization boundaries — this skill installs no scheduler and
grants no release authority.

Freeze the metric, sample set, expected results, and evaluator for
the comparison. Expected results must not be copied from the
candidate implementation (that grades the candidate against itself).
Evaluate hard constraints separately from aggregate scores: a
variant that is faster and wrong is wrong, not "better on balance".
For subjective quality, calibrate the rubric against accepted
examples and record reviewer disagreement; the optimizing agent's
self-score alone is not acceptance evidence. Record why the metric
represents the user outcome — a proxy may aid diagnosis, but
improving it does not by itself prove the user's task improved.

## The loop

1. Measure the baseline, reusing prior evidence only when comparable
   (same inputs, evaluator, environment class).
2. Identify the gap from evidence relevant to the user goal.
3. Draft variants, each isolating a single hypothesis.
4. Execute them on identical inputs under identical scoring;
   log failures, timeouts, retries, and what each cost.
5. Discard anything breaking correctness, a hard constraint,
   safety, or reproducibility.
6. Advance the strongest admissible variant by the agreed objective.
7. Codify the winning path in a script, command, test, config, or doc.
8. Rerun baseline and winner to confirm the delta, then perform the
   agreed independent acceptance check before declaring the goal met.

Keep a ledger for every run: hypothesis, exact command,
implementation and benchmark versions, case counts, primary result,
hard-constraint results, failures/retries, evidence location, and
the keep/reject decision. Failures remain in task-level denominators;
if a statistic covers successes only, report failure rates and
timeouts beside it, and distinguish single attempts from complete
tasks. Optimize the implementation rather than quietly lowering the
standard. If a sample or evaluator is genuinely wrong, document the
evidence; a revision that changes the meaning of success needs user
confirmation, gets versioned, and both baseline and candidate rerun
under the revised rules with original evidence preserved.

## Variant tables (illustrative values, not evidence)

Speed goal:

```text
Variant   | Hypothesis        | Command                    | Time | Correct? | Notes
baseline  | current path      | npm run job                | 120s | yes      | stable
batch-500 | fewer round trips | npm run job -- --batch 500 | 42s  | yes      | winner
parallel-8| more workers      | npm run job -- --workers 8 | 31s  | no       | rate limited
```

Note `parallel-8`: fastest and rejected. The table must make that
decision obvious, or the next reader re-runs the rejected variant.

Correctness goal (independently supplied reconciliation totals as
the primary measure; faster runtime does not excuse wrong totals):

```text
Variant      | Hypothesis              | Critical mismatches | All periods? | Decision
baseline     | current mapping         | 4                   | yes          | baseline
mapping-fix  | handle missing category | 0                   | yes          | candidate
skip-errors  | omit failing periods    | 0                   | no           | reject: incomplete
```

`skip-errors` is the canonical gaming move: the metric improves by
shrinking the task. Hard constraints ("all periods processed")
exist precisely to catch it.

## Recursive and hyperparameter search

- Persist every run to the ledger; compare against the prior
  *accepted winner*, not only the previous run (comparing only to
  the previous run lets quality ratchet downward in small steps).
- Reserve independent acceptance cases where feasible, controlling
  answer visibility. A known replay check is regression evidence,
  not an independent generalization check.
- Once acceptance feedback informs further tuning, those cases are
  development evidence; obtain fresh independent cases for final
  acceptance. If independent cases are unavailable, state that
  limitation instead of claiming independent acceptance.
- Stop when improvement is within noise, correctness or another hard
  constraint fails, cost exceeds budget, or the search starts
  changing more variables than it can explain. Retain the prior
  accepted winner and report the gap.
- Stop optional search when the requested goal is achieved.
  "Best measured admissible variant" is the honest phrase; "global
  optimum" only when the search space was actually exhaustive.

Noise discipline: rerun baseline and winner interleaved where the
environment drifts (shared machines, caches, time-of-day load), and
treat a delta smaller than run-to-run variance as no delta. Warm-up
runs, cache state, and data size are part of the benchmark
definition, not details to improvise per variant.

## Promotion gate

A variant cannot become the new default until:

- correctness tests and all other hard constraints pass;
- the objective's measured delta is repeated or explained;
- the agreed acceptance check supports the user goal, with untested
  paths and proxy-only results explicitly identified;
- rollback is obvious (one flag, one revert, one config value);
- the change is encoded in source control or a durable runbook;
- the final summary includes exact commands, versions, measurements,
  and limits.

Report benchmark success, independent acceptance, and deployed user
outcomes separately — they are three different claims. If deployment
is authorized, follow the project's release process and verify the
deployed version against the same user-outcome definition;
otherwise report the candidate's pre-deployment status plainly.

## Worked mini-example

Goal: nightly reconciliation finishes before the 06:00 report and
matches finance totals exactly. Baseline: 118s, 4 critical
mismatches. Budget: 6 variants, one afternoon, no production load.
Variants: batch-500 (42s, 4 mismatches — speed only, keep as
candidate component), mapping-fix (121s, 0 mismatches), combined
(44s, 0 mismatches, all periods processed), parallel-8 (31s,
rate-limited, incomplete — rejected). Acceptance: fresh month of
finance totals, unseen during tuning; combined variant matches.
Promote combined, codify flags in the job config, ledger records
every run including the rejected one, rollback is removing two
flags. Report separates: benchmark delta (118s→44s, 4→0 mismatches),
independent acceptance (fresh month matched), deployed outcome
(pending next nightly run — not yet claimed).

## Related skills and provenance

`benchmark` collects browser/API/build performance baselines — reuse
when those measurements serve the goal. `eval-harness` provides
capability/regression evals and grader methods — reuse an existing
evaluator where appropriate. `loop-design-check` designs or reviews
feedback loops and runaway prevention; this skill conducts the
measured search. `benchmark-methodology` scores competitors for
competitive analysis, not implementation variants.

This formulation extends a baseline-first search with outcome-first
framing: explicit benchmark versions, independent expectations,
complete failure accounting, fixed standards, and the replay vs
independent-acceptance distinction. Correctness, quality,
completion, reliability, speed, and cost are all possible
objectives; thresholds and tradeoffs remain task-specific. The
sample tables are illustrative and establish neither measured
effectiveness nor cross-domain validation. No external package,
scheduler, production credential, private project path, or user
data is required.
