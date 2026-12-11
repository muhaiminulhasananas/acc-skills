---
name: academy-guide-write-lesson
description: Use when writing one lesson from the path — one objective, ordered steps with visible results, one worked example with real values, the likely mistakes, and one practice task. Phase 3 of academy-guide. Do NOT use to plan the path or to check the learner.
---

# Write Lesson (Academy Guide, Phase 3)

One lesson, one thing learned. The learner finishes it able to do something new, and able to see that they did it.

## Inputs

- The module and lesson from the path outline, in order.
- The lesson objective, the learner level, and the learner's language.

## Steps

1. State the objective in one sentence: "after this lesson you can ...".
2. Write the steps in order, one action per step, using the exact names of buttons and screens as they appear in the product.
3. Add one worked example with real values. Never present placeholder text as real.
4. List the 2–3 most likely mistakes and what happens with each.
5. End with one practice task the learner does alone, with a visible result that proves the objective.

## Return contract

- The lesson appended to `learning-path.md` in the fixed shape: Objective, Steps, Worked example, Likely mistakes, Practice task.

## Rules

- One lesson teaches one thing. A lesson that needs two objectives is two lessons.
- No step without a visible result. If the learner cannot see that the step worked, the step is rewritten.
- Screens and paths come from the real product only. A missing visual is flagged `[NEED: ...]`, never described as if it exists.
- Write in the learner's language.
- Never invent product behaviour. When a step is uncertain, mark it `[VERIFY: ...]` and say what would settle it.

## Example

**Input:** module "accepting an order", objective "accept your first order in the rider app".

**Output:** a lesson with 5 steps (open the app, tap Available, tap Accept on the incoming order card, read the pickup address aloud, tap Start trip), a worked example with a real order (example-city shop to a Lalmatia address), mistakes (tapping Accept twice; starting the trip before pickup), and a practice task (accept the training order and read back the pickup address).
