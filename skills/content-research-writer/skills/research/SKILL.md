---
name: content-research-writer-research
description: Phase 2 of content-research-writer — research the brief's questions across 3-6 angles, read every source in full, grade each source by quality tier, and return an evidence ledger of claim, source, and quote.
---

# Research (Content Research Writer, Phase 2)

Research the brief's questions and return evidence, not prose. This phase follows the deep-research method at this skill's budgets: broad-first search, sources read in full, quality tiers, and a ledger where every claim carries its source and its exact quote. A claim that enters the ledger without a quote does not exist.

## Inputs

- `~/workspace/writing/<slug>/brief.md` — the brief, outline, research questions, and tier.
- The source quality tiers and claim rules in `references/citation-format.md` — read it before searching.
- Budgets: quick tier 6 sources read in full; standard 12; deep 20. A source counts only when its page text was read with `browser.open`.

## Steps

1. **Decompose the research questions into 3–6 angles** (standard tier 3–4, deep 5–6, quick 1). Angles are MECE: they cover the questions with no overlap and no gap. Name each angle in one line and list the brief questions it answers. Record the angles at the top of the evidence file.
2. **Search broad-first, per angle.** Start with short 2–4 word queries in `browser.search`; set the matching vertical when one applies (`news`, `finance`, `datetime`). Narrow only after the broad pass. Use 2–3 differently worded queries per angle so one phrasing cannot hide a source.
3. **Read sources in full.** Fetch each candidate with `browser.open`; copy URLs verbatim from tool results, never guess them. A search snippet is not a fact and never enters the ledger. Skip paywalled or unreadable pages and record them as skipped, with the reason.
4. **Grade every source by tier** (from `references/citation-format.md`): primary, secondary, practitioner, blog, forum, unreliable. Record the tier, the publish date (or "no date found"), and the author (or "no author") for each source. A source with no date is suspect for any time-sensitive claim.
5. **Extract falsifiable claims only.** For each source, write claims of the form "X is Y" with a number, a date, or a named actor — claims that could be proven wrong. For each claim record: the claim, the source (title, publisher, URL, date, tier), and the exact quote that supports it, copied verbatim. Paraphrase is not evidence.
6. **Triangulate before the ledger closes.** Every key claim needs 2+ independent sources. Sources that copy each other (same wire story, same press release, same dataset) count as ONE. A claim with exactly one supporting source stays in the ledger marked UNVERIFIED — it never becomes a finding. A claim contradicted by a credible source is marked CONTESTED with both sides recorded.
7. **Upgrade citations to primary sources.** When a secondary source cites a primary one (a report, an official announcement, a dataset), follow the chain and cite the primary source. If the chain ends at a blog, say so on the claim.
8. **Write `evidence.md`** to `~/workspace/writing/<slug>/evidence.md` (template below). Do not write draft prose in this phase.
9. **Return the handoff** using the return contract below.

## Evidence file template (`evidence.md`)

```markdown
# Evidence Ledger: [Title]
- date researched: <YYYY-MM-DD>
- angles: <numbered list, each with the brief questions it answers>
- sources read in full: <count> / <budget>

## Sources
| # | Title | Publisher | Date | Tier | URL |
|---|-------|-----------|------|------|-----|
| S1 | ... | ... | ... | primary | ... |

## Claims
### C1 — <claim in one sentence>
- status: verified | unverified | contested
- sources: S1, S4
- quote (S1): "<exact quote>"
- quote (S4): "<exact quote>"
- notes: <chain to primary source, or why it is unverified/contested>

## Skipped sources
- <URL or title> — <reason: paywalled / unreadable / duplicate of S2>

## Gaps
- <brief question with no satisfactory source, and what would answer it>
```

## Return contract

Return to the orchestrator:

- `evidence_path:` the path to `evidence.md`.
- `claims_verified:` count of verified claims.
- `claims_unverified:` count of unverified claims, with their IDs.
- `claims_contested:` count of contested claims, with their IDs and both sides in one line each.
- `gaps:` the brief questions with no satisfactory source.
- `sources_read:` count of sources read in full, against the budget.

## Rules

- Never invent a statistic, a quote, or an expert. Never cite a source that was not read in full. Never cite a search result page.
- A single source is not proof, however good it is. A press release is the company talking about itself — an interested party, not independent confirmation.
- For fast-moving topics, prefer sources from the last 12 months; flag anything older on the claim.
- Never present a price, availability, schedule, or account state as current unless the live source was checked for it. Record the check date on the claim.
- If the budget runs out before the questions are answered, stop and report the gap — do not keep searching past the cap.
- Never contact anyone on the user's behalf as part of research. Public sources only.
