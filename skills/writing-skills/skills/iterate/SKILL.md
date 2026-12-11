---
name: writing-skills-iterate
description: "Use when feedback on a skill draft comes back or a review phase lists fixes — revise the draft: generalise instead of overfitting, cut dead weight, re-validate, and stop when it is good. Phase 5 of writing-skills: group the feedback, apply the smallest principled fix per group, re-run the checklist, and record the before → after score. Do NOT use for the first draft (phase 3) or for grading test runs (use skill-creator)."
---

# Iterate (Writing Skills, Phase 5)

A first draft is a hypothesis. This phase turns feedback into a better draft — and knows when to stop.

## Inputs

- The draft files on disk.
- Feedback: review-phase findings (quoted weak lines), reader comments, or test-run observations. Empty feedback means the reader thought it was fine — that is a signal, not a gap.
- The skill's intent (phase 1 return) — the anchor every revision is judged against.

## Steps

1. **Group the feedback** into: (a) trigger problems (undertriggers / overtriggers — fix the description), (b) clarity problems (a step was misread — rewrite the step), (c) missing coverage (a real case has no instruction — add the smallest instruction that covers it), (d) dead weight (a section nobody used — cut it).
2. **Rewrite to the principle behind the feedback, not to the single example that produced it.** The skill will be used many times across many prompts; the feedback covers only a few examples. A different metaphor or working pattern is cheap to try and may land better than a direct fix for a stubborn issue.
3. **Remove anything that is not pulling its weight.** The transcripts, not only the final outputs, show where the skill makes the agent waste time on unproductive steps.
4. **Explain the why.** When a revision adds a rule, add its reason beside it. A rule with a reason survives; a bare MUST gets ignored or over-applied.
5. **Bundle repeated work as a script in `scripts/`** whenever every test run independently wrote the same helper script or took the same multi-step approach.
6. **Re-validate after every edit** (`quick_validate.py` must say "Skill is valid!").
7. **Re-run the review checklist on the changed files.**
8. **Record the before → after score in `improvements.md`.**
9. **Stop conditions.** Stop when any one holds: the user says they are happy; the feedback is all empty; or two consecutive revisions make no meaningful improvement. Do not iterate for its own sake — each revision costs the user's tokens.

## Return contract

Return to the coordinator:

- `changes:` each change applied, with the feedback it answers and the file + line.
- `cut:` what was removed and why.
- `score_before:` X/10 → `score_after:` Y/10.
- `validation:` the exact validator output after the final edit.
- `still_open:` feedback not addressed, with the reason it was left open.
- `stop_reason:` which stop condition was met.

## Rules

- Never change the skill's purpose in this phase. If the purpose itself is wrong, that is a rebuild — say so and hand it back to phase 1.
- Never apply a fix that only helps one example. Generalise it or drop it.
- Never claim an improvement works without the validator behind it.
- Append every run to `improvements.md` (date, score before/after, what changed, what is still open) so the next run can see the trend.
