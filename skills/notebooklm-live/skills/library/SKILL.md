---
name: notebooklm-live-library
description: "Phase 1 of notebooklm-live — register, list, search, activate, update, remove, and count live NotebookLM notebooks in the local library.json registry. Use when a notebook URL is shared, a notebook must be found by topic, or the active notebook must change. Pure local JSON work: no browser, no Google session, no live access."
---

# Library (NotebookLM Live, Phase 1)

Own the notebook registry. This phase never touches a browser or a Google account. It reads and writes one file: `~/workspace/notebooklm-live/library.json`.

## Inputs

- The task context from the coordinator: a notebook URL, a name, a description, topics, tags, a search query, or a notebook id.
- The existing `library.json` if it exists; otherwise start from the empty schema below.

## Library schema

```json
{
  "version": "1.0.0",
  "active_notebook_id": null,
  "notebooks": [
    {
      "id": "hsc-chemistry",
      "url": "https://notebooklm.google.com/notebook/<uuid>",
      "name": "HSC Chemistry",
      "description": "Chemistry 1st and 2nd Paper notes and past questions",
      "topics": ["chemistry", "hsc"],
      "tags": ["exam", "bengali"],
      "source_count": null,
      "added_at": "2026-11-16T06:00:00Z",
      "last_used": "2026-11-16T06:00:00Z",
      "use_count": 0
    }
  ],
  "last_modified": "2026-11-16T06:00:00Z"
}
```

## Steps

1. **Validate the URL first.** A notebook URL must match `^https://notebooklm\.google\.com/notebook/[A-Za-z0-9_-]+` exactly. Any other URL is rejected with the message: "That is not a NotebookLM notebook URL. Expected `https://notebooklm.google.com/notebook/<id>`." Never accept a shortened link, a search URL, or a Drive link as a notebook URL.
2. **Load the library.** Read `library.json`. If the file is missing or unparseable, rebuild it from the empty schema above and record that the rebuild happened in the return.
3. **Add.** `id` is a slug of the name (`hsc-chemistry`), lowercased, non-alphanumeric runs replaced by one hyphen, cut to 40 characters; append `-1`, `-2` until unique. `topics` is required and must hold at least one topic — refuse an add with no topics and ask the user for one. If the URL is already registered, update that entry instead of adding a duplicate. The first notebook added becomes the active notebook.
4. **List.** Return `active_notebook_id`, `count`, and every notebook entry in full.
5. **Get.** Return one notebook by id, plus whether it is the active one. Unknown id returns `{"error": "Notebook not found: <id>"}`.
6. **Activate.** Set `active_notebook_id` to the given id and stamp `last_used`. Unknown id returns an error; never silently keep the old active notebook.
7. **Search.** Match the query, lowercased, against name + description + topics + tags. Return `query`, `count`, and the matching entries.
8. **Update.** Change name, description, topics, tags, or URL (re-validated by step 1). Never change an id.
9. **Remove.** Delete the entry by id. If it was the active notebook, the first remaining notebook becomes active; if none remain, `active_notebook_id` becomes null. Removal from the library never deletes anything in the live NotebookLM account — say that in the return.
10. **Stats.** Return `total_notebooks`, `active_notebook_id`, `active_notebook_name`, `most_used_notebook_id`, and `total_queries` (the sum of `use_count`).
11. **Save and stamp.** Every mutation writes `library.json` with a fresh `last_modified` timestamp.

## Budgets

- No live calls, no retries, no approval needed: this phase touches only the local file.
- One write per mutation. Never rewrite the file when nothing changed.

## Return contract

Return to the coordinator:

- `status:` `success` or `error`.
- `operation:` add, list, get, activate, search, update, remove, or stats.
- `notebook:` the affected entry (for add/get/activate/update), or `notebooks:` the list (for list/search).
- `active_notebook_id:` the active id after the operation.
- `error:` the exact message when the operation failed.
- `rebuilt:` `true` only when step 2 rebuilt a missing or corrupt library.

## Rules that never bend

- Never invent a notebook id, URL, or topic. An id comes from the name slug; a URL comes from the user or from an earlier registered entry.
- Never store a password, token, cookie, or browser profile in the library or anywhere else.
- Never treat a Drive link, a Docs link, or a YouTube link as a notebook URL.
- Never delete a live notebook. This phase only edits the local registry.
