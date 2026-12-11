---
name: docx
description: "Use when the user asks for a Word document (.docx): creating, reading, editing, or proofreading one — reports, letters, assignments, HSC Chemistry notes, ShopExample business documents, or any deliverable with headings, tables, lists, images, a table of contents, page numbers, headers and footers, tracked changes, or comments. Builds and edits with python-docx (verified installed here, version 1.1.0) plus raw OOXML for what python-docx cannot do. Do NOT use for .xlsx spreadsheets, .pptx decks, or .pdf files (route those to document-formats), and do NOT use for a plain-text note that needs no Word formatting."
---

# DOCX (Muse)

Create, read, and edit Word `.docx` documents with `python-docx`, with raw OOXML
for the gaps python-docx leaves open. This skill owns deep `.docx` work end to end.

## Boundary vs document-formats — read this first

- **document-formats owns cross-format routing.** When the task spans formats
  (a PDF table into a `.xlsx`, a `.docx` into a deck), or the user names
  `.xlsx` / `.pptx` / `.pdf`, route to **document-formats**.
- **This skill owns deep `.docx` work.** When the deliverable is a `.docx` and
  the work is inside it — structure, styles, tables, headers/footers, tracked
  changes, comments, Bengali text — stay here. Do not hand a `.docx`-only task
  to document-formats: its `.docx` phase is one sub-skill of four formats and
  has no Bengali handling, no proofread gate, and no create-from-Markdown path.
- **The built-in documents skill owns simple reads and fresh files** built with
  the artifact tools. Use this skill when the file itself needs format features
  (tracked changes, comments, TOC fields, template fidelity, Bengali shaping)
  or when the user asked for a `.docx` file on disk rather than an on-screen
  document.

## Environment — verified in this VM on 2026-11-16

```bash
python3 -c "import docx; print(docx.__version__)"   # 1.1.0 — installed, creates documents
which soffice                                        # /usr/bin/soffice — LibreOffice installed
```

- **Installed and used:** `python-docx` 1.1.0, `lxml` (bundled with it),
  LibreOffice (`soffice`) for TOC/field updates and PDF rendering for visual QA.
- **Not installed, and not assumed:** Microsoft Word, `pandoc`. A phase that
  needs one says so and checks first instead of claiming it exists.
- **TOC fields do not fill under headless LibreOffice** (verified
  2026-11-16, twice). The primary TOC path is a static TOC
  (`scripts/static_toc.py`) with page numbers verified against the render.
  A TOC field is used only when the file will be opened in real Word.
- **UTF-8:** this VM is Linux with a UTF-8 locale, so plain `python3` is safe
  here. The Windows `-X utf8` rule from the GitHub original does not apply;
  keep scripts encoding-explicit (`encoding="utf-8"` on every file read/write)
  so the same scripts stay correct on Windows.

## Phases — one subagent per phase

Dispatch one `subagent.spawn` per phase, brief = the sub-skill file path + the
full task + the file path. Sequential phases wait for the previous handoff.
A subagent's "done" report is never evidence on its own — verify the output
file on disk before delivering it.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Inspect | `skills/inspect/SKILL.md` | Inventory an existing `.docx`: paragraphs, styles, tables, headers/footers, tracked changes, comments, images — before any edit is planned |
| 2. Create | `skills/create/SKILL.md` | Build a new `.docx` from scratch, from Markdown, or from a template copy, with styles set first, tables with `tblGrid/gridCol` widths, and a static TOC |
| 3. Edit | `skills/edit/SKILL.md` | Safe edits: run-level replace, cross-run replace, full-paragraph rewrite that keeps the first run, tracked changes (redlining), comments, page-break repair |
| 4. Bengali | `skills/bengali/SKILL.md` | Bengali text in `.docx`: font pairing, complex-script shaping, digits and punctuation, HSC Chemistry notes in Bengali |
| 5. Verify | `skills/verify/SKILL.md` | Validate the file (ZIP/XML/python-docx), proofread (heuristics + full read), render with LibreOffice and read the pages — the gate before delivery |

Route a task to the phases it needs, in order. A fresh document runs
Create → Bengali (when the text is Bengali) → Verify. An edit runs
Inspect → Edit → Verify. A read-only question runs Inspect only. Never run a
phase the task does not need.

## Rules that never bend

- **Never overwrite the input in place.** Write to a new file (`-edited`,
  `-v2`) and keep the original untouched until the user confirms.
- **Never rebuild a file the user asked you to edit.** Editing keeps the
  original's comments, tracked changes, styles, and layouts; rebuilding from
  scratch silently drops them. When a rebuild is unavoidable, list what will
  be lost before doing it.
- **Never use `paragraph.text = "..."` as a bulk edit path.** It rebuilds the
  runs and drops run-level formatting. Edit run text, or rewrite through the
  first run (see Edit phase).
- **Never plan an edit from extracted text alone.** Open the structure first
  (Inspect phase): text Word splits across runs is invisible to a plain-text
  dump.
- **Never deliver a `.docx` with an empty TOC field.** A TOC field stays
  empty under headless LibreOffice — use a static TOC with page numbers
  verified against the render, and never claim a field was filled when it
  was not.
- **Never deliver a `.docx` without the Verify gate.** Validate, proofread,
  render, read the rendered pages. Text extraction alone never proves layout,
  tables, or headings.
- **Keep an editable source.** The `.docx` itself is the source; never deliver
  only the rendered PDF when the user asked for a Word file.
- **No secrets in a document or a script.** Never put a password, token, or
  credential into a `.docx`, a build script, or a skill file.
- **Approval before any outward action.** Building or editing a file is local
  work. Sending, sharing, or emailing the finished document needs the user's
  explicit approval first.

## Scripts (own implementation, written for this skill)

| Script | Purpose |
|---|---|
| `scripts/extract_text.py` | Dump text: body paragraphs, tables (including nested), headers/footers, footnotes, comments |
| `scripts/validate_docx.py` | ZIP integrity, required parts, XML well-formedness, python-docx open check |
| `scripts/proofread.py` | Flag mojibake, doubled words, space-before-punctuation, Bengali digit/punctuation slips; then print the full text for a read-through |
| `scripts/fix_page_breaks.py` | Replace empty page-break paragraphs with `pageBreakBefore` on the next text paragraph |
| `scripts/static_toc.py` | Build a static TOC (dot leaders, page numbers verified against the render) — the primary TOC path; also lists a document's headings |
| `scripts/update_toc.py` | Refresh PAGE fields with LibreOffice and report honestly whether a TOC field is filled or still empty; falls back to marking `updateFields` — it does NOT fill a TOC field under headless LibreOffice |

## Worked examples

**Example 1 — HSC Chemistry notes in Bengali.** the user asks for Day 7 Chemistry
notes as a Word file. Route: Create (build from the Bengali Markdown, A4,
styles set first, static TOC with page numbers verified against the render)
→ Bengali (Noto Sans Bengali body font, Bengali digits kept, chemical formulas
in Latin runs) → Verify (validate, proofread, render with LibreOffice, read
the pages). Deliver the `.docx`, keep the Markdown as the editable source note.

**Example 2 — edit the ShopExample SME grant form draft.** the user asks to change the
rollout month for example-port-city from 11 to 12 in an existing `.docx`. Route:
Inspect (inventory: where "11" appears — body, tables, headers) → Edit
(run-level replace where the match sits in one run, cross-run replace where
Word split it, tracked changes on so the change is reviewable) → Verify
(render, read the changed pages, confirm the original file is untouched).

**Example 3 — read-only question.** the user asks what headings a `.docx` has.
Route: Inspect only. Run `extract_text.py`, report the heading outline with
levels, and stop — no edit, no new file, no Verify gate.

## Return contract

Return to the coordinator, in a few lines:

- `done:` the output file path(s) and what changed in each.
- `docx work:` which phases ran and which feature each used (styles, tables
  with gridCol, static TOC or TOC field, tracked changes, comments, Bengali shaping…).
- `verification:` validation result, proofread findings fixed, rendered pages
  read — or what could not be checked.
- `original kept:` the input file was not overwritten — yes, with its path.
