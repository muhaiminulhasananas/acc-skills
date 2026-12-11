---
name: browser-search-verify
description: "Use after the fetch phase of a browser-search run: check every claim against its source with an exact quote, require 2 or more independent sources for decisive claims, and sort the rest into verified, unverified, and killed. Do NOT use to fetch a new source — a missing source is a gap, not a reason to reopen fetching — or to write the final answer, which is the deliver phase."
---

# Verify (Browser Search, Phase 3)

Your job: test every claim the fetch phase brought back. You write no answer and fetch no new source — you return a verdict per claim.

## What you receive

The fetch return: `sources[]` with quotes, `unfetched[]`, `gap`, and the stop rule from phase 1.

## Steps

### 1. List the claims

- Extract every falsifiable claim from the fetched quotes: one claim per line, in the claim's own words, with the source URL and the exact quote attached.
- A claim with no quote attached is not a claim — it is a gap. Move it to the unverified list with the reason "no source text".
- Cap the list at 25 claims. A run that produces more claims than that is a deep-research question wearing this skill's clothes — say so and stop.

### 2. Apply the verification rule to each claim

- **VERIFIED:** 2 or more independent sources support the claim, each with an exact quote. Sources that copy each other count as one.
- **UNVERIFIED:** 1 source supports the claim, or the quote is a snippet rather than page text. The claim stays out of the findings. A snippet is a lead to a second fetch, never corroboration: one fetched source plus snippets is still UNVERIFIED.
- **KILLED:** a source contradicts the claim, or the quote does not say what the claim says it says. Record the contradicting quote.
- **STALE:** the source's own date is older than the question's time range, or the page shows a newer figure that replaces the claim. Record both dates.

### 2b. Record NOT FOUND sub-questions

When a decisive sub-question has zero fetched sources that answer it after both waves, it is NOT FOUND — a result in its own right, not an empty gap. For each one record:

- **sub_question:** the sub-question as worded in the query plan.
- **searched:** the exact queries run for it (from the fetch return's `zero_result_searches[]` and `searches_run`) and how many results each returned.
- **should_hold_it:** the most authoritative source that ought to hold the answer, named precisely (official page, circular, branch, portal) — with its URL copied verbatim if any result named it, otherwise "no public source found naming it".
- **next_step:** the one concrete action that could settle it — a live-browser open of the named page, a phone call to the named branch/person, or a question to the user — with the exact target (URL, phone number, or question) written out.
- Never fill a NOT FOUND with a nearby fact: a different product's figures, a general rule, or a snippet do not answer it. Those stay in their own lists (verified general claim, killed claim, lead).

### 3. Upgrade citations to primary sources

- Where a blog, aggregator, or encyclopedia page is the only support, check whether the fetched sources include the primary source behind it (official announcement, original data, original document).
- If the primary source is among the fetched sources, re-attach the claim to it. If it is not, the claim stays UNVERIFIED — never upgrade a citation to a source that was never fetched.

### 4. Adjudicate conflicts

- When two sources disagree, report both sides with their quotes, dates, and source types. Name the more credible side and give one reason: primary over secondary, newer over older, original data over a report about the data.
- Never paper over a conflict with confident prose. A conflict with no primary source to settle it ends as UNVERIFIED on both sides.

### 5. Apply the live-state rule

- A price, availability, schedule, or account state is VERIFIED only when the live source was checked for it in this run. A search snippet never verifies a live fact.
- Every live fact carries the date and time it was checked. A live fact without a check date is UNVERIFIED.

## Return contract

Return exactly this, nothing else:

- **verified[]:** each with `claim`, `sources` (2 or more URLs), `quotes` (one exact quote per source).
- **unverified[]:** each with `claim`, `reason` (one source only, no source text, conflict unsettled, or live fact unchecked).
- **killed[]:** each with `claim`, `contradicting_quote`, `contradicting_source`.
- **stale[]:** each with `claim`, `old_date`, `new_date_or_figure`.
- **not_found[]:** each with `sub_question`, `searched`, `should_hold_it`, `next_step` (empty when every decisive sub-question was answered).
- **run_label:** `verified` when every decisive claim is VERIFIED, otherwise `quick check`. Any decisive sub-question NOT FOUND forces `quick check`.
- **claims_checked:** total count, with the count in each list.

## Rules

- Default to refute: a claim is UNVERIFIED until 2 independent sources prove it.
- Never invent a source, a quote, or a date. A quote must match the fetched text character for character.
- Never promote an UNVERIFIED claim into the findings because the answer would read better with it.
- Never fetch a new source in this phase. A missing source is a gap, not a reason to reopen fetching.
