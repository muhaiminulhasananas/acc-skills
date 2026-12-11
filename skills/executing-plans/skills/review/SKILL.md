---
name: review
description: "Use after the last task of an inline plan execution is complete: run one whole-change review, re-grade the findings by effect, fix Critical and Important findings in exactly one pass, and ledger Minor findings as deferred."
---

# Review (Executing Plans, Phase 4)

Your job: be the second pair of eyes. Inline execution removed the
per-task reviewers; this one review of the whole change is the floor,
not the ceiling. Do not skip it, and do not replace it with your own
read of the diff — same author, same blind spots.

## What you receive

The plan file, the spec, the workspace (ledger, step map, test logs),
and the review range: BASE (from the first task's `task-start`) to HEAD.

## Steps

### 1. Build the review package

- The range is BASE..HEAD — never `HEAD~1`. Collect the full diff (or,
  for a non-code plan, the full set of deliverables), the plan, the
  spec, and the ledger's `Ruling:` lines (so the reviewer can weigh the
  calls you made).
- If the plan has a Review Focus section, carry it verbatim — the input
  classes and failure modes the plan's tests do not exercise. The
  reviewer checks each deliberately.

### 2. Get the review — fresh context if possible

- **If a subagent can be dispatched for this one review:** dispatch a
  reviewer on the most capable available model, with the package path,
  the plan and spec paths, the Review Focus verbatim, and a pointer to
  the ledger's `Ruling:` lines. Specify the model explicitly; an
  omitted model inherits the session's, which may not be the most
  capable. This is the one fresh context the whole run buys.
- **If no subagent is available:** read the review checklist below and
  perform the review yourself against the package, as a separate pass
  after the last task's ledger line. Write
  `Final review: self-review (no subagent tool)` to the ledger, and say
  so in your final message: a self-review by the author is weaker than
  a fresh reviewer, and the user decides whether that is enough before
  merge.

**Review checklist (self-review, or the brief for a reviewer):**

- Does every change trace to a plan step? Any change with no step is
  scope creep — flag it.
- Does every step's verification evidence actually support its claim?
  Re-read two or three ledger lines against the work on disk.
- Does the work satisfy the spec, not just the plan? Where plan and
  spec disagree, the spec wins.
- Check the plan's Review Focus inputs deliberately — the failure modes
  the tests do not exercise.
- Look for what the tests cannot see: wrong values that pass, edge
  cases the brief never named, a document that is complete but wrong.

### 3. Sort and re-grade the findings — before acting on any of them

- The reviewer's severity labels are advice; the gate is yours. Its
  "Declined to judge" list is yours too: every line there is a ruling
  you make and ledger, exactly like a plan conflict —
  `Final: Ruling: <behavior the reviewer set aside> — <what a reasonable person using this gets, and why that stands or why it is now a finding> — <cost if wrong>`.
- **Re-grade first, by effect.** The spec is a vision document, and a
  finding's grade is what a reasonable person using this gets if it
  ships — not whether the spec names the input that triggers it. A
  reviewer who set a finding at Minor because the spec was silent has
  graded the spec, not the effect.
- Then sort:
  - **Critical and Important** → the fix pass.
  - **Minor** → the ledger as `Final: minor (deferred): <one-liner>`
    and your final message under "Deferred minors". Minors never enter
    the fix pass, and never become rulings — a ruling is a decision
    about a conflict, not a note that you declined a polish suggestion.

### 4. ONE fix pass — Critical and Important only

- Fix the Critical and Important findings yourself — you are the
  implementer here — in ONE pass.
- Each fix is verified by TDD, not by a second reviewer: write the test
  (or check) that reproduces the finding, watch it fail, make it pass,
  then run the whole suite (or the whole verification set). Record each
  in the ledger as
  `Final: fixed <finding> — <test name> RED→GREEN, suite <N>/<N>`.
- A fix without a test that failed first is not verified; a suite that
  is not green after the pass means the pass is not over.
- Do not dispatch a re-review: it would re-read a change whose
  covering tests already answer "addressed" and whose suite run already
  answers "broke nothing".
- A finding you decide not to fix is a ruling —
  `Final: Ruling: <finding> — <why the work stands> — <cost if wrong>` —
  and reaches the user in the rulings list.
- **There is no second fix pass.** If the pass ends with the suite
  still red, or with a new Critical finding, that is a stop: report it
  to the user instead of starting another pass.

### 5. Return

- The graded finding list (Critical / Important / Minor) with what
  happened to each.
- The fix-pass ledger lines.
- Whether the final review is clean (all Critical/Important fixed or
  ruled, suite green) or not — and if not, exactly what is still open.

## Rules that never bend

- One review, one fix pass. Never a second fix pass, never a re-review
  to confirm the fix pass.
- Minors never enter the fix pass. Every minor you fix is a test, a
  fix, and a suite run the user did not ask for.
- A fix without a failing test first is not a fix — it is a diff and a
  hope.
- The reviewer's labels are advice. You re-grade by effect before you
  act.
