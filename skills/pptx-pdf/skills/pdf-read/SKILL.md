---
name: pptx-pdf-pdf-read
description: "Use when the user wants a .pdf file read, checked, or lightly restructured (Phase 3 of pptx-pdf) — read and verify .pdf files: text and table extraction, metadata, page checks, Bengali text, merge/split/rotate, and the scanned-PDF/OCR path. Use whenever a .pdf file needs reading, checking, or light restructuring. Do NOT use for fillable PDF forms or form overlays — those route to document-formats."
---

# PDF Read (pptx-pdf, Phase 3)

Read and verify PDFs with `pypdf` + `pdfplumber`, Poppler as fallback.
`pypdf` and `pdfplumber` are installed and verified in this VM (7.1.0);
`reportlab` is NOT installed — this phase reads and restructures PDFs, it
does not generate new PDFs from scratch.

## Inputs

- The file path (`.pdf`), and the task: extract text/tables, check pages,
  merge, split, rotate, or find what's in the file.
- Never overwrite the input in place — write to a new file (`-merged`,
  `-split`, `-rotated`) and keep the original.

## Steps

1. **Survey first — never extract blind.** Run
   `python3 scripts/pdf_check.py file.pdf`: page count, metadata, per-page
   character counts, Bengali-text detection per page, and a warning when a
   page has no extractable text (scanned/image page). A page with no text is
   a scanned page, not an empty page — report it as such.
2. **Extract text.** `pypdf` `PdfReader`: page count, metadata, per-page
   text. `pdfplumber`: text with layout and tables (`extract_tables()` — a
   table's first row is usually its header; combine multi-page tables with
   `pandas`, which is installed). For a quick text-only look,
   `pdftotext -layout` works without any install. For reading a PDF, prefer
   reviewing pages visually: render them with `pdftoppm` and read the images
   — use extracted text for wording and quick checks, not to understand
   layout, tables or figures.
3. **Bengali text — the check that matters most for this user.** Extracted
   Bengali can misorder characters and break conjuncts, so extracted Bengali
   is UNVERIFIED until the rendered page image confirms it. On every Bengali
   page: extract the text, render the page with `pdftoppm`, read the image,
   and compare — wording, conjuncts, and numbers. If extraction and image
   disagree, the image wins and the extraction is reported as unreliable for
   that page. Bengali renders correctly in this VM (Noto Sans/Serif Bengali
   installed); if a page renders as boxes, say which page and that the font
   is missing — do not guess the words.
4. **Merge / split / rotate.** `pypdf` `PdfWriter`: append pages in order for
   a merge; one page per file for a split; `page.rotate(90)` for rotation.
   Verify the output page count and order match the request exactly — then
   render the first and last page of each section and read them.
5. **Extract images.** `pdfimages -j` (Poppler) extracts embedded images;
   list image info first (`pdfimages -list`) when the user only wants to know
   what is inside.
6. **Scanned PDFs / OCR (needs install — check first, say so before
   installing).** `pytesseract` + `pdf2image` are not installed, and neither
   is the `tesseract` binary. Check (`which tesseract`,
   `python3 -c "import pytesseract"`); install only if the user wants OCR,
   and say so before installing. Convert pages to images, OCR each page, and
   mark the result as OCR text — it can misread, so never present it as the
   document's own text.
7. **Passwords.** A password-protected PDF you cannot open is a stop, not a
   puzzle: ask the user for the password; never try to break it. Decrypt only
   a file the user owns and supplied the password for. Never store a password
   in a file.

## What this phase does NOT do

- **Fillable forms / form overlays / watermarks / encryption** — hand off to
  document-formats (`skills/pdf`), which owns the field-inspection-first form
  workflow. If the user asks to fill a form, say so and hand off; do not
  improvise a fill here.
- **Generate a PDF from scratch** — that needs `reportlab` (not installed);
  if the user wants a generated PDF, either install it with their agreement
  or build the content as a deck/document and convert with LibreOffice.

## Verify (required — done by the verify phase, not skipped here)

- Render the output's pages as images (`pdftoppm`) and read them — for
  merges/splits, the first and last page of each section; for extractions,
  the pages the answer depends on.
- Text extraction alone never proves a merge order, a table, or a layout. If
  a page could not be rendered, say which one and why.
- Report unreadable pages, skipped pages, and OCR uncertainty explicitly —
  never silently drop them.

## Return contract

Return to the coordinator, in a few lines:

- `done:` output file path (if any) and what changed; or the extracted text /
  tables, with page numbers.
- `pages:` total pages, pages with no extractable text (scanned), pages whose
  Bengali text is unverified.
- `verification:` rendered pages read — or what could not be checked.
- `original kept:` input path, untouched.
