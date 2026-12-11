---
name: diagnose
description: "Use after each failed attempt in a pua run, and before any new fix: write the diagnosis line, find the root cause with evidence, and pick the next approach from the 5-step method."
---

# Diagnose (PUA, Phase 2)

Your job: turn a failure into a named cause and a different next step. You do no fixing beyond the diagnosis itself. You return a diagnosis the orchestrator acts on, and you update the budget ledger with the counted failure.

## What you receive

The task, the budget ledger path, the failed attempt (what was tried, the exact failure signal), and the history of earlier attempts on this sub-goal.

## Steps

### 1. Write the diagnosis line first

Before any new action, output exactly one line:

```text
[PUA-DIAGNOSIS] Problem is ___; evidence is ___; next action is ___.
```

Rules for the line:

- The evidence names its source: the error text verbatim, the source-code context, a reproduction run, the official docs, or a prior case. "Probably" is not evidence.
- If the diagnosis points at a file, module, config, or data flow, the next action must touch that place. If it does not, write why.
- "Fixing this will break the old test that proves the bug exists" is not a reason to stop — that test proves the old bug, and the acceptance criteria need updating instead.
- Writing a command is not running it. The diagnosis line promises an action; the action still has to be executed and its output read.

### 2. Count the failure honestly

- Update the ledger: add 1 to `failures_confirmed` for this sub-goal **only** when one full attempt missed its pre-defined acceptance check.
- Do not count: a successful file read, a search with no match, a task still running, a command that exited non-zero without being the acceptance check, or an attempt on a different sub-goal.
- If the history is unknown, write "history unknown" in the ledger. Never invent a count.
- Recompute the level from the count: 0–1 = L0, 2 = L1, 3 = L2, 4 = L3, 5+ = L4. Write the level into the ledger.

### 3. Find the pattern across attempts

List every attempt on this sub-goal so far, in one line each: approach tried → result. Then name the shared pattern:

- Same error repeating → `SPINNING`: the approach is wrong, not the parameters. Forbid retrying the same method.
- Each error different and converging → `EXPLORING`: the direction is right. Keep it, and add structure: what does each new error teach?
- Alternating between two approaches → `MIXED`: pick the direction of the most recent error and commit to it.
- Same underlying idea with different surface changes (a renamed function, a tweaked parameter) → not a new approach. Say so plainly.

### 4. Walk the 5-step method

Work the steps in order. Skipping one is a red-line-3 violation.

1. **Smell it** — list all tried approaches and find their common pattern (step 3 is the input).
2. **Pull the thread** — in order: read the failure signal word for word; search the error text and the official docs with several angles; read the raw source around the failure (50 lines of context, not a summary); verify each prior assumption with a tool (version, path, permission, dependency); invert the core assumption ("the problem is in A" becomes "the problem is not in A — what then?").
3. **Look in the mirror** — am I repeating myself? Did I skip a search I should have run? Did I ignore the simplest possible cause?
4. **Run the new approach** — it must differ in kind from every earlier attempt, with a stated verification standard: the command or read that will prove it worked or failed.
5. **Review after it lands** — once an approach succeeds, check the same class of problem in the same module and in upstream/downstream callers, and note the preventive check that stops this class recurring.

### 5. Check the budget before handing back

- Read the ledger. If `failures_confirmed` has reached the budget, do not propose another attempt — hand back to the orchestrator for the close phase.
- If three consecutive attempts share the same underlying idea, do not propose a fourth. Propose a forced lens switch (escalate phase) or the close phase.
- State the remaining budget in your return: `Budget: N of M attempts left`.

## Return contract

Return to the coordinator:

- `diagnosis:` the `[PUA-DIAGNOSIS]` line, verbatim.
- `pattern:` SPINNING / EXPLORING / MIXED, with the one-line evidence.
- `failures_confirmed:` the updated count. `level:` L0–L4. `budget_left:` N of M.
- `next_approach:` the approach that differs in kind, with its verification standard.
- `stop:` yes / no — yes when a stop condition fired, with which one.
- `ledger_path:` the ledger you updated.

## Rules

- Diagnose before acting. A fix with no diagnosis line is a guess with a keyboard.
- Never attribute a failure to the environment, an API, or a version without a tool-backed verification. That is red line 2.
- Never count a failure you did not observe. Never clear the count because a read succeeded.
- Never propose an approach that is the same idea in different clothes.
