---
name: kaizen-verify
description: "Use after a kaizen change has been applied: run the workflow again, measure the same numbers as the baseline, and decide keep or revert from the evidence. Do NOT use before a change exists, and never declare a change better without measured numbers."
---

# Verify (Kaizen, Phase 3)

Your job: judge the one change by evidence. You run the workflow, measure the same numbers as the baseline, and return a verdict: KEPT or REVERTED.

## What you receive

The baseline return (numbers + sources) and the improve return (the one change + expected effect).

## Steps

### 1. Run the workflow the same way as the baseline

- Same input shape, same scope, same counting method. A different measurement method makes the comparison meaningless — if the baseline timed a full briefing, time a full briefing again.
- Run it enough times to see the effect: once for a deterministic check (a template, a seen-list), 3 runs for anything noisy (timing, error counts). One noisy run proves nothing.

### 2. Measure the same numbers

- Re-measure every baseline metric, with the same sources. Record each as before → after.
- Record side effects too: did any other number get worse (a faster step that now makes more errors, a shorter output that drops a section)? A gain in one metric that loses in another is not a clear win.

### 3. Decide — keep or revert

| Evidence | Verdict |
|---|---|
| Target number moved in the right direction, no other number got worse | KEPT |
| Target number moved, but another number got worse by more | REVERTED (note the trade-off) |
| Target number did not move, or the change is unmeasurable | REVERTED — an unproven change is not kept |
| Result is mixed or one noisy run | Run twice more; if still unclear, REVERTED — the burden of proof is on the change |

### 4. Revert on the spot if the verdict is REVERTED

- Undo the exact edit from phase 2 (same file, same lines). Verify the file is back to its baseline state by reading it.
- A reverted change is a successful cycle, not a failure — say so in the verdict line.

## Return contract

Return exactly this, nothing else:

- **before_after:** each baseline metric as before → after, with the run count and source.
- **side_effects:** any other number that moved, or "none".
- **verdict:** KEPT or REVERTED, with one line of evidence.
- **reverted:** if REVERTED, confirmation the file is back to baseline (or "revert failed — file state: …").
- **unmeasured:** anything you could not measure, labelled as such.

## Rules

- Never claim what was not measured. "Feels faster" is not evidence; a smaller timed number is.
- Default to revert when in doubt. Keeping an unproven change is how workflows accumulate clutter.
- Never keep a change that pads work: if tokens, steps, or time went up with no measured gain elsewhere, it is REVERTED.
- Do not start a second change in this phase. A new idea goes to the next cycle's baseline.
