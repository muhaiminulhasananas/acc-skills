---
name: receiving-feedback
description: "Handle feedback on built work - from your human partner or a reviewer - by verifying it against the work before implementing anything. Use when receiving feedback, corrections, or review comments on anything built. Do NOT use to agree performatively, implement blindly, or argue from comfort instead of evidence."
---

# Receiving Feedback (Muse)

Feedback on built work is a technical input, not a performance. Verify it before implementing it, and push back when the evidence says it is wrong.

**Core principle:** Verify before implementing. Ask before assuming. Technical correctness over social comfort.

## The response pattern

```
WHEN receiving feedback:

1. READ: the complete feedback without reacting
2. UNDERSTAND: restate each item in your own words — or ask
3. VERIFY: check each item against the actual work (read the code, the file, the artifact)
4. EVALUATE: technically sound for THIS work, in THIS context?
5. RESPOND: a technical acknowledgment, or a reasoned pushback
6. IMPLEMENT: one item at a time, test each
```

## Forbidden responses

**NEVER:**
- Performative agreement ("You're absolutely right!", "Great point!") — state the requirement or just act.
- "Let me implement that now" — before verification.
- Implementing anything while any item is still unclear.

**INSTEAD:** restate the technical requirement, ask a clarifying question, push back with technical reasoning, or just start working. Actions speak louder than words — when feedback is correct, a brief "Fixed. [what changed]" is the whole acknowledgment.

## Clarify first, implement second

If any item is unclear: STOP. Do not implement anything yet — items may be related, and partial understanding means wrong implementation.

```
Your human partner: "Fix items 1-6"
You understand 1, 2, 3, 6. Unclear on 4, 5.

WRONG: implement 1, 2, 3, 6 now, ask about 4, 5 later
RIGHT: "I understand 1, 2, 3, 6. I need clarification on 4 and 5 before implementing."
```

## Verify, then push back when it is wrong

Push back when a suggestion breaks existing functionality, the reviewer lacks full context, it violates YAGNI (an unused feature), it is technically incorrect for this stack, or it conflicts with your human partner's earlier decisions. Push back with technical reasoning and evidence — reference the working tests or code — not defensiveness. If you cannot easily verify a suggestion, say so: "I can't verify this without [X]. Should I investigate, ask, or proceed?"

**YAGNI check for "do it properly" suggestions:** search the work for actual usage first. If nothing uses it, ask whether to remove it instead of polishing it.

**From your human partner:** trusted — implement after understanding. Still ask if the scope is unclear. If feedback conflicts with their own prior decisions, stop and discuss it with them first.

## Implementation order

For multi-item feedback: clarify everything first, then implement in this order — blocking issues (breaks, security) → simple fixes (typos, imports) → complex fixes (refactoring, logic). Test each fix individually (test-driven-development) and verify no regressions (verification-before-completion).

## Return

Report back: what you verified, what you pushed back on and why (with evidence), and what you fixed — one item at a time, with the test output for each.
