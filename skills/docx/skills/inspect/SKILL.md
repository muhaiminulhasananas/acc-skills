---
name: docx-inspect
description: >-
  Phase 1 of docx — inventory an existing .docx before any edit is planned: paragraph and heading outline, styles in use, tables with shape, headers/footers, tracked changes, comments, images, and section/page setup. Use when a .docx already exists and the task starts from reading it.
---

# Inspect (DOCX, Phase 1)

Inventory the file before planning an edit. Extracted text alone hides the
structure; this phase maps it.

## Inputs

- The `.docx` (or `.dotx`) file path. Read-only: never write to the input.
- The question the inventory must answer (what to edit, what to quote, what
  the outline is).

## Steps

1. **Run the extractor.** `python3 scripts/extract_text.py <file.docx>` dumps
   body paragraphs, tables (including nested tables), headers/footers,
   footnotes, and comments, each labelled with its location. Read that dump
   first.
2. **Outline the headings.** List every paragraph with style `Heading 1/2/3`
   or `Title`, in order, with its level and text. A document with no heading
   styles has no outline — say so; do not invent one from bold text.
3. **List the styles in use.** From `python-docx`, record each distinct
   paragraph style name and its count, plus the `Normal` font name and size.
   Note styles the document references that do not exist in its
   `styles.xml` — those fall back to defaults in Word.
4. **Map the tables.** For each table: index, row × column count, whether it
   has a header row, whether it is nested inside another table or a cell, and
   the first row's text. Record merged cells — python-docx reports a merged
   cell's text in every cell it spans, so count merged spans before quoting
   cell text as data.
5. **Check headers, footers, and sections.** For each section: page size,
   margins, header/footer text, whether the first page or odd/even pages
   differ. A header that exists only in `word/header1.xml` and is never linked
   from a section is dead — say so.
6. **Check tracked changes and comments.** Count `<w:ins>` / `<w:del>` ranges
   and comments in `word/document.xml` and `word/comments.xml`. Report the
   authors and dates. Never accept or reject changes in this phase — that is
   an Edit-phase decision with the user's approval.
7. **Check images and embedded objects.** List each image part, its size in
   bytes, and the paragraph it anchors to. Embedded OLE objects and charts
   are reported as present-but-opaque: python-docx cannot edit their contents.

## Return contract

Return to the coordinator:

- `outline:` the heading list (level + text), or "no heading styles".
- `styles:` distinct paragraph styles with counts; `Normal` font and size.
- `tables:` per table — index, shape, header row yes/no, nested yes/no,
  first-row text.
- `headers_footers:` per section — page size, margins, header/footer text.
- `changes_comments:` counts of insertions, deletions, comments, with authors.
- `images:` count and anchor paragraphs; embedded objects flagged opaque.
- `edit_risks:` anything that makes an edit fragile (fragmented runs, merged
  cells, missing styles, dead headers).
