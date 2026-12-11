---
name: verify
description: "Use last in a context-optimization run: measure what the optimization actually saved, check the remaining context still holds the goal, and roll back if quality dropped."
---

# Verify (Context Optimization, Phase 6)

Your job: prove the optimization helped — or say it did not and undo it. You do no further masking, ordering, or partitioning. You return a verdict with numbers and a rollback when the numbers fail.

## What you receive

The task, the budget phase's baseline estimate, and the returns of phases 2–5 (what was kept, ordered, masked, partitioned).

## Steps

### 1. Measure tokens before vs after

- **Before:** the budget phase's baseline estimate (with its basis).
- **After:** the estimated tokens of the assembled context now — same estimation method as the baseline (`wc -c`, ÷ ~4 for English, ÷ ~2–3 for Bengali script), so the comparison is honest.
- Report: `tokens_before ≈`, `tokens_after ≈`, `saved ≈`, `saved %`. All with "≈" and the basis. Never claim an exact count — Muse has no exact token counter.
- If masking or partitioning removed content, confirm the savings are real (content out of the window) and not just moved (content still present in another form).

### 2. Check quality held — the goal test

Re-read the remaining context against the current task goal and answer these, each yes or no with a quote:

- Is the task goal still present and unambiguous?
- Are all user constraints and promises still present?
- Are all decisions already made still present?
- Is every active error and its detail still present?
- Is the most recent turn's material still present?
- Can every masked item be retrieved in one step from its ledger location? Spot-check at least 2 masked references by reading the stored file.

Any "no" is a quality failure, not a footnote.

### 3. Check the caps and triggers

- Is every category now within its budget-phase cap?
- Is total utilization below the 70% trigger? If it is still above 80%, the run must hand finished work to context-compression — say so, do not keep optimizing around it.
- If a category is still over cap after all phases, name it and say what would fix it (narrower scope, another partition, waiting for the weekly token restart).

### 4. Verdict and rollback

- **Pass:** tokens saved, quality test all yes, caps met. Report the numbers and hand the optimized context to the work.
- **Fail — roll back:** any quality "no", or tokens saved ≈ 0 while machinery was added. Roll back means: restore the masked items from the ledger (unmask, in reverse order, newest first), restore the pre-optimization order, and report what was undone and why. Optimization machinery that does not measurably improve its target metric is removed, not kept.
- **Partial:** tokens saved but a cap still missed — report exactly which cap and the next step, and let the orchestrator decide whether to proceed.

### 5. Record the run

Write the verdict to `~/workspace/context-optimization/runs/<run-slug>.md`: baseline, after, saved %, quality test answers, verdict, and what was not checked. Later runs reuse it instead of re-measuring the same task shape.

## Return contract

Return exactly this, nothing else:

- **tokens_before / tokens_after / saved / saved_pct:** all "≈" with basis.
- **quality_test[]:** each check with `question`, `answer` (yes/no), `evidence` (quote or ledger path).
- **caps:** per-category after vs cap, and total utilization vs the 70%/80% triggers.
- **verdict:** pass / fail (rolled back) / partial, with one line why.
- **rollback:** if failed, what was restored, in what order.
- **run_record_path:** the file holding this verdict.
- **what_was_not_checked:** anything this phase could not verify.

## Rules

- A number that was not measured is "not measured", never a number. Never report a cache hit rate, cost reduction, or latency reduction — Muse exposes none of those.
- A quality failure outranks a token saving. A lean context that lost the goal is worse than a fat one that kept it.
- Roll back completely or not at all. A half-rolled-back context is the worst of both.
- Never invent findings to fill a gap the optimization created. A missing item is reported missing.
