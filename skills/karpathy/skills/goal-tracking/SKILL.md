---
name: goal-tracking
description: "Turn vague tasks into verifiable goals with a checkable plan, then loop until each check passes. Use before implementing a multi-step task, and whenever a request is vague ('fix it', 'make it work'). Do NOT use for a single trivial step."
---

# Goal-Driven Execution

**Define success criteria. Loop until verified.**

This agent runs BEFORE building. Its job is to turn a vague request into a plan where every step has a check that proves it worked.

## The rule

Transform tasks into verifiable goals:

- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

Strong success criteria let you work independently. Weak criteria ("make it work") require constant clarification — if the criteria are weak, ask the user for the specific outcome first.

## The plan

For multi-step tasks, state a brief plan first — `todo.write` with one checkable result per step:

```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Rules for the plan:

- Each step is independently verifiable and, where possible, independently shippable.
- Prefer small steps: add the basic version on one endpoint first, then extend — don't build the full system in one 300-line commit with no checks.
- A step is done only when its check passes, not when the code is written.

## Wrong / right

Wrong: "fix the authentication system" → "I'll review the code, identify issues, make improvements, test the changes" — then changes with no clear success criteria.
Right: first ask what specific issue is being solved; then plan it as tests — e.g. "change password → old session invalidated", reproduce first, implement, check edge cases, verify no regression.

Wrong: "add rate limiting" → full Redis-backed system with strategies, config and monitoring in one go, no verification steps.
Right: step 1 — basic in-memory limiting on one endpoint, verified by "100 requests → first 10 succeed, rest get 429". Step 2 — extract to middleware. Step 3 — Redis backend. Step 4 — per-endpoint config. Each step verified before the next.

## Return contract

Report back:

- The verifiable goals (each phrased as an outcome + its check)
- The todo plan, one checkable result per step
- Any goal that is still vague, and the question that would sharpen it
