---
name: notion-knowledge-capture
description: "Capture knowledge into Notion — quick-capture inbox, structured notes, databases, linking, weekly review, and search-first retrieval. Use when saving a conversation, decision, how-to, FAQ, research finding, or study note into Notion; when the user says 'save this', 'note this down', or 'remember this in Notion'; or when finding something already saved in Notion. Do NOT use for a one-off question answerable in chat, or for notes that belong in a local file instead."
---

# Notion Knowledge Capture (Muse)

Turn raw material — a conversation, a research finding, a decision, a study session — into structured, linkable, findable Notion pages. Nothing is saved twice, nothing is saved unverified, and nothing is lost in an unprocessed inbox.

## When to use

- the user says "save this in Notion", "note this down", "remember this", or pastes material to keep.
- A decision, how-to, FAQ answer, learning, or research finding from any other work needs a durable home.
- the user asks "what did we save about X?" or "find my note on Y" — search Notion first, answer from what is actually there.
- Weekly review: triage the inbox, refresh stale pages, link orphans.

## When NOT to use

- A one-off answer that needs no durable record — answer in chat.
- A file the user asked for (PDF, doc, spreadsheet) — build the file, don't force it into Notion.
- Anything the user has not asked to keep. Never capture silently in the background.

## Grounding — Muse's real Notion tools

The Notion connector **is connected** (verified 2026-11-16). All writes go through the CLI:

```text
/opt/hatch/bin/notion-cli status
/opt/hatch/bin/notion-cli list-tools
/opt/hatch/bin/notion-cli describe-tool --name <tool>
/opt/hatch/bin/notion-cli call-tool --name <tool> --arguments-json '<json-object>'
```

Real tool names (verified against the live connector, 2026-11-16):

| Need | Tool |
|---|---|
| Find a page or database | `notion-search` (non-empty query; `page_size`, not `limit`) |
| Search saved memories | `notion-memory-search` |
| Read a page / database schema | `notion-fetch` (URL or ID) |
| Create pages / database rows | `notion-create-pages` |
| Edit a page's properties or content | `notion-update-page` |
| Query database rows | `notion-query-data-sources` |
| Create a database | `notion-create-database` |
| Find what links to a page | `notion-list-page-backlinks` |
| List recent / favourite pages | `notion-list-recent-pages`, `notion-list-favorite-pages` |

Rules from the connector doc and the live `notion-create-pages` schema — never break these:

- **Fetch the database before writing to it.** Take the `collection://<id>` URL as `data_source_id`, use the exact property names from the fetch, and put the title in properties — never in content. Never put a database ID in `page_id`.
- **Parent goes at the top level**: `"parent": {"data_source_id": "<id>"}` for a database row, `"parent": {"page_id": "<id>"}` for a child page. Never put `parent` inside a `pages` entry.
- **No destination named → draft mode.** Use `"creation_mode": "draft"` for a durable private page. Never combine draft mode with a parent, and never move or share a draft without direction.
- **Verify every write.** After creating a page, fetch it back and check its title and properties before telling the user it is saved. If the write was async (`allow_async: true`), wait for `notion-get-async-task` to report success first.
- **Confirm intent before changing pages or databases.** A quick-capture into the inbox is low-risk and needs no confirmation. Creating a new database, editing an existing structured page, or moving pages needs the user's go-ahead on the destination first.
- Never invent a tool, a property name, or a page ID. If a search finds nothing, say so — do not guess a destination.
- **Connection check (first run of the day, or after any auth error):** run `/opt/hatch/bin/notion-cli status`. If it reports `not_connected`, share the connect link from `authorize-url` and wait for the user to finish — never ask for a token, never sign in as him. A 401 triggers an automatic refresh; if calls keep failing with `unauthorized`, run `refresh` or ask him to authorise again.
- **Unverified tool shapes:** the argument shapes of `notion-search` and `notion-create-pages` were verified live (2026-11-16). Before the first use of any other write or query tool in a session (`notion-memory-search`, `notion-query-data-sources`, `notion-create-database`), run `describe-tool --name <tool>` and read its whole input schema — never guess an argument shape.

## The knowledge base — the user's three collections

the user's Notion holds three working collections. Search for them by name before creating anything new; create a collection only if none exists and the user approves.

| Collection | Holds | Default tags |
|---|---|---|
| **ShopExample** | Startup research, decisions, competitor notes, launch plans, SME grant material | `shop-example`, `research`, `decision`, `competitor`, `launch`, `sme-grant` |
| **HSC Chemistry** | Study notes, chapter summaries, solved problems, exam prep — **in Bengali** | `hsc`, `chemistry`, `রসায়ন`, chapter name |
| **Skill Library** | Notes on each custom skill: what it does, when to use it, gaps, rebuild notes | `skill`, skill slug |

If a capture does not fit any collection, put it in the **Inbox** (see Phase 1) and let the weekly review sort it — never invent a fourth collection on the fly.

## Phases — one subagent per phase

Dispatch one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the Notion page exists (fetch it back) before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Capture | `skills/capture/SKILL.md` | Quick-capture into the inbox in under a minute; nothing lost, nothing over-processed |
| 2. Classify | `skills/classify/SKILL.md` | Search-first: find the existing page or database, classify the content type, dedupe before creating |
| 3. Structure | `skills/structure/SKILL.md` | Shape the raw capture into the right template (decision / how-to / FAQ / wiki / learning) |
| 4. Write | `skills/write/SKILL.md` | Fetch schema, create or update the page, link it, verify by fetching it back |
| 5. Review | `skills/review/SKILL.md` | Weekly review: triage the inbox, refresh stale pages, link orphans, search-first retrieval |

**Fast path (single capture, user waiting):** run phases 1–4 in one turn, in order, without spawning — the whole capture should take minutes, not a meeting. Spawn subagents when the capture is large (a full research briefing, a whole chapter of notes) or when phases 2–5 need parallel work.

**Retrieval only (the user asks what was saved):** skip straight to Phase 5's retrieval rules — `notion-search`, then `notion-fetch` the best match, answer from the page, cite its title and link. Never answer from memory when Notion can be searched.

## Budgets — fixed, never exceeded

| Budget | Limit |
|---|---|
| Quick-capture | ≤ 1 minute, ≤ 1 page, no structuring |
| Searches per capture | ≤ 3 `notion-search` calls before asking the user |
| Inbox items triaged per review batch | ≤ 5, then report and stop |
| Pages created per capture | ≤ 5 (one per distinct Q&A / decision); more needs the user's say-so |
| Weekly review | ≤ 30 minutes of work; stale pages older than 90 days flagged, not silently rewritten |

## Rules that never bend

- **Search first, create second.** Every capture starts with `notion-search`. An update to an existing page beats a duplicate new page, every time.
- **Never claim what wasn't verified.** A page is "saved" only after a fetch-back confirms its title and properties. A search result is "found" only if `notion-fetch` returned it.
- **Preserve the source's exact facts.** Commands, numbers, dates, names, and Bengali wording are copied verbatim from the source — never paraphrased into something vaguer, never invented to fill a template slot. A template field with no source material stays empty or says "not stated".
- **Bengali for study material.** HSC Chemistry notes are written in Bengali script (বাংলা), including titles, headings, and tags — exams are in Bengali. ShopExample and skill-library notes stay in the language the user used.
- **No silent capture.** Nothing goes into Notion without the user asking for it, except the weekly review he already approved.
- **No secrets, ever.** No passwords, tokens, PINs, or keys in a Notion page, a skill file, or chat.
- **Approval before outward action.** Notion writes to the user's own workspace are the job; anything that leaves Notion (email, message, post, share) needs explicit approval first.
- **Token discipline.** If a phase hits its budget, stop and report what is done and what is left — never pad, never retry endlessly, never fake a result.

## Return contract

Every capture run returns, in chat:

```markdown
## Captured: <title>
- Collection: <ShopExample / HSC Chemistry / Skill Library / Inbox>
- Type: <decision / how-to / FAQ / wiki / learning / note>
- Page: <title + Notion link> — verified by fetch-back: yes/no
- Destination: <existing page updated | new row in <database> | inbox>
- Duplicates found: <none | <page title + link> — updated instead>
- What was NOT captured: <anything left out, and why>
```

## Worked examples

- **ShopExample decision** — `examples/shop-example-decision.md`: the example-port-city-month-11 / Gazipur-month-20 rollout decision captured as a decision record with alternatives and consequences.
- **HSC Chemistry note (Bengali)** — `examples/hsc-chemistry-note.md`: a periodic-properties note captured in Bengali with a worked problem and a self-test.
- **Skill-library note** — `examples/skill-library-note.md`: a note on this skill itself, filed under the Skill Library collection.

## References

- `references/run-contract.md` — the full deterministic run contract (budgets, gates, schemas).
- `references/database-schemas.md` — the six database schemas (adapted from the original, re-grounded on the real Notion connector) plus the user's three collections.
- `references/templates.md` — page templates for each content type.
- `references/retrieval.md` — search-first retrieval rules and the weekly-review checklist.
