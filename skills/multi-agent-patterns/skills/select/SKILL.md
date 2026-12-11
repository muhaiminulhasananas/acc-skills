---
name: multi-agent-patterns-select
description: Phase 1 of multi-agent-patterns — run the single-agent test, walk the decision tree, pick one coordination pattern with a written justification, and set the run budget before any worker spawns.
---

# Select (Multi-Agent Patterns, Phase 1)

Decide whether multiple agents are justified at all, and if they are, which
pattern coordinates them. Nothing spawns in this phase. The output is a
pattern choice with a justification the orchestrator can defend.

## Inputs

- The user's task, in their words.
- What is already known: run `muse.memory_search` first so the choice uses
  the user's own records instead of a web guess.
- Today's date, for anchoring dated claims and deadlines.

## Steps

1. **Run the single-agent test.** Answer all three questions. If all three
   answers are NO, stop: one agent does the task, no pattern is picked.
   - **Context:** would one agent's context overflow with the task's
     inputs, retrieved documents, and tool outputs?
   - **Parallelism:** does the task split into 2+ branches that can run
     at the same time without each other's output?
   - **Specialisation:** do branches need different tools, prompts, or
     knowledge that would dilute one agent's attention?
   Record the three answers in `plan.md`. A choice with no test is a guess.
2. **Walk the decision tree, in order.** Take the first branch that fits;
   do not skip ahead to a favourite pattern.
   - Branches are independent and the answer is their union → **fan-out/fan-in**.
   - Each step transforms the previous step's output and order is the
     work → **pipeline**.
   - Decomposition is clear, one agent must hold the whole picture, and
     human oversight matters → **supervisor**.
   - The question is contested and one view would be a guess → **debate**.
   - The work has real layers of abstraction (strategy, planning,
     execution) → **hierarchical**.
   - Workers need shared state but no supervisor bottleneck → **shared
     blackboard**.
   - None of the above fits → return to step 1. The task was split wrong;
     re-split it instead of forcing a pattern onto it.
3. **Check the pattern against its when-not list** in
   `references/pattern-catalog.md`. If the pattern's when-not list matches
   the task, the tree was walked wrong — re-walk it.
4. **Set the budget, in numbers.** Worker count, wave count, debate
   rounds (max 3), pipeline stages (max 5), hierarchy layers (max 3),
   retry count (max 1 per worker). Write the numbers in `plan.md`. A
   budget written after dispatch is not a budget.
5. **Write `plan.md`** in the run workspace
   (`~/workspace/<project>/map/<run-slug>/plan.md`): the task, the three
   single-agent-test answers, the pattern chosen, the justification in
   two sentences, the rejected patterns with one reason each, and the
   budget.

## Return contract

Return to the orchestrator:

- `pattern:` the chosen pattern, or `single-agent` with the three test
  answers.
- `justification:` two sentences — why this pattern, why not the
  nearest alternative.
- `budget:` worker count, waves, rounds/stages/layers, retries.
- `plan_path:` the path of `plan.md`.
- `rejected:` each rejected pattern with one reason.

## Rules

- Never pick a pattern because it sounds impressive. The smallest pattern
  that fits is the right one.
- Never pick debate for a factual question, and never pick fan-out for
  work where branch B needs branch A's output — that is a pipeline.
- Never write a budget as "a few workers" or "some rounds". Numbers only.
- Bengali delivery for study/exam work: the plan and the final report use
  Bengali when the task is HSC study work.
