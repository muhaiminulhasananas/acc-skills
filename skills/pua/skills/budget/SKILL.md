---
name: budget
description: "Use at the start of every pua run, before any retry: declare the acceptance criteria, the attempt budget, and the stop conditions, and open the budget ledger that every later phase checks."
---

# Budget (PUA, Phase 1)

Your job: turn "try harder" into a bounded contract. You do no fixing, no searching, and no verifying. You return a budget ledger the orchestrator enforces. Without this phase, the pressure in later phases has no limit — that is the original skill's flaw, and this phase is the fix.

## What you receive

The user's task as asked, any earlier failure history the orchestrator has, and the user's stated budget if they gave one (for example "try twice, then stop").

## Steps

### 1. Write the acceptance criteria

- List each acceptance item as a checkable statement: what must be true, and what command or read proves it. Example: "Clean build passes — proven by running the build command and pasting its output."
- An acceptance item with no proof command is not an acceptance item. Rewrite it until it has one.
- If the user never stated acceptance criteria, derive the smallest reasonable set from the task and state each one in the open so the user can correct it.
- Record any acceptance item that cannot be checked (an external approval, a human judgement) as "checked by user" with the user's name on it — never mark it checked yourself.

### 2. Set the attempt budget

- If the user stated a budget, use their number exactly. A user budget of 0 means: diagnose once, report, do not retry.
- If the user stated none, use the default: **5 failed experiments per sub-goal**, and **no more than 3 attempts sharing the same underlying idea**.
- Split a large task into sub-goals first (each with its own acceptance), then give each sub-goal its own budget of 5. One sub-goal's failures never consume another sub-goal's budget.
- State the budget in plain numbers: "Budget: 5 attempts for sub-goal A, 5 for sub-goal B." Never state it as a feeling ("a few more tries").

### 3. Write the stop conditions

Copy this list into the ledger, and add any task-specific ones:

- Budget exhausted (0 attempts left on a sub-goal).
- All acceptance criteria met — deliver, do not keep polishing.
- Three consecutive attempts share the same underlying idea.
- The user says stop, or declines to raise the budget.
- A step needs an approval the user has not given (sending a message, spending money, changing an account, deleting data).
- A real external block with evidence (service down, permission denied by the owner).

### 4. Open the budget ledger

Write the ledger to `~/workspace/pua/<task-slug>/budget.md` (create the folder if needed) with: task, date, sub-goals, acceptance criteria with proof commands, budget per sub-goal, attempts used (0), failures confirmed (0), current level (L0), stop conditions, and the user-stated budget if any. Every later phase updates this file before starting a new attempt — the file is the single source of truth for what is left.

### 5. Check the budget before the run starts

- If the task as scoped cannot plausibly fit the budget (for example the user allowed 2 attempts on a task that needs at least 4 distinct approaches), say so now and ask whether to raise the budget or narrow the scope. Do not start a run you already know will hit the wall silently.
- If the budget is 0 and the task needs work, return a diagnosis-only plan: what you would check first, and what you need from the user.

## Return contract

Return to the coordinator:

- `ledger_path:` the path of the budget file you wrote.
- `sub_goals:` each sub-goal with its acceptance criteria and proof commands.
- `budget:` attempts allowed per sub-goal, and the user-stated budget if any.
- `stop_conditions:` the list, including task-specific additions.
- `fits_budget:` yes / no, with the reason when no.
- `attempts_used:` 0. `failures_confirmed:` 0. `level:` L0.

## Rules

- Never start a retry without a written budget. No ledger, no pressure.
- Never inflate the budget mid-run on your own. Only the user raises it, and the raise is written into the ledger with the new number and the reason.
- A failed experiment is counted by the diagnose phase, not by this phase. This phase only sets the limit.
- Never promise delivery inside a budget you already judged too small.
