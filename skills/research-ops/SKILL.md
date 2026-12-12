---
name: research-ops
description: Evidence-first research for current-state questions — fresh facts, comparisons, vendor/product enrichment, and recommendations grounded in up-to-date public sources plus supplied local context, with explicit evidence boundaries. Use when the answer depends on how things are now, not on training data.
---

# Research Ops

## Start from what is already known
Read supplied files, links, and prior context before searching. Restate the decision the research must support; research without a decision becomes a pile of facts. Note what is already established so effort goes to the gaps.

## Classify the ask
- **Fact lookup** — one verifiable current fact (price, version, date, availability).
- **Comparison** — options against criteria the user cares about; elicit or state criteria before gathering.
- **Enrichment** — fill known fields for known entities.
- **Recommendation** — comparison plus a defended choice and its conditions.
The class sets the evidence bar: a recommendation needs primary sources for load-bearing claims; a lookup needs one authoritative source, checked for date.

## Evidence path (lightest first, escalate only as needed)
1. Primary/official sources: vendor docs, pricing pages, filings, standards, release notes.
2. Reputable secondary: established publications, analyst or benchmark reports with methodology.
3. Community signals (forums, issues, reviews) for lived experience — labeled as such, never as fact.
Check publication/update dates on everything; a two-year-old pricing page is a historical document. Prefer sources you can cite with a URL and access date.

## Working rules
- Separate **found**, **inferred**, and **unknown** in notes and in the report. Never launder an inference into a fact by repetition.
- When sources conflict, report the conflict and which source is more authoritative/recent — do not average them silently.
- Numbers need units, dates, and conditions (plan tier, region, currency). "Starts at $X" without conditions is marketing, not evidence.
- Do not fabricate citations, quotes, or statistics; if a claim cannot be sourced, say so and downgrade it.
- Respect access boundaries: no paywall circumvention, no scraping against terms, no personal data aggregation about private individuals.

## Report shape
Answer first (the fact / the comparison table / the recommendation with conditions). Then evidence: key claims with citations and dates. Then boundaries: what was not checked, what is stale, what would change the conclusion. Keep the trail reproducible — queries or source list sufficient for someone else to re-walk it.

## Decide whether to systematize
One-off question → answer it. Recurring need (weekly competitor check, price watch) → propose a repeatable checklist or scheduled run with fixed sources and diff reporting, and get approval before automating.

## Pitfalls
- Answering a current-state question from memory because it "sounds right."
- Citing a search snippet instead of opening the source.
- Cherry-picking sources that support the expected answer.
- Burying uncertainty in footnotes while the headline sounds certain.

## Verification gate
- Every load-bearing claim has a dated, opened source behind it.
- Conflicts and unknowns are visible in the report, not smoothed over.
- A reader can reproduce the search from the recorded sources/queries.
