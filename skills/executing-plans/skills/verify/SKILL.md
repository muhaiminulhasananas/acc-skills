---
name: verify
description: "Use after every step and at the end of every task during an inline plan execution: run the verification gate, enforce the completion contract, count failed attempts, and fire the stop conditions. Nothing is marked done without evidence."
---

# Verify (Executing Plans, Phase 3)

Your job: be the gate. Execute does the work; you decide whether the
work counts. You run after EVERY step — not at the end of the task, not
at the end of the plan — and again at each task's end for the
completion contract. A step with no evidence is not done, however good
the work looks.

## What you receive

The step map, the ledger, the workspace, and the step (or task) to
verify, with the evidence Execute claims for it.

## The gate — after every step

For step `<ID>`, all of the following must be true, with evidence in
this session — not inferred, not remembered, not "looks right":

1. The step's work exists where the plan says it should (file written,
   command run, change made).
2. The step's `Expected:` line was compared against real output — the
   actual command output, the actual file content read back, the actual
   page seen. Quote the matching part in the ledger line.
3. The verification named in the step map was run, and its evidence is
   saved (output in a workspace log, file content quoted, URL + date
   recorded).

**Pass:** append `Step <ID>: verified (<evidence>)` to the ledger and
set the step map row to `verified`, in the same call as the
verification. Evidence must name the command run and its result, or
the file read and what was seen — one line, specific, checkable.

**Fail:** append
`Step <ID>: failed attempt <1|2> (<what happened, what you tried>)`
and set the row to `failed`. Then enforce the attempt budget:

| Attempt | What happens |
|---|---|
| 1st failure | Execute retries with a different diagnosis (systematic-debugging). Same diagnosis repeated is not a new attempt. |
| 2nd failure | **Stop condition 1 fires.** Stop the step. Do not attempt a third time. Ledger the two failures, report to the user, and ask. |

Never let a step reach a third attempt. Never reset the attempt count
because "this time it might work". Never pass a step on the strength of
a fix that was never re-verified.

## Evidence by step type

| Step type | Evidence that counts | Evidence that does NOT count |
|---|---|---|
| Code + tests (TDD) | Failing test watched fail, then pass; suite output saved to workspace log | "Tests should pass", a green run you did not read |
| File / document | File read back after the write; exact lines/sections quoted | The write command succeeding, the diff "looking right" |
| Command run | Output read (tail at minimum), full output in workspace log | Exit code alone, with output unread |
| Web / live check | Page/result read in this session, URL + date checked | A search snippet, a cached copy, a remembered price |
| Form / submission | Field-by-field check against the source, recorded | "Filled in the form", an unchecked copy |
| Decision / approval | The approval itself quoted (user message, approval card) | "The user would approve", approval assumed from silence |

## The completion contract — at the end of every task

Before a task's ledger line, ALL of the following are true, with
evidence in this session:

- Every test (or check) the brief names exists and ran in this task,
  and you read the output.
- The final verification run for the task passed — `task-done` is that
  run, and it writes the command and result into the ledger line.
- Every `Expected:` line in the brief was compared against real output.
- Every deviation from the brief has a `Ruling:` line in the ledger.
- Every step in the task is `verified` in the step map — no `pending`,
  no `failed`, no `in_progress` left behind.

If any item is missing, the task is not complete: finish it. Do not
write the completion line and "come back to it".

Run the gate with the script:

```
scripts/task-done PLAN_FILE TASK_NUMBER BASE -- <verification command>
```

It runs the command, keeps full output in
`<workspace>/task-<N>-tests.log`, prints the tail, and — only if it
passes — appends:

`Task <N>: complete (commits <base7>..<head7>, tests: <command> → <result>)`

A failing run records nothing; the task is not complete. If it fails,
fix and re-run **once**. A second failure means the task's steps were
not actually verified — go back to the failing step and re-run its
gate; do not re-run `task-done` a third time hoping for a different
result.

For non-code plans the "verification command" is the task's check
(e.g. a check script, or a command that confirms the deliverable
exists and matches the brief). Never pass `true` as a substitute for a
check that exists — `true` proves nothing and the ledger line it
writes is a lie.

## Stop conditions — your enforcement duty

You are the phase that fires the stops. When one fires, stop, ledger
exactly what happened, and hand the decision to the user:

1. **Step fails verification twice** — see the attempt table above.
2. **Ambiguity that changes scope** — the correct outcome depends on
   a choice the plan and spec do not answer, and the choice changes
   what gets built, spent, or promised.
3. **Scope creep** — work the plan does not ask for. Ledger it as a
   candidate for a follow-up plan; do not do it, do not verify it.
4. **The original's four hard stops** — irreversible/destructive
   operation; security-sensitive action; side effect outside the
   worktree (merge, push to a shared branch, publish); plan so broken
   every path forward is a guess.

## Rules that never bend

- Never mark a step done without its verification evidence. This rule
  overrides everything else in this skill, including momentum and
  deadlines.
- Never claim what you did not run or see.
- Never pass a step because the fix "obviously" works. Re-run the
  verification and read the output.
- Never write a completion line for a task with an unverified step in it.
- A failing `task-done` run records nothing — do not write the
  completion line by hand to "catch up".
