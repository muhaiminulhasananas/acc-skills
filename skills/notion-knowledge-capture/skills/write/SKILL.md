---
name: write
description: "Write structured Notion drafts to the workspace: fetch the database schema first, create or update the page, link it from hub pages, and verify by fetching it back. Use as Phase 4 of notion-knowledge-capture, after structuring."
---

# Write — Phase 4: Save It, Link It, Prove It

The only phase that touches Notion's write tools. Everything before it was preparation; this phase is where a capture becomes real — and where a silent failure would be worst, so every write is verified.

## Input

- Structured draft(s) from Phase 3: title, body, properties, collection/database.
- Classification: update an existing page, or create new.

## Method

### 1. Confirm the destination (approval gate)

- **Update an existing page, or create in an existing database:** proceed — the user already asked for this capture, and the destination was identified in Phase 2.
- **Create a new database, move a page, or edit a page outside the capture's scope:** stop and ask the user first. Name the database and its properties in the question.
- **New database needed:** build it with `notion-create-database` using the schema in `references/database-schemas.md`, under the collection's parent page. Only after approval.

### 2. Fetch the schema first — always

```text
/opt/hatch/bin/notion-cli call-tool --name notion-fetch --arguments-json '{"id": "<database-url-or-id>"}'
```

The fetch returns each data source with its `collection://<id>` URL and its exact properties. Use that ID as `data_source_id` and those exact property names. Never guess a property name, never put a database ID in `page_id`.

If the tool has not been described this session, run `describe-tool --name notion-create-pages` first and read the whole input schema.

### 3. Create or update

**New row in a database:**

```text
/opt/hatch/bin/notion-cli call-tool --name notion-create-pages --arguments-json '{
  "parent": {"data_source_id": "<collection://id from the fetch>"},
  "pages": [{"properties": {"<Title property>": "<title>", "Status": "Final", "Tags": ["..."]}, "content": "<markdown body>"}]
}'
```

- `parent` at the top level, never inside a `pages` entry. Title in properties, never in content.
- `allow_async` defaults to true: if the result is an async task, wait for `notion-get-async-task` to report success before any dependent step.

**New standalone page (no database, destination named):** same call with `"parent": {"page_id": "<id>"}`.

**No destination named:** use `"creation_mode": "draft"` and no parent. Never combine draft mode with a parent.

**Update an existing page:** `notion-update-page` with the page ID — properties first, then content. For a superseded decision, change Status and add a dated section; do not delete the old text.

### 4. Link it so it can be found

- Add the new page's link to its collection hub page (or the relevant index/FAQ-index page) with `notion-update-page`.
- Add relations to the related pages Phase 2 identified (same decision family, prerequisite how-to, related FAQ).
- If the page answers a question the inbox already holds, update the inbox item's Status to `Processed`.

### 5. Verify — fetch it back

```text
/opt/hatch/bin/notion-cli call-tool --name notion-fetch --arguments-json '{"id": "<new-page-url-or-id>"}'
```

Check: title matches, properties set, body present. Only then report it as saved. If the fetch fails or the content is wrong, retry the write once; if it still fails, report the failure with the error — never claim success.

## Budgets and stop conditions

- ≤ 5 pages written per capture. More needs the user's say-so.
- One retry per failed write. A second failure stops the phase with a report, not a loop.
- If the connector returns `not_connected` or 401s repeatedly, stop: run `status`, and if still failing, tell the user to re-authorise Notion — do not keep retrying.

## Return schema

```markdown
## Write result
- Pages written: <N>
  1. <title> — <link> — fetch-back verified: yes/no — new / updated
- Linked from: <hub/index page + link>
- Relations added: <page titles>
- Inbox status: <Processed / still Unprocessed>
- Failures: <none | <page + error + what happens next>>
```

## Rules that never bend

- Fetch schema before writing. No exceptions.
- Verify by fetch-back before reporting saved.
- Never delete a page or a database in this phase. Deletion is never part of a capture.
- No secrets in any page. No outward sharing without approval.
