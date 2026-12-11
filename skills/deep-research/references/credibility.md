# Source Credibility — Scoring Rubric

Used by angle-research (when extracting), gap-analysis (when weighing), and verification (when adjudicating). A claim's strength is never "a source said it" — it is the source's quality, how many independent sources agree, how recent they are, and whether anyone disagrees.

## Quality tiers

| Tier | What counts | Weight |
|---|---|---|
| primary | Official data, the organisation itself, peer-reviewed work, official documentation, the law or regulation itself, a dataset you can inspect | Highest — the only tier that can carry an extraordinary claim |
| secondary | Reputable journalism, analyst reports, textbooks, expert explainers that cite their sources | Strong, but trace the claim to its primary source before finalizing |
| practitioner | Practitioner blogs, engineering posts, community write-ups with named authors and a method | Useful for practice and sentiment; never the sole support for a number |
| blog | General blogs, listicles, SEO content, marketing pages, press releases | Weak — a starting lead, not evidence |
| forum | Forums, social posts, comments, anonymous pages | Weakest — sentiment and leads only |
| unreliable | No date, no author, no sources, content farm, known misinformation, paywalled/unreadable | Zero — never a finding |

Rules:
- An extraordinary claim needs a primary source. A blog cannot carry it, however confident it sounds.
- A press release is the company talking about itself — treat it as a claim by an interested party, not as independent confirmation.
- A source with no publish date is suspect for any time-sensitive claim. No date = no freshness.
- Trace every secondary citation to its primary source before the report is written (see the main SKILL.md). If the chain ends at a blog, say so on the claim.

## Weighting a finding — frequency × recency × diversity

A finding's confidence comes from three multipliers, not one:

- **Frequency** — how many independent sources say the same thing. Two independent sources are the minimum for a finding; one source is UNVERIFIED, however good it is. Sources that copy each other (same wire story, same press release, same dataset) count as ONE source, not two.
- **Recency** — how fresh the sources are for the question. A 2023 figure does not answer a 2026 question. For fast-moving fields, prefer sources from the last 12 months; flag anything older on the claim.
- **Diversity** — how different the sources are. A claim confirmed by an official doc AND a practitioner post AND a news report outweighs a claim confirmed three times by the same kind of source. A complaint or finding echoed across unrelated source types is worth more than one loud isolated mention.

Confidence follows from the product of the three:
- **high** — multiple primary sources, agreeing, recent, diverse; unanimous votes.
- **medium** — secondary sources, or split votes, or thin diversity, or aging sources.
- **low** — single source, blog/forum quality, or old. Low-confidence findings are reported as tentative, never as settled.

## Credibility label — one line per finding

Every finding carries a label in this exact shape: `confidence — <source mix> — <freshness> — <votes>`.

- **Source mix:** the count by quality tier, for example `2 primary + 1 secondary` or `1 primary + 2 practitioner`.
- **Freshness:** the publish-date range of the sources behind the finding, for example `2025–2026`. When a source has no date, write `undated` for it and lower confidence one step.
- **Votes:** `unanimous` (no refutes), `split` (one refute), or the vote count on the deep-tier decisive round.

Examples:
- `high — 2 primary + 1 secondary — 2025–2026 — unanimous`
- `medium — 1 primary + 1 secondary — 2024–2026 — split`
- `low — 1 blog — 2023 — split`

A finding without a label is not ready for the report.

## Contradictions — report both, never silently pick one

When sources disagree:
1. Record the disagreement exactly: what each side claims, with its source, date, and quality.
2. Judge which side is more credible and say why in one line — primary over secondary, newer over older, the source with the data over the one repeating it, the named author with a method over an anonymous page.
3. Surface the disagreement in the report. Smoothing it over with confident-sounding prose is forbidden.
4. If the disagreement is on a decisive claim and cannot be resolved from the sources at hand, the finding is **unresolved**, and the report says what would resolve it (which source, which dataset, which expert).

## Triangulation — the minimum bar

- Every decisive claim needs **2+ independent sources** before it is a finding.
- A claim with exactly one supporting source is **UNVERIFIED** — it goes in the unverified list, not in the findings, no matter how plausible it sounds.
- A claim contradicted by a credible source is **killed** (2 of 3 verification votes) or **contested** (1 of 3) — contested claims go in the report's conflicts section with both sides.
- Never let a single search result, a single snippet, or a single agent's word stand as proof. If only one agent saw it and no second source confirms it, it is a lead.
