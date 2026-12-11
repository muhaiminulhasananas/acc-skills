---
name: batch-notes
description: Turn structured data or a web page into notes — one note per row from CSV/JSON, or a clean note from a page — with a dry run and sample checks before writing. Use whenever the user asks to turn a table, spreadsheet, CSV or JSON into notes, generate many notes at once, or turn a web page into a note. Do NOT use for a single hand-written note (use note-writing) or for a document deliverable (build an artifact).
---

# Batch Notes (Obsidian)

Many notes, same shape, no hand-copying. Two pipelines: data → notes, and web page → note.

## 1. Data → notes (the Knap replacement)

The original uses the Knap CLI. Here, a short script does the same — template + data, one file per row:

- **Template first.** Agree the shape with the user: frontmatter (`title`, `date`, `tags`) + headings. One template, every note the same.
- **Script it.** Write a small python script with `muse.exec` that reads the CSV/JSON and writes one `.md` file per row under `~/workspace/notes/<topic>/`, each with frontmatter. File names from a `safe_name` version of the title (letters, numbers, `-`, `_` only — no slashes, no directories in the name).
- **Dry run first.** List the output paths that would be created before writing anything. Existing files are never overwritten without the user's explicit yes; duplicate output names are an error, not a silent overwrite.
- **Verify samples.** Read back two rendered notes to confirm the template filled correctly before reporting it done. Report the count, the folder, and the two samples checked.

## 2. Web page → note (the Defuddle replacement)

The original uses the Defuddle CLI to strip a page to clean Markdown. Here, `browser.open` does the same:

1. Open the page with `browser.open` and read it.
2. Write the note: title, date, source URL at the top, the key points in your own words, exact quotes kept apart from your summary.
3. Link it from the topic's index note (see linking-graph).
4. Never claim the extraction worked if the page could not be fetched — say what failed.

## 3. Keep the set consistent

- Every generated note gets the same frontmatter keys so a Bases view or index note can read the set.
- Link the set from one index note for the topic.
- If a row is bad (missing title, bad date), skip it and list it in the report — never invent a missing date, title or value.

## Return contract

Return: how many notes were created, the folder, the two samples verified, and any rows skipped (with reasons). If the dry run found conflicts, stop and show them — don't write over existing notes.
