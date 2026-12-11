---
name: rubric-design
description: "Use when starting an evaluation run, before any scoring: design the scoring rubric — dimensions, level descriptions, weights, per-dimension minima, and pass thresholds — from what matters for the task, not from what is easy to measure."
---

# Rubric Design (Evaluation, Phase 1)

Your job: turn "how good is this?" into a written rubric a stranger could score with. You score nothing and build no test cases. You return a rubric the orchestrator hands to the next phases.

## What you receive

What is being evaluated, what it is for, who will use the result, and the stakes (general use vs high-stakes: SME grant submission, HSC exam packs). Read `references/run-contract.md` first and follow it exactly.

## Steps

### 1. Name what matters, before measuring anything

- List the qualities that decide whether the output is good for its purpose — accuracy, completeness, citations, source quality, efficiency, language (Bengali script for exam work), tone, format. Start from the purpose, never from what is easy to count.
- Strike any dimension that does not change the user's decision. A dimension nobody acts on is noise.
- For each kept dimension, write one sentence: what a failure in this dimension costs the user.

### 2. Write level descriptions with observable signs

- For each dimension, write all five levels from the run contract: excellent 1.0, good 0.8, acceptable 0.6, poor 0.3, failed 0.0.
- Each level needs `observable_signs[]`: concrete things visible in the output (a quoted claim, a missing section, a wrong number). A level with no observable sign cannot be scored — rewrite it.
- Add `edge_cases[]`: 2–3 ambiguous situations per dimension with the resolution rule (for example: "output is accurate but in Roman Bengali — factual_accuracy stays high, language dimension fails").

### 3. Set weights and minima

- Start from the run-contract default weights (factual_accuracy 0.30, completeness 0.25, citation_accuracy 0.15, source_quality 0.10, tool_efficiency 0.20). Weights must sum to 1.0.
- Raise a weight only with a recorded reason: factual_accuracy to 0.40 for ShopExample briefings and exam packs; completeness to 0.35 for research reports; tool_efficiency to 0.30 for cost-sensitive runs.
- Set `pass_overall`: 0.70 general, 0.90 high-stakes. Set `per_dimension_minima`: 0.60 general, 0.80 high-stakes. A run fails when any dimension falls below its minimum, even when the overall score passes.

### 4. Check the rubric against the original's failure modes

- One aggregate number hides failure — confirm per-dimension minima exist.
- A dimension scored on vibes — confirm every level has observable signs.
- A rubric that rewards length — add an explicit conciseness sign to the completeness level descriptions ("every section adds value; padding counts against completeness").
- A rubric with no edge cases — add them now, not after the first disputed score.

## Return contract

Return exactly this, nothing else:

- **dimensions[]:** each with `name`, `weight`, `description`, `levels[]` (each: `score`, `label`, `description`, `observable_signs[]`), `edge_cases[]`.
- **pass_overall:** the threshold number.
- **per_dimension_minima:** one minimum per dimension.
- **rationale:** one line per weight choice and per threshold choice.
- **out_of_scope:** dimensions considered and struck, with one line each why.

## Rules

- No scoring, no test cases, no verdicts — that is the next phases' job.
- Weights sum to 1.0. A rubric whose weights do not sum to 1.0 is returned as broken, not scored.
- Never copy a rubric from the GitHub original without re-weighting it for the task in front of you — its default weights fit generic agent output, not the user's briefings or exam packs.
- If the task turns out to need a single yes/no check rather than a rubric, say so and stop: this phase is the wrong tool for it.
