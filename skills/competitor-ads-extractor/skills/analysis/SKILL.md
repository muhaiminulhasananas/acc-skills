---
name: competitor-ads-analysis
description: Phase 2 of competitor-ads-extractor — analyze one competitor's collected ads: problems, value props, audiences, themes with counts, copy formulas and creative patterns. Judges only the collected records; never invents ads or performance claims.
---

# Analysis (Competitor Ads Extractor, Phase 2)

Judge only what was collected. Every claim in this phase must trace to an ad record from Phase 1 — an ad count, a quoted line, a format label. No record, no claim.

## Inputs

- The ad records (CSV) from the collecting phase, plus its per-library outcomes and limits.
- If collecting retrieved few or no ads, say so in one line and analyze only what exists — never pad the analysis to hide thin coverage.

## Steps

1. **Themes with counts.** Group the ads by theme (problem, use case, feature, offer). Report each theme as a count and a share of the collected ads (e.g. "Productivity: 8 of 23 ads, 35%"). Themes with one ad are not a pattern — list them as singletons.
2. **Problems they highlight.** For each theme, the pain point in the ad's own words — one verbatim quote per problem, with the ad it came from. Rank by how many ads use it.
3. **Value props and positioning.** What the ads promise, in their words. One line per distinct promise; note which promise appears most.
4. **Audiences.** Who the ads speak to, inferred only from the copy and format (e.g. "startup founders" from solo-productivity copy, "enterprise" from security/compliance mentions). Label every audience as inferred, never as fact.
5. **Copy formulas.** Headline structures, CTA patterns, length and tone — with one example quote per formula. Note the shortest and the most repeated.
6. **Creative patterns.** Only from what the records actually show: format mix (image vs video vs carousel shares), visible layout or visual motifs described in the record, recurring hooks. Never describe a visual not in the record.

## Rules

- **Frequency is investment, not performance.** A theme in many ads means the advertiser keeps spending on it. Write exactly that. Never write "high-performing", "winning" or "successful" — no performance data exists in an ad library.
- **Counts beat adjectives.** "8 of 23 ads" beats "they focus heavily on". If the count is small, say the count and stop.
- **Quote, don't paraphrase, the copy that matters.** Best headlines and best body lines are quoted verbatim with the ad they came from.
- **Carry the coverage limits forward.** If collecting could not read a library, the analysis says which angles are therefore unknown — it does not fill them in.
- **Deep dives go to deep-research.** If a pattern needs sourced market context (e.g. why a pain point matters in this market), hand that question to the deep-research skill with the pattern as the brief — do not improvise the context.

## Output contract

Return: themes with counts + problems with quotes + value props + inferred audiences + copy formulas + creative patterns + the coverage limits carried forward. Save as `analysis-<YYYY-MM-DD>.md` next to the CSV. No cross-competitor comparison (that is Phase 3), no recommendations (that is Phase 4).
