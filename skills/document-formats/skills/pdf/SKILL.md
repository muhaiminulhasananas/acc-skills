---
name: document-formats-pdf
description: Phase 4 of document-formats — PDF work: extract text and tables, merge/split/rotate, fill fillable forms, overlay text on non-fillable forms, watermark, password-protect, extract images, and OCR scanned PDFs. Simple reads route to the built-in documents skill instead.
---

# PDF (Document Formats, Phase 4)

`pypdf` and `pdfplumber` are the primary tools — install on first use (`pip install pypdf pdfplumber`); neither is preinstalled here. Poppler (`pdftotext`, `pdfimages`, `pdftoppm`) is installed and is the fallback.

## Inputs

- The file path (`.pdf`), and the task: extract, merge, split, rotate, fill a form, watermark, encrypt, or OCR.
- Never overwrite the input in place — write to a new file and keep the original.

## Steps

1. **Read first.** `pypdf` `PdfReader`: page count, metadata, and per-page text. `pdfplumber`: text with layout and tables (`extract_tables()` — a table's first row is usually its header; combine multi-page tables with `pandas`, which is installed). For a quick text-only look, `pdftotext -layout` works without any install. For reading a PDF, prefer reviewing pages visually: render them with `pdftoppm` and read the images — use extracted text for wording and quick checks, not to understand layout, tables or figures.
2. **Merge / split / rotate.** `pypdf` `PdfWriter`: append pages in order for a merge; one page per file for a split; `page.rotate(90)` for rotation. Verify the output page count and order match the request exactly.
3. **Fill a form — check first, never guess.** Run a field inspection first: list every field with its page (1-based), bounding box, and type (`text`, `checkbox`, `radio_group`, `choice` — with checked/unchecked values, radio options, or choice options). Then follow the branch:
   - **Fillable fields:** extract the field list to JSON, render the pages as images to learn what each field is for (convert PDF coordinates to image coordinates — PDF y=0 is the bottom of the page), write a `field_values.json` with one value per `field_id`, and fill from it. Checkboxes need their exact checked/unchecked values; radio groups need an exact option value; choice fields need an exact option value. Never invent a value for a field whose purpose is unclear — leave it blank and list it as unfilled.
   - **Non-fillable fields (flat form):** overlay text onto the page at the field's coordinates instead of filling — render the page as an image first, measure where each answer must sit, write the overlay, re-render, and read the image to confirm every answer lands inside its box and nothing overlaps the printed labels.
   - After filling, render every filled page as an image and read them: every value present, correctly placed, and nothing clipped or overlapping. A form is done only when the images say so.
4. **Watermark.** Load the watermark page (or build one), merge it onto every page with `page.merge_page(watermark)`, and verify on the rendered images that the watermark never obscures the content.
5. **Password.** Encrypt with `pypdf` `writer.encrypt(user_password, owner_password)` only when the user asked for it, and tell them the password they chose is theirs to keep — never store it in a file. Decrypt only a file the user owns and supplied the password for; a file that will not open with the password given is reported as such, never forced.
6. **Extract images.** `pdfimages -j` (Poppler) extracts embedded images; list image info first when the user only wants to know what is inside.
7. **OCR scanned PDFs (needs install).** `pytesseract` + `pdf2image` are not installed, and neither is the `tesseract` binary. Check for them first (`which tesseract`, `python3 -c "import pytesseract"`); install only if the user wants OCR, and say so before installing. Convert pages to images, OCR each page, and mark the result as OCR text — it can misread, so never present it as the document's own text.

## Verify (required)

- Render the output's pages as images (`pdftoppm`) and read them — for filled forms, every page; for merges/splits, the first and last page of each section; for watermarks, a sample across the file.
- Text extraction alone never proves a fill, a merge order, or a layout. If a page could not be rendered, say which one and why.
- Report unfilled fields, skipped pages, and OCR uncertainty explicitly — never silently drop them.

## Rules

- A password-protected PDF you cannot open is a stop, not a puzzle: ask the user for the password; never try to break it.
- Never use Unicode subscript/superscript characters in a generated PDF (they render as black boxes in built-in fonts) — use proper sub/super markup where the tool supports it.
- Keep the original file untouched; the filled/merged output is always a new file.

## Return contract

Return to the coordinator, in a few lines:

- `done:` output file path and what changed (pages merged/split, fields filled, watermark added…).
- `fields:` for a form — filled count, unfilled count with reasons, and any value that was guessed at (must be none).
- `verification:` rendered pages read — or what could not be checked.
- `original kept:` input path, untouched.
