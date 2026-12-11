---
name: implement-spec-mapping
description: "Use when intake returns GO and the step map does not exist yet: turn the spec into a spec-to-step map with one testable acceptance and one verification command per step, plus the task graph and the frontier of steps ready now. Do NOT use to write code or to run verification."
---

# Mapping (Implement Spec, Phase 2)

Your job: turn the spec into a map that execution can follow without guessing. You write no code and run no verification. You return the completed map in the tracker.

## What you receive

The intake return (spec source, tier, tracker path, out-of-scope list, known blockers) plus the spec itself.

## Steps

### 1. Read the contract and the tracker

- Read `references/execution-contract.md` in full. The tracker schema, gate rules, and budgets there are fixed.
- Open the tracker intake created. Every row you add follows its schema exactly.

### 2. Split the spec into steps

- One step per testable outcome, not per paragraph. A step that hides two outcomes is two steps.
- Every step names the spec section it implements, verbatim (for example "§2.1 quick tier"). A step with no spec section is scope creep — it does not enter the map.
- Check coverage both ways: every spec section has at least one step, and every step traces to a spec section. A spec section with no step goes in `unmappable[]` with its verbatim quote.

### 3. Give every step one acceptance and one verification command

- **Acceptance:** one sentence, testable, observable — what is true when the step is done. No vague verbs. "Checkout charges the express fee for orders over 5 km" is an acceptance; "improve checkout" is not.
- **Verification command:** the exact command, check, or read that proves the acceptance — a test command, a function run with quoted inputs, a file read, a build. If no such command exists for a step, the step is not ready: send it back to intake as an ambiguity (S1), never invent a check that proves nothing.
- Record both in the step's tracker row before execution starts. A row without a verification command blocks its step.

### 4. Build the task graph and frontier

- **Task graph:** for each step, list the steps it depends on (it needs their output first). A step with no dependencies is ready now.
- **Frontier:** the steps ready now — no unmet dependencies, no S4 blocker. The frontier is what execution fans out on.
- **MECE check on the graph:** no two steps do the same work; together the steps cover the whole spec. If two steps overlap, merge them. If a facet has no step, add one or name it as a gap.
- Respect the tier: large tier maps one milestone at a time (at most 10 steps per milestone), and the next milestone is mapped only after the previous one closes.

### 5. Confirm the budgets

- Fix attempts per step: at most 2. Parallel implementers: at most 3. Note any step whose verification is expensive or slow, so execution plans around it instead of skipping it.

## Return contract

Return exactly this, nothing else:

- **step_map:** the completed table in the tracker — every row with spec section, step, depends-on, acceptance, verification command, status `open`.
- **task_graph:** step → depends-on, for every step.
- **frontier[]:** steps ready now, with no unmet dependency and no S4 blocker.
- **unmappable[]:** spec sections with no testable step, quoted verbatim (or "none").
- **milestones[]:** for the large tier, the milestone split (or "single run" for small/standard).

## Rules

- No code, no verification runs — that is the next phases' job.
- A step without an acceptance and a verification command does not enter the map. There is no "verify later" row.
- Never add work the spec does not ask for. A tempting extra goes in the tracker's out-of-scope list, not in the map.
- If mapping exposes a contradiction between two spec sections, STOP under S6 and surface both sides with quotes.
