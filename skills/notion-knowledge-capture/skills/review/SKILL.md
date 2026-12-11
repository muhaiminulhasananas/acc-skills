---
name: review
description: "Weekly review and search-first retrieval for the Notion knowledge base: triage the inbox, refresh stale pages, link orphans, and answer 'what did we save about X?' from what Notion actually holds. Use as Phase 5 of notion-knowledge-capture, for the weekly review, or whenever the user asks to find something saved in Notion."
---

# Review — Phase 5: Weekly Review and Search-First Retrieval

A knowledge base that is never re-read rots: inbox items pile up, decisions go stale, pages lose their links. This phase keeps it alive — and it is also the only correct way to answer "what did we save about X?".

## Part A — Retrieval (any time the user asks what was saved)

### 1. Search, don't recall

Never answer from memory when Notion can be searched. Run `notion-search` with the distinctive phrase first, then `notion-memory-search` in parallel:

```text
/opt/hatch/bin/notion-cli call-tool --name notion-search --arguments-json '{"query": "<phrase>", "page_size": 10}'
/opt/hatch/bin/notion-cli call-tool --name notion-memory-search --arguments-json '{"query": "<phrase>"}'
```

Budgets: ≤ 3 searches per question. If nothing is found after 3, say "nothing saved in Notion about X" — never invent an answer from chat memory and present it as a Notion find. Before the first `notion-memory-search` or `notion-query-data-sources` call in a session, run `describe-tool --name <tool>` and read its input schema — their argument shapes were not verified live, unlike `notion-search` and `notion-create-pages`.

### 2. Fetch the best match and answer from it

`notion-fetch` the top result, read it in full, and answer from the page: summarise it, quote the decisive lines, and give the title + link. If two pages disagree (e.g. an old decision and its superseding one), say both, with dates, and say which is current.

### 3. If the page is stale, say so

Check `Last Reviewed` / last-edited date in the fetch result. If the page is older than 90 days and the topic moves fast (competitor news, prices, launch plans), flag it: "saved <date> — may be out of date". Never present a stale page as current.

## Part B — Weekly review (once a week, ≤ 30 minutes)

### 1. Triage the inbox (≤ 5 items per batch)

List the inbox (`notion-search` for "Inbox", then `notion-fetch`). For each `Unprocessed` item, oldest first:

- Run it through Phases 2–4 (classify → structure → write) in miniature.
- Mark it `Processed` once filed. If it cannot be classified, leave it with a note saying why — never force it into the wrong collection.
- After 5 items, stop, report, and ask whether to continue.

### 2. Refresh stale pages

Query the three collections for pages with `Last Reviewed` older than 90 days (`notion-query-data-sources` on each database, or `notion-list-recent-pages` as a fallback). For each stale page:

- **Still true:** update `Last Reviewed` to today. No content change.
- **Out of date:** add a dated "Update <date>" section with the new facts; change Status if needed (e.g. decision → `Superseded`). Never silently rewrite the old text.
- **No longer relevant:** set Status to `Deprecated`, keep the page — history is useful.
- Cap: ≤ 5 stale pages per review. The rest go on next week's list.

### 3. Link orphans

For each collection, check `notion-list-page-backlinks` on recently created pages. A page with no backlinks and no hub link is an orphan: add it to the collection hub page. Cap: ≤ 5 orphans per review.

### 4. Report the review

```markdown
## Weekly Notion review — <date>
- Inbox triaged: <N> processed, <N> left (reasons)
- Stale pages refreshed: <N> — <titles + what changed>
- Orphans linked: <N> — <titles>
- Still open: <items needing the user's decision>
- Next review: <date>
```

## Budgets and stop conditions

- Whole review ≤ 30 minutes of work. Hit the cap → report and stop.
- ≤ 5 inbox items, ≤ 5 stale pages, ≤ 5 orphans per review.
- Never delete anything in a review. Deprecate, don't delete.
- Never rewrite a page's history. Add dated updates only.

## Rules that never bend

- Retrieval answers come from a fetched page, never from memory.
- "Nothing found" is a valid, honest answer.
- Stale is flagged, not hidden.
- Bengali for HSC material, the user's language otherwise.
