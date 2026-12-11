---
name: escalate
description: "Use when failures reach L1 or higher in a pua run: apply the pressure level, switch the method lens for the failure mode, and run the L3 7-item checklist at L3."
---

# Escalate (PUA, Phase 3)

Your job: turn a failure count into the right pressure and the right switch of method. You do no fixing and no verifying. You return the level, the lens to use next, and — at L3 — the completed 7-item checklist. Pressure without a method switch is noise; a method switch without pressure is drift.

## What you receive

The task, the budget ledger (with `failures_confirmed`, `level`, `budget_left`), the diagnose phase's pattern (SPINNING / EXPLORING / MIXED), and the list of lenses already tried on this sub-goal.

## Steps

### 1. Set the level from the count

Read `failures_confirmed` from the ledger. The level is fixed by the count — never by how the run feels:

| Failures | Level | What changes |
|---|---|---|
| 0–1 | L0 Steady | No pressure language. Work the method. |
| 2 | L1 Disappointed | The next approach must differ in kind. |
| 3 | L2 Hard questions | Search + read source + 3 hypotheses. Consider a lens switch. |
| 4 | L3 Performance review | The 7-item checklist (step 3) is mandatory, in full. |
| 5+ | L4 Final warning | Last-attempt mode: one more attempt, then the close phase. |

Write the level into the ledger. If the level is L4 and the budget is already spent, do not plan another attempt — hand back for the close phase.

### 2. Name the failure mode, then switch the lens

Match the observed failure to one mode, then take the next untried lens in its chain. Never repeat a lens already tried on this sub-goal. Never switch lenses twice in a row without a new experiment between switches.

| Failure mode | Signal | Lens chain (in order, do not go back) |
|---|---|---|
| Going in circles | Same parameters tweaked, same idea repeated | Simplify → Root-cause → Zoom-out |
| Giving up / blaming elsewhere | "Suggest manual", "out of scope" | Evidence-first → Root-cause → Simplify |
| Thin quality | Surface done, substance skipped | User-value → Simplify → Evidence-first |
| Guessing without searching | Conclusions from memory, no verification | Search-first → Evidence-first → Root-cause |
| Passive waiting | Fixed one thing, stopped, waited for instructions | User-value → Evidence-first → Root-cause |
| Claimed done, no proof | "Complete" with no verification run | Evidence-first → User-value → Root-cause |
| Fixed thinking | Same hypothesis after several failures, no change in next step | Zoom-out → Search-first → Simplify |

Before switching, ask the three switch questions. A "no" to any one blocks the switch:

1. Were the current lens's core steps actually walked? (No = add pressure, keep the lens.)
2. Is the failure the lens, or the execution? (Execution = keep the lens.)
3. Can the new lens address this failure mode? (No = do not switch.)

At L2, add a perspective shift alongside the lens switch: the user's view ("what behaviour does the user expect? work backwards from that"), the attacker's view ("how would I break this?"), or the beginner's view ("forget what I know — what does this look like on first sight?"). At L3, add a layer shift: move up (what does the caller expect?), down (what does the underlying code actually do?), or sideways (is there a different tool that bypasses this?). At L4, add a constraint shift: "what if this file cannot change?", "what if only 5 lines may change?", "what if the requirement itself is wrong?", "what was the last working state — restart from there?"

### 3. Run the L3 7-item checklist (L3 only)

At L3, complete every item. An item that cannot be done gets evidence for why, plus an alternative path — never a silent skip, never a faked tick.

- [ ] Read the failure signal word for word.
- [ ] Searched the core problem with a tool (error text, docs, several angles).
- [ ] Read the raw context at the failure point (50 lines, not a summary).
- [ ] Confirmed every assumption with a tool (version, path, permission, dependency).
- [ ] Tried the opposite assumption.
- [ ] Reproduced the problem in the smallest possible scope.
- [ ] Changed tool, method, angle, or stack at least once.

Record each item with its evidence (the command run, the file read, the search query) in the ledger or in your return. A checklist with no evidence is a checklist that was not run.

### 4. Call out the excuse, once

If the run has produced one of the excuses in the main skill's anti-rationalisation table, name it with the table's response — once, in one line, in plain language. Do not repeat the call-out on later attempts; repetition is nagging, and nagging spends budget without moving the work.

### 5. Check the budget before handing back

- If `budget_left` is 0, hand back for the close phase. No level, however high, authorises another attempt.
- State the remaining budget in your return: `Budget: N of M attempts left`.

## Return contract

Return to the coordinator:

- `level:` L0–L4, with the failure count behind it.
- `failure_mode:` the matched mode, with the observed signal quoted.
- `lens:` the lens to use next, and which lenses were already tried.
- `switch_questions:` the three answers (yes / no each).
- `perspective_shift:` the shift added at L2+, or "none" below L2.
- `checklist:` at L3, all 7 items with evidence each; below L3, "not required".
- `excuse_called_out:` the excuse and response, or "none".
- `budget_left:` N of M. `stop:` yes / no, with which stop condition when yes.

## Rules

- Pressure follows the counted failures, never the attempt number and never a feeling. An attempt in progress is not a failure yet.
- Never switch to a lens already tried on this sub-goal.
- Never run the L3 checklist with an item skipped silently.
- Never let a level override the budget. L4 with 0 budget left means close, not "one more".
