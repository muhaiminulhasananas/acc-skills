---
name: pptx-pdf
description: "Use when a .pptx/.potx deck or a .pdf file is the deliverable or the input: create, edit and verify .pptx slide decks with python-pptx, and read and verify .pdf files — text and table extraction, page checks, Bengali text — as one standalone skill for presentation and PDF work. Use whenever a .pptx/.potx deck or a .pdf file is the deliverable or the input: building a deck from scratch, editing an existing deck or template, reading a PDF, checking a PDF page by page, or turning PDF content into slides. Do NOT use for .docx or .xlsx work, for fillable PDF forms, or for advanced OOXML template surgery — those route to document-formats."
---

# PPTX + PDF (Muse)

One standalone skill, two jobs: decks (`.pptx`/`.potx`) and PDFs (`.pdf`). It does
both jobs fully, with the same method — build or read, then verify the way the
user will see it. It never rebuilds a file the user asked to edit, never
overwrites an input in place, and never claims what was not run or seen.

## Boundary — read this before routing

| Task | Route |
|---|---|
| Build a new deck, edit a deck, read a deck, read/verify a PDF, merge/split/rotate a PDF | **This skill (pptx-pdf)** |
| `.docx` or `.xlsx` work of any kind | **document-formats** — this skill does not touch Word or Excel |
| Fillable PDF forms, non-fillable form overlay, PDF watermark/encryption | **document-formats** (`skills/pdf`) — the deep form path; this skill reads and verifies PDFs, it does not fill forms |
| Advanced OOXML template surgery (XML-level slide duplication, `<p:sldIdLst>` surgery, `defusedxml` transforms) | **document-formats** (`skills/pptx`) — this skill edits decks with python-pptx and hands off XML-level work |
| A simple read, or a fresh document built with the artifact tools | Built-in **documents** skill — no format features needed |

The boundary runs both ways: document-formats is the four-format deep-format
skill; pptx-pdf is the direct standalone path when the task is only a deck or
only a PDF. If a task starts here and turns out to need a form fill or XML
surgery, hand off to document-formats and say so — do not improvise that work
inside this skill.

## Environment — check once, then work

Verified in this VM on 2026-11-16 (do not re-verify from memory — re-run if
anything below fails):

```bash
python3 -c "import pptx; print('python-pptx', pptx.__version__)"
python3 -c "import pypdf, pdfplumber; print('pypdf', pypdf.__version__, '| pdfplumber ok')"
which soffice pdftoppm   # LibreOffice + Poppler: rendering and visual QA
```

- **Installed here (verified):** `python-pptx` 1.0.2, `pypdf` 7.1.0, `pdfplumber`,
  LibreOffice (`soffice`), Poppler (`pdftotext`, `pdftoppm`, `pdfimages`),
  Node v24 + npm, Noto Sans/Serif Bengali fonts (Bengali renders correctly).
- **Install quirk — read this:** plain `pip install python-pptx` FAILS in this VM
  (PEP 668, externally-managed environment). Install with
  `pip install --break-system-packages python-pptx pypdf pdfplumber`, or inside a
  venv. If an install fails, say so and do the work another way (LibreOffice
  conversion, artifact tools) instead of pretending it worked.
- **Not installed, and not assumed:** `reportlab` (PDF creation from scratch —
  install only if the user wants a generated PDF rather than a deck or an
  edited PDF), `pytesseract`/tesseract (OCR), `qpdf`, `pdftk`, `pandoc`,
  `markitdown`, `pptxgenjs` (Node; `npm install pptxgenjs` only if the
  python-pptx path cannot do the job — python-pptx is the primary builder here,
  not pptxgenjs as in the Anthropic original).

## Route first, then dispatch

1. **Decide the job** from the file extension or the deliverable named:
   new deck → deck-build; existing deck/template → deck-edit; PDF read/verify
   or PDF merge/split/rotate → pdf-read. Every job ends with verify.
2. **Dispatch one `subagent.spawn` per phase**, brief = the sub-skill file path +
   the full task + the file path(s). Phases run in order; verify runs last and
   reads the actual output files, never a subagent's summary of them.
3. **A subagent's "done" report is never evidence on its own** — verify the
   output file on disk before delivering it.

## Phases — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Build deck | `skills/deck-build/SKILL.md` | New deck from scratch with python-pptx: theme, layouts, design rules, speaker notes, native charts |
| 2. Edit deck | `skills/deck-edit/SKILL.md` | Read/edit an existing deck or `.potx` template: text, tables, charts, notes, slide add/delete/reorder, legacy `.ppt` conversion |
| 3. Read PDF | `skills/pdf-read/SKILL.md` | PDF text/table extraction, metadata, page checks, Bengali text, merge/split/rotate, scanned-PDF/OCR path |
| 4. Verify | `skills/verify/SKILL.md` | Content QA, visual QA (every slide/page rendered and read), file QA, Bengali-render check, return contract |

Only the phases the task needs run. A PDF-only task runs pdf-read + verify.
A deck-only task runs deck-build or deck-edit + verify. A PDF-to-deck task
chains pdf-read → deck-build → verify, in that order.

## Scripts (shipped with this skill — Muse-native, written for this skill)

| Script | What it does |
|---|---|
| `scripts/deck_text.py deck.pptx` | Every slide's title, text, tables, chart data, picture alt text and speaker notes as markdown, one block per slide under `<!-- Slide number: N -->` markers. Reads `.potx` too. (python-pptx; no Node, no pptxgenjs.) |
| `scripts/pdf_check.py file.pdf` | Page count, metadata, per-page character counts, Bengali-text detection per page, and a warning when a page has no extractable text (scanned/image page). Exit code 0 = readable, 2 = problem found. |

## Worked examples

**Example 1 — Bengali study deck from a PDF.** Input: `chemistry-ch3.pdf`
(HSC Chemistry, Ch. 3, Bengali) + "make a 6-slide revision deck in Bengali".
Route: pdf-read extracts the text per page and flags which pages carry
Bengali; deck-build makes 6 slides (title, 4 content slides, summary) in
Noto Sans Bengali with speaker notes; verify renders every slide and reads
the images to confirm the conjuncts. Output: `chemistry-ch3-deck.pptx`
(6 slides) + a return naming any page whose Bengali stayed unverified.

**Example 2 — page-by-page PDF check.** Input: `sme-grant-phase2-filled.pdf` +
"check every page before I submit it". Route: pdf-read runs
`pdf_check.py` (page count, per-page text, Bengali detection), then renders
each page with `pdftoppm`; verify reads every image and reports per page —
text present and correct, or the exact page that is blank, cut off, or
unreadable. Output: no new file — a page-by-page verdict list, with the
original untouched.

## Rules that never bend

- **Never rebuild a file the user asked you to edit.** Editing keeps the
  original's layouts, notes and charts; rebuilding from scratch silently drops
  them. If a rebuild is unavoidable, say what will be lost first.
- **Never overwrite the input in place.** Write to a new file (`-edited`,
  `-v2`, `-merged`) and keep the original untouched until the user confirms.
- **Verify the output the way the user will see it.** Decks and PDFs: convert
  with LibreOffice to PDF and render pages as images (`pdftoppm`), then read
  the images — text extraction alone never proves layout, a fill, a merge
  order, or a Bengali rendering.
- **Bengali is a first-class check, not an afterthought.** Study/exam material
  is delivered in Bengali. Extracted Bengali text can misorder or drop
  conjuncts — always confirm Bengali pages/slides on the rendered image, and
  never present extracted Bengali as verified until the image says so.
- **A failed extraction does not mean the source lacks the information.** Say
  which parts could not be read, and what would read them.
- **Numbers come from the file, never from hand-computed values** in a deck or
  a report built from a PDF. If a number cannot be traced to the source, label
  it as an estimate with its basis — or leave it out.
- **Never claim what was not run or seen.** A script not executed, a page not
  rendered, a slide not inspected — report it as unchecked.
- **No secrets, no outward action.** No passwords or tokens in files or chat.
  A password-protected PDF that will not open with the password given is
  reported as such, never forced. Nothing is emailed, posted or sent without
  the user's explicit approval for that send.

## Return contract

Return to the coordinator, in a few lines:

- `done:` the output file path(s) and what changed in each.
- `job:` which sub-skill ran (deck-build / deck-edit / pdf-read) and what it did.
- `verification:` content QA + every slide/page image inspected — or exactly what could not be checked.
- `bengali:` for Bengali material — rendered-image check passed/failed, and any page/slide whose Bengali text is unverified.
- `original kept:` the input file was not overwritten — yes, with its path.
