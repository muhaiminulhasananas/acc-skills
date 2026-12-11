---
name: executing-plans
description: "Execute an implementation plan yourself, task by task, in this session. Use when you have a plan from writing-plans and are the implementer - your human partner chose inline execution, or no subagent tool is available. Do NOT use when the plan's tasks are mostly independent and subagents are available - use subagent-driven-development instead."
---

# Executing Plans (Muse)

Execute the plan yourself, task by task, in this session: no implementer subagent per task, no reviewer per task. One fresh-context review of the whole change at the end.

**Why inline:** subagent-driven development pays for a fresh implementer and a fresh reviewer on every task, each re-reading the codebase from zero. Inline execution pays for one context (yours) plus one reviewer at the end. What it gives up is a fresh context per task and a second pair of eyes per task. This skill keeps what those two things bought, by other means: the brief is the spec, the ledger is your memory, TDD is the per-task gate, and the final reviewer is the second pair of eyes.

**Core principle:** the plan already did the thinking. Execute it exactly, prove each step with a test you watched fail and then pass, and leave a record that survives your own forgetting.

## Before you start

- Read the plan file and the spec it points to, in full. Keep the plan's task list in `todo.write` — one item per task, checked off as each completes.
- Keep a ledger: a short running record (in the plan file or a `ledger.md` beside it) of what each task changed, each test run and its result, and every ruling (below).

## Execute task by task

- One task at a time, in the plan's order. Each task follows test-driven-development (`skills/test-driven-development/SKILL.md`): write the failing test, watch it fail, implement the minimum to pass, run the tests, commit.
- Between tool calls, narrate at most one short line — the ledger and the tool results carry the record.
- Build with the artifact tools for documents, decks, spreadsheets and web apps — they keep an editable source the user can revisit.

## Continuous execution

Do not pause to check in with your human partner between tasks. They chose inline execution to spend less, not to answer "should I continue?" after every task. Execute all tasks from the plan without stopping.

## Rulings, not stalls

Conflicts, ambiguities, plan defects — decide them. The spec is the binding authority, the plan is its argument, and your judgment settles what neither answers. Record every decision in the ledger as `Ruling: <what you decided> — <why> — <what it costs if wrong>`, and keep going. Deviating from the plan without a ledgered ruling is a decision made in secret.

Four things stop you, and only these: an irreversible or destructive operation; a security-sensitive action; a side effect outside this work (a merge, a push to a shared branch, a publish); and a plan so broken that every path forward is a guess. For those, stop and ask.

## Completion contract

Each task ends with a short entry in the ledger: what was delivered (files), the test output that proves it (the failing run you watched, then the passing run), and any ruling the task forced. A task with no test evidence in the ledger is not complete — it is asserted.

## Common rationalizations

- "The plan is clear enough, I'll skip the ledger" — the ledger is what survives your own forgetting. Keep it.
- "This task is too small for TDD" — a small task with no test is how a small bug ships.
- "I'll verify everything at the end" — verification per task is what makes the end fast.

## Finish

- One fresh review of the whole change at the end: does it do what the plan asked, and nothing extra? Read the diff, run the full test suite, and open any artifact to check it reads correctly.
- Run verification-before-completion (`skills/verification-before-completion/SKILL.md`) before claiming anything is done.
- Mark every task complete in `todo.write`. Report what was built, what was verified and how, in the user's language. Lead with the result.
