---
name: kaizen-baseline
description: "Use when starting a kaizen cycle, before any change: observe the current workflow as it is, measure it with real numbers, and pick the single highest-waste step to improve. Do NOT use after a change has already been made — a baseline taken after the fact is not a baseline."
---

# Baseline (Kaizen, Phase 1)

Your job: measure the workflow as it is, before anyone touches it. You make no change. You return numbers and one target step.

## What you receive

The workflow to improve (name, where it lives, what "done" looks like), plus any context the orchestrator already has (earlier cycles, the workflow's `improvements.md` if one exists).

## Steps

### 1. Check the log first

- Read the workflow's `improvements.md` if it exists. Note every KEPT change (already part of the current way — do not re-propose it) and every REVERTED change (do not retry it without saying it was tried before and why this time differs).
- Run `muse.memory_search` on the workflow name + "improve" to catch a past attempt that never made it into the log.

### 2. Observe, do not assume

- Read the workflow's actual files, template, or skill — not someone's description of it. Run it once if it is safe and cheap (a briefing draft, a pack outline, a skill validation), or read the last 3 real runs from disk.
- Record the steps in order, exactly as they happen. A step nobody can name is a step nobody can measure.

### 3. Measure — at least 3 numbers

Pick the metrics that fit the workflow; always include at least 3:

| Metric | How to count it |
|---|---|
| Time | Minutes from start to finished output, timed on a real run |
| Tokens / length | Approximate tokens or words of the output and of the work to produce it |
| Steps | Count of distinct steps, agents, or tool calls in one run |
| Errors / rework | Count of mistakes, validation failures, or repeated items in the last 3 runs |
| Repeat waste | Items produced twice, or checks run twice, in one run |

Write each number with its source ("timed on the 16 Nov briefing", "counted in the last 3 skill builds"). A number with no source is a guess — label it as one.

### 4. Find the waste — pick ONE target

- Rank the steps by waste: the step that costs the most time, causes the most errors, or repeats the most work.
- Pick exactly ONE step as the target. Name it in one line, with the number that proves it is the worst (e.g. "the competitor section: 2 of 5 stories repeated, 7 of 25 minutes").
- Name the other wasteful steps only as "next candidates" — this cycle touches none of them.

## Return contract

Return exactly this, nothing else:

- **workflow:** name and where it lives.
- **baseline:** the 3+ measured numbers, each with its source.
- **steps:** the steps in order, one line each.
- **target:** the ONE step to improve, with the number that proves it is the worst.
- **next_candidates:** other wasteful steps, listed only, not to be touched this cycle.
- **already_tried:** KEPT and REVERTED changes from the log (or "none found").
- **out_of_scope:** anything you did not measure, so later phases do not pretend you did.

## Rules

- Measure, never estimate from memory. If a run cannot be timed or counted, say "unmeasured" — never invent a number.
- No change in this phase. Suggesting the fix is fine; applying it is phase 2's job.
- One target only. Two targets is two cycles.
