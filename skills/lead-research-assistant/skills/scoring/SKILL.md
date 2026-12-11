---
name: lead-research-scoring
description: Phase 3 of lead-research-assistant — score every candidate 1-10 against the ICP, rank them, and reject weak fits instead of padding the list.
---

# Scoring (Lead Research Assistant, Phase 3)

Score first, strategise later. A lead that scores low is a rejection, not a "medium priority".

## Inputs

- The written ICP from profiling.
- The evidence-backed candidate list from searching.

## Steps

1. **Score each candidate 1–10** against the ICP, factor by factor: ICP alignment, signal of immediate need, budget availability, timing indicators, competitive landscape. Give the per-factor reasoning in one short line each — a bare number is not a score.
2. **Tier them:** high (8–10), medium (5–7), low (1–4).
3. **Reject the low tier** from the qualified list. Record why each rejected candidate failed (one line) so the user sees the judgement, not just the cut.
4. **Rank the survivors** highest score first. If the user asked for 20 and only 12 qualify, report 12 — never inflate a score to hit the count.

## Return contract

Return to the coordinator:

- `qualified:` ranked list — name, score, tier, one line of reasoning per lead.
- `rejected:` name + one line why, per candidate.
- `counts:` total found, high/medium/low, average fit score of the qualified list.

## Rules

- A score with no evidence behind it is a guess — score from the recorded evidence only.
- Never re-score to make the numbers look good. If every candidate is weak, say so and say what would make a strong one.
- A lead the user already knows (a name they gave) is scored like any other — familiarity is not a fit signal.
