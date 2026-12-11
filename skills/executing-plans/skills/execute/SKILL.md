---
name: execute
description: "Use during an inline plan execution, once Setup built the step map: run the task loop — one task at a time, steps in plan order, TDD for code steps, rulings for plan defects, continuous execution between tasks."
---

# Execute (Executing Plans, Phase 2)

Your job: work the plan, task by task, step by step, in this session.
You do not verify completion — that is the Verify phase's gate, run
after every step and at each task's end. You do the work and you record
every deviation as a ruling.

## What you receive

The plan file, the workspace path, the step map
(`<workspace>/step-map.md`), the ledger (`<workspace>/progress.md`),
and the task number to start from (Setup tells you if this is a
resume and which step is first).

## Steps

### 1. Take the task

- Run `scripts/task-start PLAN_FILE N` by its absolute path. It prints
  the brief path and BASE (the commit the task's range is cut from).
  Read the brief for every task, including ones you remember from
  Setup: what you remember is a summary, the brief has the exact
  values, signatures, and test cases.
- For non-code plans the "brief" is the task's section of the plan plus
  its rows in the step map — re-read both, not your memory of them.
- Mark the task's todo `in_progress` and its first step
  `in_progress` in the step map.
- Bookkeeping rides along with work — a ledger append in the same call
  as the commit or the verification, never in a call of its own.

### 2. Work the steps, in order

- The plan's steps are already in order; follow them in that order.
  Never skip ahead to a later step because it looks easy, and never
  reorder steps without a ledgered ruling.
- **Code steps (TDD):** follow test-driven-development — the test
  step's code is written first and run first. Watching it fail is a
  step, not a formality. A test that passes before the implementation
  exists is a finding about the test: stop and investigate, do not
  proceed as if the step passed.
- **Non-code steps:** do the step, then immediately produce its
  verification evidence (file read back, field checked, page seen).
  Do not batch evidence for later — evidence written later is evidence
  reconstructed, not seen.
- **Long output:** redirect long command output to a file in the
  workspace (`<workspace>/task-<N>-<step>.log`) and read its tail.
  Everything you print, and every tool result, stays resident in your
  context for the rest of the session — keep it small.
- **Narration:** between tool calls, narrate at most one short line —
  the ledger and the tool results carry the record.

### 3. Compare every step against its Expected line

Every step that runs a command or produces an observable outcome has
an `Expected:` line in the step map. Run the check, read the output,
and compare. Three outcomes, and only three:

- **Matches.** Hand the step to Verify (the gate runs immediately —
  do not queue verification for the end of the task).
- **The work is wrong.** The step's output does not match because of
  what you just did. Use systematic-debugging: find the cause; never
  patch the symptom to make the output match. Ledger the failure as
  `Step <ID>: failed attempt <1|2> (<what happened, what you tried>)`
  and try again with a different diagnosis. A second failure with the
  same diagnosis is not a second attempt — it is the same attempt
  repeated.
- **The plan is wrong.** A step contradicts the spec, an interface
  from an earlier task does not match what this task consumes, a
  command that cannot work. Rule on the smallest change that satisfies
  the spec, ledger it as
  `Task <N>: Ruling: <finding> — <what you decided and why> — <cost if wrong>`,
  update the step map row, and continue. The ruling is carried, not
  remembered: later tasks that touch the same interface read it from
  the ledger.

### 4. Commit as the plan says

- Commit as the plan's commit steps say. A task that spans several
  commits is fine; BASE is what the review range is cut from, never
  `HEAD~1`.
- For non-code plans, "commit" means the plan's own checkpoint: save
  the file, record its path and what changed in the ledger line for
  that step. The record is the commit.
- Never commit (or checkpoint) a step whose verification has not passed
  its gate. An unverified commit is a claim the ledger cannot support.

### 5. Continuous execution between tasks

- Do not pause to check in with the user between tasks. They chose
  inline execution to spend less, not to answer "should I continue?"
  after every task. Execute all tasks from the plan without stopping.
- The only things that stop you are the four stop conditions in the
  main skill. When one fires, stop that step, ledger exactly what
  happened, and ask the user — do not push through, do not decide
  alone, do not silently skip the step.

## Rulings, not stalls

Conflicts, ambiguities, plan defects — decide them. The spec is the
binding authority, the plan is its argument, and your judgment settles
what neither answers. Record every decision in the ledger as
`Ruling: <what you decided> — <why> — <what it costs if wrong>`, and
keep going. Deviating from the plan without a ledgered ruling is a
decision made in secret.

A ruling is NOT a stop. A ruling is for a defect you can settle with
the spec as authority and a small, reversible change. If the defect
needs a choice the spec does not answer and the choice changes scope —
that is stop condition 2, not a ruling.

## Rules that never bend

- One task at a time, in the plan's order. No parallel tasks in an
  inline session — your context is the single thread.
- Never mark a step done yourself. Only the Verify gate marks a step
  `verified`, and only with evidence.
- Never patch a symptom to make a step's output match. Fix the cause
  or rule that the plan is wrong.
- Never do work the plan does not ask for. Scope creep is a stop
  condition, not initiative.
- No outward action (email, message, post, send, publish, push to a
  shared branch) without the user's explicit approval for that action.
