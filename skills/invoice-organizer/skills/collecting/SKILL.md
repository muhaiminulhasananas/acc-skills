---
name: invoice-collecting
description: Phase 1 of invoice-organizer — find every invoice and receipt file in the source folder(s) and report what is there. Read-only; never move, rename or delete anything.
---

# Collecting (Invoice Organizer, Phase 1)

Find every invoice and receipt file. This phase is READ-ONLY — nothing is moved, renamed or deleted.

## Inputs

- The source folder path(s) the user named (a workspace path, or a Google Drive folder).
- Nothing else. If no source was named, ask for it before doing anything.

## Steps

1. **List the files.**
   - Local folder: `find <path> -type f \( -name "*.pdf" -o -name "*.jpg" -o -name "*.jpeg" -o -name "*.png" -o -name "*.webp" -o -name "*.docx" -o -name "*.xlsx" \) -print`.
   - Google Drive folder: use the Drive connector — `drive files list` with `'<folder_id>' in parents and trashed=false`, following page tokens. Never use `drive files export` on a Google-native file; invoices in Drive are normally stored PDFs, downloadable with `files get --params '{"fileId":"<id>","alt":"media"}'`.
2. **Record each file:** path (or Drive file ID), filename, type, size, modified time.
3. **Count by type** (PDFs, images, other), note the total size, and note the date range visible in filenames, if any.
4. **Flag name duplicates** (e.g. `invoice.pdf`, `invoice(1).pdf`) — do not resolve them here; the classifying phase handles them.
5. **Flag likely split-invoice parts** — several files that look like pieces of one invoice: filenames with `part1/part2`, `page1/page2`, `1of2`, or near-identical names from the same vendor and date. Group them and hand the groups to the extracting phase; do not merge anything here.
6. **Report back to the coordinator** with: total file count, counts by type, total size, the full file list, the split-part groups, and anything that looks like it is NOT an invoice (bank statements, contracts) so the user can confirm whether to include it.

## Rules

- Read-only. No moving, renaming, copying or deleting.
- Work only inside `~/workspace/` and the paths the user named.
- If a folder holds no invoice-like files, say so plainly and stop — do not guess at other folders.
