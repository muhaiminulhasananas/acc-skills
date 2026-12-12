---
name: dev-team
description: Run a multi-role review session where PM, Architect, Developer, and QA personas each examine the same proposal from their own lens, then synthesise agreements, conflicts, and next steps. Use when designing a feature, reviewing a proposal, or onboarding an initiative and you want several professional perspectives in one pass.
---

# Dev Team

Four lenses on one problem, in one session, without four meetings. The value is not four summaries of the same opinion — it is the friction between roles that optimise for different things.

## When to use / not use

Use for feature design, proposal review, initiative kickoff, or a decision with product + technical + quality dimensions. Skip for single-discipline questions (just answer), trivial changes, or when a real stakeholder must decide — personas inform decisions, they don't replace owners.

## The personas

- **PM** — user problem, scope, success metric, what to cut, rollout and communication. Asks: "Who hurts today, and how will we know this worked?"
- **Architect** — boundaries, data flow, failure modes, scaling, reversibility. Asks: "What breaks at 10×, and what are we locked into?"
- **Developer** — implementation reality, effort drivers, unknowns, simplest version that proves value. Asks: "What's the riskiest assumption to test first?"
- **QA** — testability, edge cases, regression surface, observability. Asks: "How would this fail silently, and how would we notice?"

Each persona must commit to a position (recommend / recommend with conditions / oppose) — hedged non-positions waste the format.

## Workflow

1. **Extract the topic** in one sentence plus constraints (deadline, budget, non-goals). If the request is vague, state your interpretation and proceed.
2. **Build a bounded context summary** from the repo/docs: relevant existing systems, prior decisions, known constraints. Keep it short and factual; personas reason from the same facts.
3. **Run the four lenses** (parallel subagents if available, else sequentially in-character). Each returns: position, top 3 points, biggest risk, one question for another role.
4. **Present all four**, then a **synthesis**: where they agree (act), where they conflict (name the trade-off and who should decide), and a sequenced next-step list. Do not average conflicts away — a PM/Architect disagreement about scope vs durability is the finding.
5. **Offer follow-up**: deepen one lens, turn synthesis into a plan/tickets, or record the decision.

## Output shape

```markdown
## Dev Team: <topic>
**Context:** <3–5 lines>
### PM — <position> …
### Architect — <position> …
### Developer — <position> …
### QA — <position> …
### Synthesis
- Agreed: …
- Conflicts / trade-offs: …
- Recommended next steps: 1… 2… 3…
```

## Persistence rule

Only write files (decision record, plan) when the user asks or the session was convened to produce one; otherwise the report in chat is the artifact. If persisted, include dissent, not just the conclusion.

## Anti-patterns

Personas agreeing in four voices · generic advice unmoored from the context summary · QA reduced to "write tests" · synthesis that picks a winner without naming the trade-off · using the format to launder a decision already made.

## Reference

See [references/session-playbook.md](references/session-playbook.md) — role lenses, bounded-context trust boundary, parallel prompt shape, synthesis guardrails, worked example, failure modes. Read it before running this skill on anything non-trivial; the checklist there is part of the procedure, not optional background.
