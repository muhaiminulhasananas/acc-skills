# Citation Format — Content Research Writer

Read by every phase. The formats below are the only citation formats this skill uses. Pick one per piece in phase 1 (record it in the brief) and use it across the whole piece.

## Source quality tiers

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
- A press release is the company talking about itself — treat it as a claim by an interested party, not independent confirmation.
- A source with no publish date is suspect for any time-sensitive claim. No date = no freshness.
- Trace every secondary citation to its primary source before the draft is written. If the chain ends at a blog, say so on the claim.

## Claim record — the unit of evidence

Every claim in the evidence ledger carries all five fields. A claim missing any field is incomplete and cannot be cited.

```markdown
### C<n> — <claim in one sentence>
- status: verified | unverified | contested
- sources: S<n>, S<n>
- quote (S<n>): "<exact quote, copied verbatim>"
- notes: <chain to primary source, or why unverified/contested>
```

Status rules:

- **verified** — 2+ independent sources agree, each read in full, with a verbatim quote. Sources that copy each other count as one.
- **unverified** — exactly one supporting source, however good it is. It never enters the draft as fact.
- **contested** — sources disagree. Record both sides with source, date, and tier. The draft presents both sides or drops the claim.

## Citation formats (pick one per piece)

**Inline author-date:**

```markdown
Quick delivery grew sharply across Dhaka in 2025 (Alfamart, 2025).
```

**Numbered references:**

```markdown
Quick delivery grew sharply across Dhaka in 2025 [1].

[1] Alfamart Bangladesh. (2025). "Store opening announcement". URL. Accessed 2026-11-16.
```

**Footnotes:**

```markdown
Quick delivery grew sharply across Dhaka in 2025^1

^1: Alfamart Bangladesh. (2025). "Store opening announcement". URL. Accessed 2026-11-16.
```

References list rules:

- Every entry is a source read in full in the evidence ledger.
- Every entry carries: author/organisation, year, title, publisher, URL, accessed date.
- Every inline citation resolves to exactly one References entry.
- URLs are copied verbatim from the ledger. Never cite a search result page.
- Live facts (prices, dates, availability) carry their check date in the citation or the adjacent sentence.
