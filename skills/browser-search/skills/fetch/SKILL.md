---
name: browser-search-fetch
description: "Use after the query phase of a browser-search run: run the planned browser.search calls, dedupe the results, and read the best sources in full with browser.open, within the fixed budgets. Do NOT use to plan queries — that is the query phase — or to judge whether a claim is true, which is the verify phase."
---

# Fetch (Browser Search, Phase 2)

Your job: execute the query plan and bring back sources read in full. You draw no conclusions and verify no claims — you return evidence.

## What you receive

The query plan from phase 1: `queries[]` with `query`, `lang`, `vertical`, `time_range`, plus the stop rule and the out-of-scope list. All queries serve ONE decisive sub-question — the budgets below belong to this run alone, never shared across sub-questions.

## Steps

### 1. Run wave 1 — the planned queries

- Run `browser.search` once per planned query, in plan order, with the `lang`, vertical, and time range the plan sets.
- Maximum 6 `browser.search` calls in the whole run. Count every call, including retries.
- Record every call: the query as sent, the number of results returned, and the top result titles with their URLs copied verbatim.

### 2. Dedupe the results

- Normalise every result URL (strip tracking parameters, trailing slashes, and fragments) and drop duplicates.
- Sources that copy each other count as one: if two results quote the same press release or the same official page, keep the primary source and drop the copy.
- Rank the surviving results: primary sources first (official site, original announcement, original data), then reputable reporting, then blogs and aggregators last.

### 3. Read the best sources in full

- Open the top-ranked sources with `browser.open`, in rank order, until the stop rule is met or the budget is spent.
- Maximum 8 `browser.open` fetches in the whole run. Count every fetch, including retries.
- Read each page in full — never trust a snippet. If a page is long, continue reading with `line_start` until the relevant section is read.
- Copy every URL verbatim from a tool result. Never guess a URL, shorten one, or build one from a domain name.
- Record for each fetch: URL, title, publication or update date shown on the page, and the exact text that answers the question (quote it, with the line it came from where the tool shows one).

### 4. Handle failures without hiding them

- A fetch that fails or returns a blocked page: wait 60 seconds, retry once. A second failure ends that source — record it as unfetched, with the error the tool returned, and move on.
- A search that returns 0 results: record the query and the 0, then run the plan's fallback (retry with `lang: en` when the first language was not English). That retry counts toward the 6-call budget.
- Never substitute a different source silently. If the planned source is unreachable, the replacement source is named in your return.

### 5. Decide whether wave 2 is needed

- Wave 2 runs only when wave 1 leaves a named gap: the stop rule is unmet and a specific missing fact is named.
- Wave 2 is one refinement round: at most 2 new queries, each aimed at the named gap. It counts toward the same 6-search and 8-fetch budgets.
- No wave 3. If the gap survives wave 2, report it as unanswered.

## Return contract

Return exactly this, nothing else:

- **searches_run:** each with `query`, `lang`, `vertical`, `time_range`, `results_count`.
- **sources[]:** each with `url`, `title`, `date_shown`, `rank`, `quotes` (exact text that answers the question), `fetched` (yes or no).
- **unfetched[]:** each with `url`, `error`, `retries` (0 or 1).
- **deduped_away:** the URLs dropped as duplicates or copies, with the source kept instead.
- **gap:** the named gap that remains after both waves (or "none").
- **zero_result_searches[]:** every query that returned 0 useful results, with the query text as sent — the verify phase needs this list to record a NOT FOUND honestly instead of guessing how hard the question was searched.
- **budget_used:** searches run out of 6, fetches run out of 8.

## Rules

- Snippets are leads, not evidence. A source counts as read only after `browser.open` returned its text.
- Never open a login page, a checkout page, or a form to get the answer. If the answer sits behind one, record the source as unfetched and name the barrier.
- Never run searches in rapid parallel bursts. Run them in plan order, one at a time.
- Never exceed the budgets. When the budget is spent, stop and report the gap.
