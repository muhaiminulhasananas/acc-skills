---
name: review-and-fix
description: "Use after each implementer reports in a subagent-driven-development run: build the review package, dispatch the task reviewer, handle non-DONE statuses, and run the capped fix loop with scoped re-reviews until the task is clean or parked with a ruling."
---

# Review & Fix (Subagent-Driven Development, Phase 3)

Your job (as orchestrator procedure and as the reviewer briefs inside
it): verify one task before it counts as done, and fix what fails —
with a hard cap, so a loop that cannot converge gets adjudicated
instead of retried forever. Per-task reviews are task-scoped gates;
the broad review happens once, at the end. Never skip the task review,
and never accept a report missing either verdict — spec compliance AND
task quality are both required. Implementer self-review never replaces
the task review; both are needed.

## Step 0 — Handle the implementer's status first

- **DONE:** build the review package (below) and dispatch the reviewer.
- **DONE_WITH_CONCERNS:** read the concerns before proceeding. If they
  touch correctness or scope, resolve them before review; if they are
  observations ("this file is getting large"), note them in the ledger
  and proceed to review.
- **NEEDS_CONTEXT:** provide the missing context and re-dispatch the
  implementer with it.
- **BLOCKED:** assess the blocker — (1) context problem: provide more
  context and re-dispatch; (2) needs more reasoning: re-dispatch with a
  different approach; (3) too large: break it into smaller pieces;
  (4) the plan itself is wrong: rule on the correction, ledger it, and
  re-dispatch with the ruling carried in the dispatch. Never ignore an
  escalation or force the same agent to retry unchanged. If the
  implementer said it's stuck, something needs to change.

## Step 1 — Build the review package (never paste a diff)

Before dispatching a reviewer, write the review package as a file —
never put a diff in your own context or in a dispatch:

```
git log --oneline <BASE>..<HEAD>   > <workspace>/reviews/task-N-review-package.md
git diff --stat <BASE>..<HEAD>    >> <workspace>/reviews/task-N-review-package.md
git diff -U10 <BASE>..<HEAD>      >> <workspace>/reviews/task-N-review-package.md
```

`BASE` is the commit recorded before dispatching the implementer — never
`HEAD~1`, which silently truncates multi-commit tasks. If the work is
not in git, the package is the list of changed files plus their
before/after contents, written to the same path. Never dispatch a task
reviewer without a diff file.

## Step 2 — Dispatch the task reviewer

Brief = this file's "Task reviewer brief" section below, plus three
paths (brief file, report file, review package) and the global
constraints copied verbatim from the plan's Global Constraints section
or the spec: exact values, exact formats, stated relationships between
components ("same layout as X", "matches Y"). The reviewer template
already carries the process rules — the constraints block is for what
THIS project's spec demands.

- Do not add open-ended directives like "check all uses" or "run race
  tests if useful" without a concrete, task-specific reason.
- Do not ask a reviewer to re-run tests the implementer already ran on
  the same code — the implementer's report carries the test evidence.
- Do not pre-judge findings for the reviewer — never instruct a reviewer
  to ignore or not flag a specific issue. If the prompt you are writing
  contains "do not flag", "don't treat X as a defect", "at most Minor",
  or "the plan chose" — stop: you are pre-judging, usually to spare
  yourself a review loop.

## Task reviewer brief (dispatch this verbatim, with placeholders filled)

> You are reviewing one task's implementation: first whether it matches
> its requirements, then whether it is well-built. This is a task-scoped
> gate, not a merge review — a broad whole-change review happens
> separately after all tasks are complete.
>
> **What was requested:** read the task brief: [BRIEF_FILE]. Global
> constraints from the spec/design that bind this task:
> [GLOBAL_CONSTRAINTS].
>
> **What the implementer claims they built:** read the implementer's
> report: [REPORT_FILE].
>
> **Diff under review:** Base [BASE_SHA], Head [HEAD_SHA], diff file:
> [DIFF_FILE]. Read the diff file once — it contains the commit list, a
> stat summary, and the full diff with context, and it is your view of
> the change. The diff's context lines ARE the changed files: do not
> read a changed file separately unless a hunk you must judge is cut off
> mid-function — and say so in your report. Do not re-run git commands.
> If the diff file is missing, fetch it yourself with
> `git diff --stat [BASE]..[HEAD]` and `git diff [BASE]..[HEAD]`. Do not
> crawl the broader codebase. Inspect code outside the diff only to
> evaluate a concrete risk you can name — one focused check per named
> risk, and name both the risk and what you checked. Cross-cutting
> changes are legitimate named risks: if the diff changes lock ordering,
> a function or API contract, or shared mutable state, checking the call
> sites is the right method.
>
> Your review is read-only. Do not mutate the working tree, the index,
> HEAD, or branch state in any way. You do not dispatch subagents: do
> all of this review yourself, never spawn a reviewer for a second
> opinion. If the diff feels too large for one pass, review it in passes
> yourself and say so.
>
> **Do not trust the report.** Treat it as unverified claims about the
> code — it may be incomplete, inaccurate, or optimistic. Verify the
> claims against the diff. Design rationales in the report are claims
> too: "left it per YAGNI" or "kept it simple deliberately" never
> downgrades a finding's severity. Judge the code on its merits.
>
> **Tests:** the implementer already ran the tests and reported results
> with TDD evidence for exactly this code. Do not re-run the suite to
> confirm their report. Run a test only when reading the code raises a
> specific doubt that no existing run answers — and then a focused test,
> never a package-wide suite, race-detector run, or repeated loop. If
> heavy validation seems warranted, recommend it instead of running it.
> Warnings or noise in the reported test output are findings — test
> output should be pristine. Evidence you cannot see is not evidence
> that doesn't exist: if the report looks truncated, re-read the file
> at its stated path; if genuinely missing or garbled, report that as a
> gap. Re-running the suite to regenerate what you failed to read is not
> verification.
>
> **Part 1 — Spec compliance.** Compare the diff against what was
> requested: Missing (requirements skipped, missed, or claimed without
> implementing), Extra (features not requested, over-engineering),
> Misunderstood (right feature built the wrong way). If the brief lists
> several files each with its own change (a batched dispatch), check the
> diff against that list file by file: a listed file the diff never
> touches is a Missing finding, no matter how clean the rest looks. If a
> requirement cannot be verified from this diff alone (it lives in
> unchanged code or spans tasks), report it as a ⚠️ item instead of
> broadening your search.
>
> **Part 2 — Code quality.** Clean separation of concerns? Proper error
> handling? DRY without premature abstraction? Edge cases handled? Do
> the new and changed tests verify real behaviour, not mocks? Are the
> task's edge cases covered? Does each file have one clear
> responsibility? Is the implementation following the plan's file
> structure? Did this change create new files that are already large, or
> significantly grow existing files? (Don't flag pre-existing file sizes
> — focus on what this change contributed.) Cite file:line for every
> finding and for any check you would otherwise answer with a bare "yes".
>
> **Calibration.** Categorise by actual severity. Important means this
> task cannot be trusted until fixed: incorrect or fragile behaviour, a
> missed requirement, maintainability damage you would block a merge
> over — verbatim duplication of a logic block, swallowed errors, tests
> that assert nothing. "Coverage could be broader" and polish are Minor.
> If the plan or brief explicitly mandates something this rubric calls a
> defect (a test that asserts nothing, verbatim duplication), that IS a
> finding — report it as Important, labelled plan-mandated. The plan's
> authorship does not grade its own work; the human decides. Acknowledge
> what was done well before listing issues.
>
> **Output format — your final message is the report itself, begin
> directly with the spec-compliance verdict, no preamble, no closing
> summary:**
> ### Spec Compliance — ✅ Spec compliant | ❌ Issues found: [what,
> with file:line] — ⚠️ Cannot verify from diff: [what, and what the
> orchestrator should check]
> ### Strengths — [specific]
> ### Issues — #### Critical (Must Fix) / #### Important (Should Fix) /
> #### Minor (Nice to Have) — each: file:line, what's wrong, why it
> matters, how to fix (if not obvious)
> ### Assessment — **Task quality:** [Approved | Needs fixes] —
> **Reasoning:** [1–2 sentences]

## Step 3 — The fix loop (triggered by spec ❌, any Critical/Important finding, or a confirmed ⚠️ gap)

Two routes leave the loop immediately, before it starts:

- **Minor findings:** ledger them as you go
  (`Task <N>: minor (deferred): <one-liner>`) and point the final
  whole-change review at that list. Minors never enter the loop.
- **Plan-mandated findings** (or any finding conflicting with what the
  plan's text requires): rule on it yourself — weigh the finding against
  the plan text, spec as binding authority, ledger the ruling before
  acting. Do not dismiss it because the plan mandates it, and do not
  dispatch a fix contradicting the plan without a recorded ruling.

Everything else enters the loop. **Five rounds maximum per task.** A fix
round is one fix dispatch plus one scoped re-review.

- **Rounds 1–3:** resume the original implementer. Send it the open
  findings verbatim. Its context is intact: it knows the task, the code,
  and its own choices. If the harness cannot resume a live subagent,
  dispatch a fresh implementer carrying the brief path, the report-file
  path, and the findings — the report file is the persistent memory
  either way.
- **Rounds 4–5:** dispatch a fresh implementer, with the brief path,
  the report-file path, the open findings, and this framing: "A prior
  implementer attempted this task [N] times; you own it now. Read the
  report file for what was tried." A loop surviving three resumes usually
  means the implementer cannot see its own problem — fresh eyes in one
  move.
- **Every round:** the implementer fixes, re-runs the tests covering the
  amended code, appends its fix report to the same report file, and
  returns the short contract. Before re-dispatching the reviewer,
  confirm the fix report contains the covering tests, the command run,
  and the output; name the covering test files in the fix message — a
  one-line fix does not need the whole suite.
- **The re-review is scoped.** Build a fresh review package over the fix
  range (`FIX_BASE` = the head the previous review saw, to current
  `HEAD`) and dispatch the scoped re-reviewer brief below. It verdicts
  each finding ADDRESSED or NOT ADDRESSED and flags new breakage in the
  fix diff only. New Critical/Important breakage joins the open findings
  list. Out-of-scope observations go to the ledger as deferred minors —
  they never extend the loop.
- **After each round,** append to the ledger:
  `Task <N>: fix round <R>/5 (<X> addressed, <Y> open — <finding
  one-liners>; commits <a7>..<b7>)`
- Never fix findings yourself in the orchestrator session — your context
  stays clean for coordination, and orchestrator fixes skip review.

### Scoped re-reviewer brief (dispatch verbatim, placeholders filled)

> You are re-reviewing one task's fix round. A previous review produced
> findings; an implementer has attempted to fix them. Your job is to
> verdict each finding and inspect the fix diff — nothing else.
>
> **The task:** read the task brief: [BRIEF_FILE].
> **The findings under verification:** [FINDINGS — Critical/Important
> findings and spec gaps from the previous review, copied verbatim, one
> per bullet].
> **The fix:** read the implementer's report (fix reports are appended
> at the end): [REPORT_FILE]. Fix base [FIX_BASE_SHA] (the head the
> previous review saw), Head [HEAD_SHA], diff file: [DIFF_FILE]. Read
> the diff file once. Do not re-run git commands unless the diff file is
> missing. Your review is read-only; do not mutate anything. You do not
> dispatch subagents.
>
> **Scope:** the findings list and the fix diff. Verdict every finding.
> Inspect the fix diff for new problems the fix itself introduced. Do
> NOT re-review code the fix did not touch: an issue entirely outside
> the fix diff goes under Out-of-Scope Observations — it does not block
> this task and does not extend the loop.
>
> **Tests:** the implementer re-ran the tests covering the amended code
> and appended the results to the report file. Treat the report as
> unverified claims: confirm the fix report names the covering tests and
> shows their output, and verify the claims against the diff. Do not
> re-run the suite. Run a test only when reading the code raises a
> specific doubt no existing run answers — a focused test, never a
> package-wide suite.
>
> **Output — your final message is the report itself, begin directly
> with the first finding's verdict, no preamble:**
> ### Finding Verdicts — each finding in order: **[one-liner]** —
> ADDRESSED | NOT ADDRESSED, with file:line evidence. "Attempted" is
> not addressed: the specific defect must no longer exist.
> ### New Breakage in the Fix Diff — severity + file:line, or "None".
> ### Out-of-Scope Observations — or "None". Non-blocking.
> ### Verdict — **Fix round:** [All findings addressed, no new
> Critical/Important breakage | Findings remain open] — list the open ones.

## Step 4 — The breaker (round 5 still leaves findings open)

Stop dispatching. Adjudicate each open finding yourself — you hold the
plan and the cross-task context the reviewer lacks:

- **Reviewer is wrong, or the point is contestable:** park it —
  `Task <N>: parked — <finding> — Ruling: <why the code stands>`. The
  final review sees both sides.
- **Real, but nothing downstream builds on it:** park it the same way,
  with a ruling that says it's real and deferred.
- **Real and load-bearing** — a later task builds on it, or it reveals a
  plan defect: rule on the smallest change that unblocks the dependent
  work, ledger it as `Task <N>: Ruling: <finding> — <what you decided
  and why>`, and carry it into the next task's dispatch. Parking a
  structural failure silently lets every dependent task build on it.
  Stop only when the defect leaves every path forward a guess.

Adjudicate only at the cap. Adjudicating earlier to end a loop is
pre-judging with a different name. Every adjudication is a ledger entry
— a silent discard is forbidden.

## ⚠️ Cannot verify from diff

If the reviewer reports ⚠️ items, resolve each one yourself before
marking the task complete: you hold the plan and cross-task context the
reviewer lacks. If you confirm an item is a real gap, treat it as a
failed spec review — it enters the fix loop with the other findings.

## Return contract (per task, to the orchestrator's ledger)

- **verdict:** Approved | Needs fixes (with rounds used) | Parked (with rulings).
- **findings:** Critical/Important/Minor counts, each with file:line.
- **fix_rounds:** `R/5`, commits per round, re-review verdicts.
- **parked:** findings parked with rulings, or "none".
- **deferred_minors:** one-liners for the final review, or "none".
- **ledger_line:** the exact `Task <N>: complete …` line to append.
