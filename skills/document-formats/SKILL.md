---
name: document-formats
description: "Advanced Word (.docx), Excel (.xlsx), PowerPoint (.pptx) and PDF work — tracked changes, comments, formulas, charts, data validation, slide templates and layouts, PDF form filling and table extraction. The format-specific depth the built-in documents skill does not specialize in. Use when a .docx/.xlsx/.pptx/.pdf file itself needs format features, or whenever a Word document, spreadsheet, presentation or PDF form is the deliverable. Do NOT use for a simple read or a fresh document from scratch — that routes to the built-in documents skill."
---

# Document Formats (Muse)

One skill, four formats. The built-in **documents** skill owns simple reads and fresh files built with the artifact tools. This skill owns the format itself: the features that live inside a `.docx`, `.xlsx`, `.pptx` or `.pdf` and break if you rebuild the file from scratch — tracked changes, comments, live formulas, charts, slide layouts, fillable form fields.

## Route first, then dispatch

1. **Decide the format** from the file extension or the deliverable the user named. One format → one sub-skill. A task spanning formats (e.g. extract a PDF table into an .xlsx) chains them in order: pdf → xlsx.
2. **Simple or advanced?** A plain read, a fresh document, or a quick edit with no format features → built-in **documents** skill, not this one. Anything in the sub-skills' scope below → dispatch that sub-skill.
3. **Dispatch one `subagent.spawn` per format**, brief = the sub-skill file path + the full task + the file path. A subagent's "done" report is never evidence on its own — verify the output file on disk before delivering it.

## Sub-skills — one per format

| Format | Sub-skill | Owns |
|---|---|---|
| .docx | `skills/docx/SKILL.md` | Create/edit with precise formatting, tables, TOC, tracked changes (redlining), comments, find-and-replace across fragmented runs |
| .xlsx | `skills/xlsx/SKILL.md` | Formulas (never hardcoded results), charts, data validation, financial-model conventions, recalculation with zero errors |
| .pptx | `skills/pptx/SKILL.md` | Read/edit existing decks and .potx templates, layouts, speaker notes, slide add/delete/reorder, theme and design rules, visual QA |
| .pdf | `skills/pdf/SKILL.md` | Text/table extraction, merge/split/rotate, fillable-form filling, non-fillable overlay, watermark, password, OCR (needs install) |

## Environment — check once, then work

Run this before the first format task; the sub-skills repeat only the check they need:

```bash
python3 -c "import docx, openpyxl, pandas; print('docx/xlsx ready')"
python3 -c "import pptx" 2>/dev/null || pip install python-pptx
python3 -c "import pypdf, pdfplumber" 2>/dev/null || pip install pypdf pdfplumber
which soffice pdftoppm   # LibreOffice + Poppler: conversion and visual QA
```

- **Already installed here:** `python-docx`, `openpyxl`, `pandas`, LibreOffice (`soffice`), `pdftoppm`, node/npm. Never reinstall these.
- **Install on first use only:** `python-pptx`, `pypdf`, `pdfplumber` — pip install once, then they stay. If an install fails, say so and do the work another way (LibreOffice conversion, artifact tools) instead of pretending it worked.
- **Not installed, and not assumed:** `pandoc`, `markitdown`, `pytesseract`/tesseract, `qpdf`, `pdftk`. A sub-skill that needs one says so and checks first.

## Rules that never bend

- **Never rebuild a file the user asked you to edit.** Editing keeps the original's comments, tracked changes, formulas and layouts; rebuilding from scratch silently drops them. If a rebuild is unavoidable, say what will be lost first.
- **Never overwrite the input in place.** Write to a new file (`-edited`, `-filled`, `-v2`) and keep the original untouched until the user confirms.
- **Verify the output the way the user will see it.** Office files: convert with LibreOffice to PDF and render pages as images (`pdftoppm`), then read the images — text extraction alone never proves the layout. Spreadsheets: recalculate and report zero formula errors. Decks: inspect every slide image.
- **Numbers come from formulas, never from hand-computed values** in a spreadsheet. A formula cell with a typed-in total is a silent lie the moment an input changes.
- **A failed extraction does not mean the source lacks the information.** Say which parts could not be read, and what would read them.

## Return contract

Return to the coordinator, in a few lines:

- `done:` the output file path(s) and what changed in each.
- `format work:` which sub-skill ran and which format feature it used (tracked changes, formulas, template layout, form fields…).
- `verification:` how the output was checked (rendered pages read / recalc clean / slides inspected) — or what could not be checked.
- `original kept:` the input file was not overwritten — yes, with its path.
