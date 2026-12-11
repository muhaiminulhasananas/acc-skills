---
name: classify
description: "Classify a Notion capture: search Notion first for an existing page or database, pick the content type (decision / how-to / FAQ / wiki / learning / note), and dedupe so nothing is saved twice. Use as Phase 2 of notion-knowledge-capture, before any structuring or writing."
---

# Classify — Phase 2: Search First, Classify, Dedupe

The most expensive mistake in a knowledge base is the duplicate: two pages saying slightly different things about the same decision. This phase exists to prevent it.

## Input

- The raw capture from Phase 1 (inbox page title + link, or the raw material).
- the user's three collections: ShopExample, HSC Chemistry, Skill Library.

## Method

### 1. Search Notion first (≤ 3 searches)

Run up to 3 `notion-search` calls, in this order:

1. **Exact title / key phrase** from the capture (e.g. `"example-port-city month 11"`, `"periodic properties"`).
2. **Collection name + topic** (e.g. `"ShopExample rollout"`, `"HSC Chemistry periodic"`).
3. **A distinctive name or number** from the capture (a person, a date, a figure).

```text
/opt/hatch/bin/notion-cli call-tool --name notion-search --arguments-json '{"query": "<phrase>", "page_size": 10}'
```

Also run `notion-memory-search` with the same key phrase — saved memories sometimes hold the decision the page does not. (First use in a session: run `describe-tool --name notion-memory-search` first — its argument shape was not verified live.)

### 2. Judge each hit — update or create?

Fetch the best hit (`notion-fetch`) and compare:

| Hit | Action |
|---|---|
| Same topic, same facts | **Update** the existing page (Phase 4). No new page. |
| Same topic, new facts / changed decision | **Update** the existing page: add a dated section, change Status (e.g. decision `Accepted` → `Superseded`), keep the old text — never silently overwrite history. |
| Related but different topic | **Create** new, and link to the related page in Phase 4. |
| No hit | **Create** new in the right collection. |

If two hits look equally relevant, fetch both. If still unclear, ask the user — one question now beats a duplicate forever.

### 3. Classify the content type

| Signals in the material | Type | Destination |
|---|---|---|
| A choice was made between options, with reasons | **Decision** | Decision Log (or ShopExample collection) |
| Numbered steps to do something, with prerequisites | **How-to** | How-To Guide database |
| A question with an answer, likely to be asked again | **FAQ** | FAQ database |
| A concept, definition, or explanation to look up later | **Wiki / concept** | Team Wiki / Documentation database |
| What happened, what went well/wrong, what was learned | **Learning** | Learning database |
| None of the above, but worth keeping | **Note** | Inbox → collection page |

A capture can produce more than one type (a conversation with 3 distinct Q&As → 3 FAQ entries). Cap at 5 pages per capture; more needs the user's say-so.

### 4. Pick the collection and database

- ShopExample material → ShopExample collection. HSC study material → HSC Chemistry collection, **in Bengali**. Skill notes → Skill Library collection.
- If the matching database does not exist, note "database missing: <name>" in the return — Phase 4 creates it only with the user's approval.

## Budgets and stop conditions

- ≤ 3 `notion-search` calls per capture. Still nothing? Report "no existing page found" and proceed to create.
- If a search fails (connector error), retry once, then proceed as "no hit" and say so in the return — never claim a search ran when it didn't.

## Return schema

```markdown
## Classification
- Capture: <inbox title + link>
- Collection: <ShopExample / HSC Chemistry / Skill Library / Inbox>
- Type(s): <decision / how-to / FAQ / wiki / learning / note> (×N if split)
- Existing page: <none | <title + link> — action: update / link>
- Duplicates found: <none | <title + link>>
- Database: <name + link | missing — needs approval to create>
- Split plan: <1 page | N pages: <titles>>
- Uncertain: <anything the classifier could not decide, as a question for the user>
```

## Rules that never bend

- Search first, create second. A capture with no search is an incomplete phase.
- Never create a page that duplicates an existing one.
- Never delete or overwrite history: superseded decisions get a new status and a dated note, the old text stays.
- Bengali for HSC material, the user's language otherwise.
