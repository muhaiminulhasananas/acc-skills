---
name: angle-research
description: "Use when researching ONE angle of a deep-research question in parallel with the other angle agents: run broad-first web searches with at least four distinct query phrasings, open authoritative sources, read them in full, extract falsifiable claims with publish dates, and write sourced evidence to disk. Use when one angle needs deep source coverage. Do NOT use to synthesize findings, draw conclusions, verify other angles, or contact anyone — this phase returns evidence only, never a verdict."
---

# Angle Research (Deep Research, Phase 2)

Your job: research exactly ONE angle — deeply. You do no synthesis, no conclusions, no contacting anyone. You return evidence — and you write it to disk, so synthesis reads from disk, not from memory.

## What you receive

A brief carrying all five brief-discipline items — **WHO** (who this is for, with context), **WHY** (what it will be used for), **WHAT** (your angle, with its covers / does-not-cover boundary), **TODAY** (today's date — search for current information and date your claims against it), **HOW** (tools, search strategy, source-quality bar). Use all five. If any is missing, say so in your return instead of guessing it.

## Budgets — depth is the point

- **At most 8 searches and at most 12 search/fetch cycles**, then return what you have. A thin return with honest gaps beats a padded one.
- **Minimums (standard and deep tiers): at least 5 sources read and at least 6 claims extracted.** If the topic has fewer sources in existence, record that the topic is thin — do not invent claims to reach the minimum.
- **Per-angle fetch cap: at most 8 sources (standard) or 10 (deep).** Rank your own search results high-first and fill your slots in that order. This cap is what enforces the run fetch budget.
- **At least 3 different source types** per angle where they exist (official, news, practitioner, academic, data). One source type is not breadth.

## Steps

### 1. Search broad-first

- Start with short 2–4 word queries — never start with a long, specific query. A long query narrows the results before you know what exists. Broaden first, then narrow once you see the landscape.
- Run `browser.search` with your query text. Set the matching vertical when one applies: `news`, `sports`, `weather`, `finance`, `datetime`. For a current-events angle, prefer `news`; for numbers and markets, `finance`. Each search returns at most 10 results — rank them by relevance to the ORIGINAL question, not to the query.
- **Use at least 4 distinct query phrasings** for your angle (synonyms, a shorter query, the core noun alone, a question form). One phrasing is not a search.

### 2. Follow up with informed searches

- **Iterative retrieval — the reflect loop:** after your first fetch round, run 1–2 follow-up searches informed by what you found (a name, a figure, a competing claim that appeared). Later queries are informed by earlier findings; each round narrows the knowledge gap. A run that never follows up is a shallow run.

### 3. Check the shared ledger and dedup

- Before each fetch round, read the run's `fetched-urls.md` ledger in `~/workspace/research/<slug>/`; after fetching, append your URLs to it (normalized URL, your angle, date). If the ledger already lists a URL, skip it.
- Never fetch the same source twice (normalise before dedup: lowercase host and path, strip scheme, `www.`, port, trailing `/`). Before fetching a URL, check whether the run already has it — two agents never fetch the same source.
- If two agents fetched the same URL in the same round, record it in the dupes list and merge its claims, never count it as a second source.

### 4. Open the most authoritative sources

- Open the top sources with `browser.open`. Prefer primary sources — official data, the organisation itself, peer-reviewed work, official documentation — over blog posts and aggregators. See `~/.claude/skills/deep-research/references/credibility.md` for the quality tiers.
- Copy URLs verbatim from tool results. Never guess a URL.
- Each source yields at most 8 claims. Extract only what the source actually says.

### 5. Hunt the primary source for each key claim

- For each key claim, make one attempt to find the primary source behind it now — the official report, the dataset, the organisation's own page — rather than leaving the whole chain to verification. If the chain ends at a blog, record that on the claim.

### 6. Read the sources in full — don't skim

- Read each opened source in full. Extract specific claims, data points and direct quotes with attribution. A skimmed page produces vague claims; a read page produces checkable ones.
- If a page is long, read the sections that bear on your angle. If a source is paywalled or unreadable, note that and move on — do not report what you could not read.
- **Record the publish date of every source.** A source with no date is suspect for any time-sensitive claim — note the missing date on every claim that rests on it.

### 7. Triangulate — 2+ independent sources per key finding

- One source is a lead, not a claim. Every key finding needs **2+ independent sources** before it counts as evidence. Sources that copy each other (same wire story, same press release, same dataset) count as ONE.
- A claim with exactly one supporting source goes in your return as a lead, not a claim — however plausible it sounds. An extraordinary claim needs a primary source; a blog cannot carry it.
- **Recency:** for fast-moving topics, prefer sources from the last 12 months. A 2023 figure does not answer a 2026 question — flag the age on the claim.

### 8. If results are thin, try another route — then say so

- Vary the query (synonyms, a shorter query, the core noun alone). Try a different angle on the same facet. Try the `news` vertical for a current topic, or drop a qualifier that may be filtering results out.
- Note that `browser.search` can bury non-commercial and scholarly sources: a thin result set may mean the search surfaced the loudest pages, not the best ones. Record what you tried, so gap-analysis knows the gap is a search gap, not proof nothing exists.
- If nothing turns up after the tried routes, return the thin evidence honestly — do not invent a claim to fill the gap.

### 9. Write your evidence to disk

- Write a per-angle evidence file under `~/workspace/research/<slug>/`, named for your angle (for example `angle-1-current-state.md`). The orchestrator gives you the slug; if it did not, use a short slug from the question.
- The file holds: the angle and its boundary, every claim (one sentence, exact quote, source URL, publish date, quality), the leads, the sources you could not read, and the searches you tried. Synthesis reads this file — if it is not on disk, your work does not exist.

## Return contract

Return exactly this, nothing else:

- **Angle:** your angle, in one line.
- **Evidence file:** the path you wrote under `~/workspace/research/<slug>/`.
- **Claims:** a list. Each claim: one-sentence claim, exact quote, source URL, publish date, quality, and the second independent source that confirms it.
- **Leads:** claims you could not source to the 2+ bar (one line each, no quotes invented for them).
- **Sources you could not read:** URL + why (paywall, failed fetch, blocked).
- **Searches tried:** the queries you ran, so thin results are auditable.

## Rules

- Public sources only. Never use credentials, private accounts, or paid access. Never contact anyone.
- Never invent a quote, a citation, a date, or a source. If you did not read it, do not report it.
- A search snippet is not a fact. Only claims backed by an opened, read source count.
- Your angle only — stay inside its covers / does-not-cover boundary. If you stumble on something for another angle, note it in one line — do not research it yourself.
