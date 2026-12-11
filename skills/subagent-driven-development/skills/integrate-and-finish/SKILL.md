---
name: integrate-and-finish
description: "Use after every task in a subagent-driven-development run is complete: integrate the verified work in dependency order, handle conflicts, run the whole-change final review with one fix wave, and finish with the rulings roll-up."
---

# Integrate & Finish (Subagent-Driven Development, Phase 4)

Your job: turn verified tasks into one integrated, reviewed change — and
stop cleanly. Nothing integrates until its task review is clean (or its
open findings are parked with a ruling at the fix-loop cap). Integration
is in dependency order, not dispatch order.

## What you receive

The run workspace (`~/workspace/<project>/sdd/<plan-slug>/`), the ledger
(`progress.md`), the integration order from phase 1, and the list of
deferred minors and parked findings.

## Step 1 — Integrate in dependency order

- Integrate foundations first (shared types, interfaces, config), then
  consumers, then the pieces that touch everything (docs, index pages,
  wiring). The ledger's integration order is the sequence; do not
  improvise a different one mid-run.
- **Verify each task's output before it integrates:** re-read its final
  review verdict (Approved, or parked-with-ruling) and its report's test
  evidence. A task whose review is not clean and not parked does not
  integrate — it goes back to the fix loop.
- If a task's review parked a finding a later task builds on, that
  finding is load-bearing: rule on it before the dependent task
  integrates — the smallest change that unblocks the dependent work,
  ledgered as a ruling and carried into that task's context. Never let a
  dependent task silently build on a known defect.
- Ledger one line per integrated task:
  `Task <N>: integrated (<order position>, commits <base7>..<head7>)`.

## Step 2 — Conflict handling

Conflicts are expected when parallel groups touched neighbouring code.
Handle them in this order, and ledger each one:

1. **Same file, non-overlapping hunks:** re-apply the later task's
   change onto the integrated state and re-run that task's covering
   tests; if green, it integrates with a ledger note. The change is
   mechanical, not a redesign.
2. **Same file, overlapping hunks, or divergent interfaces:** stop the
   integration of the conflicting task. Keep the first-integrated task's
   work. Re-brief the conflicting task with the winning interface as a
   fixed constraint ("the interface is X, do not redesign it") and
   re-dispatch it sequentially through implement → review → fix, like a
   new task. Never merge conflicting work by hand in the orchestrator
   session — hand-merged work skips review.
3. **A conflict that reveals a plan defect** (two tasks genuinely need
   the same behaviour done two ways): rule on it with the spec as
   binding authority, ledger the ruling with what it costs if wrong,
   and carry the ruling into the re-dispatched task's brief.
4. If a conflict cannot be resolved without guessing at the design,
   stop and ask the user — this is the "plan so broken every path is a
   guess" stop condition.

After integration, run the full test suite once (or, for non-code work,
the equivalent whole-deliverable check: open every document/artifact
and read it end to end). Record the command and the result in the
ledger. A red suite after integration is an integration defect: find
which task's integration caused it, fix that task's integration through
the fix loop — never patch the integrated whole by hand.

## Step 3 — Final whole-change review

Build a review package over the whole change (`MERGE_BASE` = the commit
the work started from, e.g. `git merge-base main HEAD`, to current
`HEAD`; same `git log` / `git diff --stat` / `git diff -U10` package as
phase 3, written to `<workspace>/reviews/final-review-package.md`) and
dispatch ONE final reviewer — the most capable effort available — with
this brief:

> You are reviewing the whole change, not one task. Read the review
> package file: [FINAL_DIFF_FILE]. Read the ledger's deferred-minor and
> parked lines: [LEDGER_PATH] — triage which must be fixed before merge.
> Read the plan and the spec it points to. Verdict: does the change do
> what the plan asked, and nothing extra? Check cross-task consistency
> (interfaces match across tasks, no duplicated behaviour, no task's
> work undone by another's), and the deferred minors and parked findings
> in the ledger. Your review is read-only; you do not dispatch
> subagents. Report: ### Verdict — [Clean | Findings] —
> ### Cross-task issues (file:line, severity) — ### Deferred/parked
> triage (fix before merge / can stay deferred, one line each) —
> ### Minor observations. Begin directly with the verdict, no preamble.

## Step 4 — One fix wave, then stop

- If the final review returns findings, dispatch **ONE** fix agent with
  the complete findings list — not one fixer per finding. Per-finding
  fixers each rebuild context and re-run suites; a real run's final fix
  wave cost more than all its tasks combined.
- Then run exactly **one** scoped re-review of the fix wave (review
  package over the fix range, re-reviewer brief from review-and-fix).
- Adjudicate any residual findings as in the fix loop's breaker:
  park with rulings, or rule on the load-bearing ones and ledger what
  you decided. There is no second fix wave — residual load-bearing
  findings surface to the user when finishing, with the options.
- Only the four things that stop a running plan stop you here
  (irreversible/destructive action; security-sensitive action; a side
  effect outside this work such as a merge, push to a shared branch, or
  publish; a plan so broken every path is a guess). For those, stop and ask.

## Step 5 — Finish

- **Rulings roll-up:** before deleting anything, collect every ledger
  line containing `Ruling:` — preflight rulings, parked findings,
  breaker adjudications, all of them — into the final message under
  "Rulings I made", in the order they were made, each with what it
  costs if wrong. The list is exhaustive: if the ledger holds a ruling,
  the list holds it. A ruling that dies with the workspace was a
  decision made in secret.
- **Verification before claiming done:** run the verification
  checklist — every task `complete` in the ledger, every task's review
  Approved or parked-with-ruling, full suite green (or the
  whole-deliverable check passed), final review clean or adjudicated,
  rulings listed. Only then report completion.
- **Report** what was built, what was verified and how, in the user's
  language — Bengali for study/exam work. Lead with the result.
- **Clean up:** when the final review is clean and its fixes are merged,
  delete this plan's run workspace. The git history is the record now.
  Sibling directories belong to other plans; leave them alone.

## Return contract

Return exactly this, nothing else:

- **integration:** tasks integrated in order, conflicts found and how
  each was resolved (or "none").
- **final_review:** verdict, cross-task issues, deferred/parked triage.
- **fix_wave:** findings fixed, re-review verdict, residuals adjudicated
  (or "none").
- **rulings:** the exhaustive rulings list, in order.
- **verification:** full-suite command + result (or whole-deliverable
  check), and the checklist above, item by item.

## Rules

- Never integrate unverified work. Never hand-merge a conflict. Never
  run a second final fix wave.
- Never delete the run workspace before the final review is clean and
  its fixes are merged — the ledger is the only recovery map until then.
- Approval before any outward action: merge, push to a shared branch,
  publish, email, or message. This skill finishes the work; it does not
  ship it.
