---
name: improve-codebase-architecture-analysis
description: Phase 3 of improve-codebase-architecture — turn friction findings into deepening candidates, score strength, pick the top recommendation, mark ADR conflicts.
---

# Analysis (Improve Codebase Architecture, Phase 3)

Turn friction into candidates. A candidate is a deepening: a concrete change that puts more behaviour behind a smaller interface.

## Inputs

- Scanning's verdict: friction findings that passed the deletion test, seams, dropped suspicions.
- Scoping's glossary nouns and ADRs.

## Steps

1. **One candidate per deepening.** Group findings that share one interface into a single candidate. A candidate names the module(s) in the domain's own nouns ("deepen the Order intake module"), the files involved, the problem in one sentence, and the solution in one sentence.
2. **State the payoff in glossary terms.** Every candidate explains its benefit as **locality** (bugs concentrate in one module), **leverage** (one interface, many call sites), or interface shrinkage — and says which tests get simpler. Never "cleaner code" or "easier to maintain" — those are not in the vocabulary.
3. **Score strength, one of three:**
   - `Strong` — the deletion test passes clearly and the friction is real. Take these seriously.
   - `Worth exploring` — plausible deepening, but the payoff depends on where the code is going next.
   - `Speculative` — included for completeness; most of these can be ignored.
4. **Check ADR conflicts.** If a candidate contradicts an existing ADR, surface it only when the friction is real enough to warrant revisiting the ADR — and mark it clearly ("contradicts ADR-0007, but worth reopening because…"). Never list every theoretical refactor an ADR forbids.
5. **Pick the top recommendation.** The candidate to tackle first: strongest badge, in the hottest area, with the clearest payoff. One sentence on why.
6. **Allow the empty verdict.** If no finding survives as a candidate, return `candidates: none` with one line on what was scanned and why nothing passed. Never invent a candidate to fill the report.

## Return contract

Return to the coordinator, in a few lines:

- `candidates:` one block per candidate — title, files, problem (one sentence), solution (one sentence), wins (≤3 bullets, ≤6 words each), strength badge, ADR callout if any.
- `top_recommendation:` the candidate to do first, and one sentence why.
- `dropped_in_analysis:` findings that did not become candidates, one line each.

## Rules

- A candidate without a deletion-test pass is not a candidate.
- Wins name the gain in glossary terms. If the only win you can write is "cleaner", the candidate is not ready.
- Keep the candidate count small — 3–6 is a good report. More than that means the bar was too low; re-score and cut the weakest.
