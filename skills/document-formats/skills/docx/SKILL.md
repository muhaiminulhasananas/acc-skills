---
name: document-formats-docx
description: Phase 1 of document-formats — advanced Word work: create and edit .docx/.dotx with precise formatting, tables and TOC, tracked changes (redlining), comments, and find-and-replace across fragmented runs. Simple reads and fresh documents route to the built-in documents skill instead.
---

# DOCX (Document Formats, Phase 1)

A `.docx` is a ZIP archive of XML files. `python-docx` (installed) is the primary tool; raw XML edits are for what it cannot do.

## Inputs

- The file path (`.docx` or `.dotx`), and the task: create, edit, redline, comment, or find-and-replace.
- Never overwrite the input in place — write to a new file and keep the original.

## Steps

1. **Read first.** `python-docx`: paragraphs, tables, styles, headers/footers. For a quick text-only look, extract text — but never plan an edit from extracted text alone; open the structure.
2. **Create with python-docx.** Styles first: set every heading level you use (font, size, bold, spacing `before`/`after`, `keepNext`) — the built-in styles set none of them. Page size defaults to A4; set US Letter explicitly when the user wants it. Tables need column widths on the table AND on every cell (same units). Never insert a literal `•` — use a real bullet list. Never use `\n` for a line break — use separate paragraphs or a run break.
3. **Edit an existing file — merge runs first.** Word splits visible text across many `<w:r>` runs (revision ids, spell-check markers), so a phrase you can see often does not exist as one string in the XML. Before any find-and-replace, coalesce adjacent identically-formatted runs in `word/document.xml` (unzip → edit → re-zip from inside the directory, `zip -XrD`). Edit the XML in place — do NOT reformat or pretty-print it. Strip symlink entries from untrusted files first.
4. **Tracked changes (redlining).** Wrap edited runs in `<w:ins>` / `<w:del>` with `w:id`, `w:author`, `w:date`. Inside `<w:del>` the text element is `<w:delText>`, not `<w:t>`. Deleting a paragraph means a `<w:del>` around every run plus a deleted paragraph mark (`<w:pPr><w:rPr><w:del …/></w:rPr></w:pPr>`, the `<w:del/>` first — order is schema-enforced). After editing, check every change is actually tracked: an untracked edit is invisible in the accepted view and easy to miss. To produce a clean copy with all changes accepted, apply the accept pass — and check paragraph deletions in the XML, because accept tools can leave an emptied paragraph behind as a stray empty bullet.
5. **Comments.** Comments need six cross-linked parts (`comments.xml`, `commentsExtended.xml`, `commentsIds.xml`, `commentsExtensible.xml`, relationships, content-type overrides). Build them with `zipfile` + `lxml` following the OOXML structure, auto-assigning comment IDs, then place the `<w:commentRangeStart>` / `<w:commentRangeEnd>` / `<w:commentReference>` markers in `word/document.xml` anchoring the comment to its text — until those markers exist, the comment exists but is not visible.
6. **Legacy files.** Convert `.doc` to `.docx` with LibreOffice first (`soffice --headless --convert-to docx file.doc`).

## Verify (required)

```bash
soffice --headless --convert-to pdf out.docx   # render
pdftoppm -jpeg -r 100 out.pdf page             # then read the page images
```

Read the rendered pages — never trust extracted text to prove layout, tables, or headings. Check: no overflow, tables aligned, TOC lists the headings that exist, tracked changes and comments visible where they belong.

## Rules

- Match the existing file's styles and conventions exactly — they override every guideline here.
- A table is never a horizontal rule — use a paragraph bottom border.
- Dot-leaders and right-aligned text on the same line use a right-aligned positional tab with a dot leader, never literal `.` or space padding.
- Keep an editable source: the `.docx` itself is the source; never deliver only the rendered PDF when the user asked for a Word file.

## Return contract

Return to the coordinator, in a few lines:

- `done:` output file path and what changed (edits / redlines / comments added).
- `verification:` rendered pages read — or what could not be checked.
- `original kept:` input path, untouched.
