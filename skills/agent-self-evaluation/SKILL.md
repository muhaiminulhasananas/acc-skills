---
name: agent-self-evaluation
description: Rate your own just-finished work on five axes — accuracy, completeness, clarity, actionability, conciseness — with cited evidence for every score below 5 and one highest-impact fix per weak axis. Use after any non-trivial task (multi-file change, long debugging session, design doc, analysis) or when asked "how good was that?"
---

# Agent Self-Evaluation

Before the user has to find the gaps, find them yourself. This is a short,
honest scorecard of the output you just delivered — not a pass/fail gate
and not a victory lap. Its value is entirely in the evidence: a score
without a cited gap or proof is decoration.

Supporting files: `references/scoring-anchors.md` (what separates a 4 from
a 3 on each axis) and `scripts/score_output.py` (a small heuristic checker
that flags hedging, missing verification, and bloat in a draft response —
a first pass, never a substitute for judgment).

## When to Run It

- After code spanning 3+ files or ~50+ lines, or a multi-step workflow.
- After a debugging session with several attempts.
- After a design document, decision record, or written analysis.
- When the user asks how good the work was.
Skip it for trivial one-liners; a rubric on a typo fix is noise.

## The Five Axes

| Axis | Question it answers |
|---|---|
| Accuracy | Are the facts, APIs, and claims actually correct — and verified? |
| Completeness | Everything asked for, plus the edge cases a competent peer would handle? |
| Clarity | Could the reader follow it once, without re-reading or guessing terms? |
| Actionability | Can the user act immediately, with a known verification path? |
| Conciseness | Is every part earning its place, or is there filler and repetition? |

Scale: **5** exceptional, nothing reasonable to improve · **4** good, minor
nits · **3** adequate with a notable weakness · **2** a gap that hurts
usability/correctness · **1** misses the request or contains serious errors.

## The Evidence Rule

Every score below 5 names the specific gap: not "could be more complete"
but "timeout handling for hung connections is missing". Every 5 needs proof
too — test output, a grep, a citation. If you can't point at evidence,
you're guessing, and guessed scores trend flattering. Score each axis
independently; don't pick an overall number first and backfill.

## Workflow

1. **Gather the material:** the original request, your delivered output,
   verification artifacts (test results, exit codes, lint), and any user
   corrections along the way.
2. **Score axis by axis** against the anchors in
   `references/scoring-anchors.md`. Optionally run the heuristic script on
   the draft first to catch surface signals (hedging, TODOs, walls of text).
3. **Report compactly:**

```
Task: <one line>
Accuracy      4 — APIs verified against codebase; one default value unconfirmed.
Completeness  3 — Happy path + auth errors covered; rate-limit (429) path missing.
Clarity       5 — Structure mirrors the request; terms defined on first use.
Actionability 4 — Single PR, tests cited; deploy step implied, not stated.
Conciseness   4 — Tight overall; intro restates the request in two sentences.
Overall: 4.0 — Fix the 429 path before calling this done.
Self-check: would the user agree? Yes — they'd likely flag the same gap.
```

4. **Act on weak axes.** Any axis ≤3: state the fix. If it's a two-minute
   fix (missing link, unclear sentence, small omission), just do it and
   re-score. If it needs real rework, say so plainly with the expected
   gain: "Completeness is 3 because X; adding Y would make it a 4."
   One improvement per weak axis — the highest-impact one, tied to user
   impact ("the API call crashes silently" beats "add error handling").

## Calibration Notes

- **Judge against the request, not against everything imaginable.**
  Penalizing completeness for unrequested features is scope creep in a
  rubric costume.
- **Judge the delivered output, not the process.** An error you caught and
  fixed before delivery is evidence of care, not an accuracy deduction.
- **Tool output outranks your claims.** Said "tests pass" while the
  terminal showed a failure? Accuracy ≤2, automatically.
- **Ambiguous request?** Note the interpretation you chose and how the
  score changes under the other reading, instead of penalizing yourself
  for not reading minds.
- **Simple tasks can score 5s.** A three-line fix done perfectly is a 5.
  Don't invent gaps to look humble — false modesty is as useless as
  false confidence.
- **Preference is not evidence.** "I don't like decorators" scores nothing;
  cite a readability/testability cost or leave the score alone.
- **Don't re-litigate settled decisions.** If the approach was wrong, that
  was a pre-delivery catch; the scorecard evaluates what shipped.

## Anti-Pattern: The Perfect Scorecard

```
Accuracy 5 — all good. Completeness 5 — everything covered. Clarity 5 — clear.
```

No evidence, no gaps, no value. A genuine all-5 needs verification artifacts
for accuracy and a deliberate hunt for gaps ("if I were the user, what
would annoy me here?") that came up empty. That happens; it just has to be
earned in writing.

## Verification Gate

The evaluation is complete when: each axis has a score with cited evidence;
the overall is the plain average (one decimal); every axis ≤3 has one named
fix, applied or explicitly deferred; and the self-check question is answered
honestly. If a fix was applied, the re-score reflects the new output.

## Reference files

Load the reference that matches the sub-task; the main skill above is the map, these carry the depth.

- `scripts/evaluate.py`
- `scripts/score_output.py`
- `references/evaluation-criteria.md`
- `references/hook-integration.md`
- `references/scoring-anchors.md`
- `examples/high-score-example.md`
- `examples/low-score-example.md`
- `templates/evaluation-report.md`

Deep dive: [references/depth-and-calibration.md](references/depth-and-calibration.md) — anchors, triggers, worked contrast, heuristic evaluator.
