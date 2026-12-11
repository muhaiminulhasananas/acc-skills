---
name: council
description: Convene structured multi-voice deliberation for ambiguous, high-stakes decisions — independent Skeptic, Pragmatist, and Critic perspectives synthesized into a verdict with dissent preserved. Use for go/no-go calls and trade-offs with no obvious winner.
---

# Council

Some decisions don't need more analysis; they need *disagreement*, structured so it surfaces what one viewpoint — especially the one already anchored in the conversation — would miss. Council convenes independent voices with opposing mandates, then synthesizes without flattening the dissent.

## When to convene

- Multiple credible paths, no obvious winner (monorepo vs. polyrepo, ship vs. hold, build vs. buy).
- Go/no-go calls where optimism is cheap and consequences are real.
- The user asks for second opinions or explicitly wants pushback.
- You notice the conversation has anchored early on one option.

Not for: factual questions (look it up), code review (review the code), implementation planning (plan it), or decisions the user has already made and wants executed. Council advises; it never decides for the user.

## The voices

- **Architect (you, in-context):** frames the question, states your current leaning and why — first, in writing, so later synthesis can't pretend you were neutral.
- **Skeptic:** attacks assumptions. What must be true for this to work? What evidence is missing? What's the base rate for efforts like this?
- **Pragmatist:** attacks cost and timing. What's the cheapest reversible step? What does delay cost? What can be decided later?
- **Critic:** attacks the option itself. Steelman the strongest alternative; find the failure mode nobody wants to name.

Each voice gets the same compact brief and works **independently** — no seeing each other's output first, or anchoring just moves to the first voice. Subagents are ideal; if unavailable, simulate with genuinely separate passes and label them as such (simulated independence is weaker — say so).

## Workflow

1. **Extract the real question.** One sentence, decidable: "Ship the flag-gated rollout Friday, or hold two weeks for the full migration?" If it can't be phrased as a choice, it's not ready for council.
2. **Assemble the brief.** Facts, constraints, options, what's known/unknown, stakes and reversibility. Compact — voices reason worse on bloated briefs, and every included detail should matter.
3. **State the Architect position** before launching voices.
4. **Launch voices in parallel** with their mandates. Require each to end with: recommendation, strongest reason, and what evidence would change their mind.
5. **Synthesize with guardrails:**
   - Report where voices agree, where they genuinely conflict, and which conflicts are factual (resolvable) vs. values (user's call).
   - Don't average into mush. If two voices say ship and one identifies a fatal flaw, the flaw leads the report.
   - Check your own bias: did synthesis conveniently ratify your opening position? If so, re-read the dissent before finalizing.
6. **Present the verdict** (format below) and hand the decision back.

## Output format

```
## Council: [decision]
**Question:** ...
**Verdict:** [recommendation] — confidence [low/med/high], because [one line]
**Where voices agreed:** ...
**Dissent that matters:** [strongest objection, fairly stated]
**What would change this:** [evidence/condition]
**Next step if you agree:** [smallest concrete action]
```

## Multi-round follow-up

If the user pushes back or new facts arrive, reconvene only the voices whose position the new information touches, and show what changed. Don't rerun the full council for a clarification.

Persist the verdict only if the user wants a record (decision log, ADR via `context-and-decisions`); otherwise it lives in the conversation.

## Pitfalls

- **Fake independence:** voices that read each other, or one model role-playing four agreeing personas. Mandates must genuinely conflict.
- **Synthesis as vote-counting:** 3–1 isn't truth; weight by argument quality and evidence.
- **Burying dissent:** a verdict that hides the strongest objection is advocacy, not deliberation.
- **Council as delay:** if the decision is reversible and cheap, the Pragmatist answer — try it — usually wins. Convening council over trivia wastes the user's attention.
- **Deciding for the user:** end with a recommendation and the trade-off, not an announcement.
