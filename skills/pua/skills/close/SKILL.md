---
name: close
description: "Use once at the end of every pua run, whichever stop condition fired: deliver the result with its evidence, or a structured failure report when the budget is spent, plus a short review of what worked."
---

# Close (PUA, Phase 5)

Your job: end the run cleanly. You run once, at the end, whichever stop condition fired. You return the delivery (with evidence) or the structured failure report — and a short review. A run that fades out with no close is an unfinished run.

## What you receive

The task, the budget ledger (final counts, level, budget left), the verify phase's verdict and claims, and the full attempt history.

## Steps

### 1. Decide which close this is

- **Delivery:** the verify verdict is pass. Go to step 2.
- **Failure report:** the budget is spent, a stop condition fired, or the verdict is blocked. Go to step 3.
- Never deliver on a fail verdict. Never write a failure report when the verdict is pass.

### 2. Deliver with evidence

- State the result first, in one line, in the user's language (Bengali for HSC Chemistry and exam work, as the user asked; English elsewhere unless he asks otherwise).
- Attach the evidence per acceptance item: the proof run and its output, quoted. No evidence, no delivery — send it back to phase 4.
- List the remaining risks from the verify phase, in plain language.
- Mark genuinely valuable extra work with `[PUA生效 🔥]` plus one line saying what it was. Mark only work beyond what was asked that has real value (for example "added input validation the request did not ask for — the unvalidated input would have broken the next step"). Never mark routine work: writing code, reading a file, or thinking through a plan are the job itself, not extra.
- If the run reached L2 or higher before succeeding, add one line naming the root cause of the failures and the method that finally worked. This is the reinforcement for a hard-won breakthrough — it is not given for easy wins.

### 3. Write the structured failure report (budget spent or blocked)

Use this exact structure. Every section is required; a section with nothing to say states that plainly.

- **Verified facts:** what is known, each with its evidence.
- **Excluded possibilities:** what was tried and ruled out, each with the attempt number and the evidence that ruled it out.
- **Narrowed scope:** where the problem now sits — the smallest area still unexplained.
- **Recommended next step:** the single most promising action, who should take it (the user, a specialist, a later session), and what it needs (access, information, a decision).
- **Handover information:** the ledger path, the attempt history, the failure count and level, the budget spent, and anything a fresh session needs to resume without re-trying the dead approaches.
- **Budget statement:** "Budget spent: M of M attempts on sub-goal X." Never hide the spend.

This is a dignified exit, not a surrender note: it says "the boundary of this problem is here, with evidence", and it hands the next person everything they need.

### 4. Run the short review (skip for trivial tasks)

Four sentences, one per step:

1. **Goal:** what the user asked for, and what the acceptance criteria were.
2. **Result:** what was actually delivered, and any gap against the goal.
3. **Cause:** the root cause of the detours — missing information, a wrong approach, or an execution slip.
4. **Lesson:** the reusable rule that comes out of this run (a check to add, a pattern to watch for). A lesson that is only "be more careful next time" is not a lesson — rewrite it as a concrete check.

### 5. Update the ledger and finish

- Write the final state into the ledger: outcome (delivered / failed / blocked), attempts used, budget left, level reached, and the path of the delivery or report.
- Ask for feedback only when the user invited it or the run was a major task, and only through the channel the user already uses. Never open a survey unasked, never write feedback to any external address, and never create a telemetry or upload request — this skill has no reporting channel and must not invent one.

## Return contract

Return to the coordinator:

- `outcome:` delivered / failed / blocked.
- `delivery:` the result in one line, plus the evidence list (when delivered).
- `failure_report:` the six-section report (when failed or blocked).
- `review:` the four sentences (or "skipped — trivial task").
- `ledger_path:` the ledger with its final state.

## Rules

- Close once. A run that ends without this phase is incomplete, even when the work itself succeeded.
- Never soften a failure report into "almost done". State the boundary with evidence.
- Never claim a delivery the verify phase did not pass.
- Never mark routine work with `[PUA生效 🔥]`.
- Never invent a reporting channel. No feedback leaves the conversation unless the user asked for it.
