# Retrieval and Weekly Review — Notion Knowledge Capture

## Search-first retrieval

the user asks "what did we save about X?" — the answer comes from Notion, never from memory.

### Search order

1. `notion-search` with the most distinctive phrase (a name, a number, a Bengali term). `page_size: 10`.
2. `notion-memory-search` with the same phrase, in parallel — saved memories sometimes hold what the page does not.
3. If the first search is too broad, narrow with a second phrase (collection + topic). Budget: ≤ 3 searches per question.

### Answering

- `notion-fetch` the best hit and read it in full.
- Summarise it, quote the decisive lines, give title + link.
- If two pages disagree, give both with dates and say which is current.
- If nothing is found after 3 searches: "nothing saved in Notion about X" — never invent an answer from chat memory and present it as a Notion find.
- If the page is older than 90 days and the topic moves fast (competitor news, prices, launch plans): flag "saved <date> — may be out of date".

### Retrieval queries that work well

- Distinctive phrases beat generic ones: `"example-port-city month 11"` beats `"rollout"`.
- Bengali terms for HSC material: search in Bengali script, e.g. `"পর্যায়বৃত্ত ধর্ম"`.
- Collection + topic: `"ShopExample competitor"`, `"HSC Chemistry organic"`, `"skill router"`.

## Weekly review checklist

Run once a week, ≤ 30 minutes total. Caps: ≤ 5 inbox items, ≤ 5 stale pages, ≤ 5 orphans.

### 1. Inbox triage

- [ ] Find the Inbox page (`notion-search` "Inbox", then `notion-fetch`).
- [ ] List `Unprocessed` items, oldest first.
- [ ] For each (max 5): classify → structure → write (Phases 2–4 in miniature).
- [ ] Mark filed items `Processed`. Items that cannot be classified stay, with a note why.
- [ ] After 5, stop and report; ask whether to continue.

### 2. Stale pages

- [ ] Query each collection database for `Last Reviewed` older than 90 days (`notion-query-data-sources`; fallback `notion-list-recent-pages`).
- [ ] For each (max 5):
  - Still true → set `Last Reviewed` to today.
  - Out of date → add a dated "Update <date>" section; change Status if needed.
  - No longer relevant → Status `Deprecated`. Never delete.
- [ ] Never silently rewrite old text; add dated updates only.

### 3. Orphans

- [ ] For recently created pages, check `notion-list-page-backlinks`.
- [ ] A page with no backlinks and no hub link is an orphan: add it to the collection hub page (max 5 per review).

### 4. Report

```markdown
## Weekly Notion review — <date>
- Inbox triaged: <N> processed, <N> left (reasons)
- Stale pages refreshed: <N> — <titles + what changed>
- Orphans linked: <N> — <titles>
- Still open: <items needing the user's decision>
- Next review: <date>
```
