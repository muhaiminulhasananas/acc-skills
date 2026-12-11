---
name: notebooklm-live-sources
description: "Phase 3 of notebooklm-live — list, add, delete, and sync the sources inside a live NotebookLM notebook, with SHA-256 hash dedupe, dry-run plans first, and explicit approval before any deletion. Use when the user wants to see a notebook's sources, add files, text or a URL as a source, remove a source, or sync a local folder into a notebook. Live changes run only in his own signed-in browser session."
---

# Sources (NotebookLM Live, Phase 3)

Keep a live notebook's sources exactly as the user wants them — and prove the plan before changing anything.

## Inputs

- The task context: the operation (list-sources, add-source, delete-source, sync-sources), the notebook id or URL from the library phase, and the source inputs (text, URL, file paths, directory, or manifest).
- `~/workspace/notebooklm-live/sources-state.json`: `{ "notebooks": { "<notebook-url>": { "sources": { "<title>": { "hash", "size_bytes", "mtime_epoch", "source_path", "updated_at" } } } } }`.
- The run directory for the dry-run plan file.

## How a live source change is made

As in the live-query phase: live work happens only through the main agent's browser task in the user's own signed-in browser session. This phase computes the plan from local files and hashes, hands the main agent a precise change-plan, and records the outcome. If the browser task reports a login wall or NotebookLM failing to load, stop with `{"error": "Live NotebookLM is not reachable in your browser session."}`.

## Operations

### List sources

Open the notebook, open the source panel, read every source row: title, type (icon text), and source id where shown. Return `status`, `notebook_url`, `notebook_id`, `count`, and `sources` (one object per source). No approval needed — listing reads only.

### Add source — exactly one source type per call

- `--text`: pasted text as a "Copied text" source.
- `--url`: one website or YouTube URL.
- `--file`: one or more local file paths. `--dir`: a directory, `--recursive` to include nested files.
- Filters, applied in this order: `--include-ext` (e.g. `md,txt,pdf`), `--exclude` glob patterns (repeatable, e.g. `*.tmp`), `--max-size` (e.g. `10MB`), `--modified-since` (ISO date or `7d`, `24h`, `90m`). Every filtered-out file is listed in the return with its reason.
- **Hash dedupe (on by default):** SHA-256 each file. A file whose title is already a source in the notebook and whose hash matches the stored hash is skipped as `unchanged` and never re-uploaded.
- **Unique titles:** two files with the same filename are refused with the full paths listed — the user renames one first.
- **Dry-run first:** with `--dry-run`, return the candidate list and filtered-out list and change nothing.

### Delete source

- Match by exact title, or by substring with `--contains`.
- More than one match without `--all-matches` is an error: list the matches and ask the user to be specific or pass `--all-matches`.
- **Hard limit: 40 deletions per run.** A request matching more than 40 sources stops with an error naming the count.
- `--dry-run` returns the matched titles and changes nothing. A real delete always follows a shown dry-run plan plus the user's explicit approval.
- After deletion, remove the deleted titles from `sources-state.json`.

### Sync sources — desired state from a local folder

1. Collect local files with the same filters as add-source, from `--file`, `--dir`, and/or a `--manifest` (JSON list, `{"files": [...]}`, or one path per line).
2. Compare against the live source list and the stored hashes to build the plan: `to_add` (title not in the notebook), `to_update` (title present, hash changed — or `--force-update`), `to_delete` (title in the notebook, missing locally — only when `--delete-missing` is set), `unchanged`.
3. **Show the plan first, always.** With `--dry-run` (the default for the first presentation), return the plan and stop. The real sync runs only after the user approves that exact plan.
4. After a successful sync, update the stored hashes for every added/updated title and drop deleted titles from `sources-state.json`.

## Budgets

| Limit | Value |
|---|---|
| Deletions per run | 40 |
| Wait for an added source to appear | 120 seconds |
| Wait for a deleted source to disappear | 35 seconds |
| Retries on a transient failure | 2, sleeping at most 5 seconds between attempts |
| Retries on a rate-limit message | 0 |

## Return contract

Return to the coordinator:

- `status:` `success`, `dry-run`, or `error`.
- `operation:` `list-sources`, `add-source`, `delete-source`, or `sync-sources`.
- `notebook_url:` and `notebook_id:`.
- For list: `count:` and `sources:`.
- For add: `before_count:`, `after_count:`, `added_sources:`, `skipped_unchanged:`, `filtered_out:`.
- For delete: `removed_sources:`, `remaining_count:` (or `matched_titles:` on dry-run).
- For sync: `plan:` (`to_add`, `to_update`, `to_delete`, `unchanged`), `filtered_out:`, `uploaded_titles:`, `removed_titles:`, `before_count:`, `after_count:`.
- `error:` the exact message when the operation failed.

## Rules that never bend

- Never delete a source without a dry-run plan shown first and the user's explicit approval for that plan.
- Never enable `--delete-missing` unless the user names it. Sync without it only adds and updates.
- Never upload a file the user did not name. A directory sync uploads only files passing the stated filters, and the plan lists every one of them first.
- Never upload a file to any service other than the live NotebookLM notebook the user named.
- Never store a session, cookie, password, or token. Live changes run in the user's own signed-in browser session.
- A rate-limit message ends the run at once. No retry, no workaround.
