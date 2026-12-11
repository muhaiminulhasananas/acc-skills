---
name: docx-verify
description: >-
  Phase 5 of docx — the gate before any .docx is delivered: validate the file (ZIP, XML, python-docx open check), proofread with heuristics plus a full read-through, refresh PAGE fields with LibreOffice and report the TOC-field status honestly, render to PDF, and read the rendered pages as images. Use before delivering any Word document, and after every edit.
---

# Verify (DOCX, Phase 5)

Nothing ships without this gate. The GitHub original's strength was its
feedback gate (validate + proofread before delivery); this phase keeps it
mandatory and adds the render check the original lacked on Linux.

## Inputs

- The output `.docx` path, and the list of changes the earlier phases claim
  (replacements, new sections, TOC, tracked changes, Bengali text).
- The original input path when the task was an edit.

## Steps

1. **Validate the file.**
   `python3 scripts/validate_docx.py <output.docx>` — checks ZIP integrity,
   required parts (`[Content_Types].xml`, `word/document.xml`), XML
   well-formedness of every part, and that python-docx opens it. Exit code
   non-zero means stop: fix the file, do not deliver it.
2. **Refresh fields and check the TOC honestly.** When the document has
   PAGE fields, run `python3 scripts/update_toc.py <output.docx>
   <output.docx>` — the LibreOffice round-trip refreshes PAGE fields, and
   the script then reports whether a TOC field in the result is filled or
   still empty. **A TOC field that is still empty is a defect, not a pass:**
   headless LibreOffice does not fill TOC fields (verified 2026-11-16).
   Replace the empty field with a static TOC (`scripts/static_toc.py`,
   page numbers from the render) in the Create phase and re-run this gate.
   When LibreOffice is absent, the script marks `updateFields` so Word
   fills the TOC on open, and the report must say the TOC is unfilled
   until opened in Word. The primary TOC path is always the static TOC
   with page numbers verified against the render in step 4 — never a
   field that no engine in this VM fills.
3. **Proofread with heuristics, then read the text.**
   `python3 scripts/proofread.py <output.docx>` flags mojibake, doubled
   words, space before punctuation, and (for Bengali text) Latin punctuation
   after Bengali, mixed digits, and runs missing the complex-script font.
   Fix every real flag. Then read the full printed text for mistakes the
   heuristics miss (wrong words, agreement, wrong numbers). A zero-flag run
   is not a pass on its own — the read-through is mandatory.
4. **Render and read the pages.** Convert with LibreOffice and render pages
   as images, then read the images:

   ```bash
   soffice --headless --convert-to pdf --outdir /tmp/docx-verify out.docx
   pdftoppm -jpeg -r 100 /tmp/docx-verify/out.pdf /tmp/docx-verify/page
   ```

   Read every rendered page image. Check: no overflow, tables aligned and
   inside the margins with columns at the widths the grid set (a wrapping
   column means `tblGrid/gridCol` was not set — send it back to Create),
   headings at the right levels, static TOC entries matching the headings
   that exist with page numbers matching the pages the headings actually
   fall on, tracked changes and comments visible where they belong, Bengali
   conjuncts shaped (not broken into separate letters), no phantom blank
   page at the end. Text extraction alone never proves any of this.
5. **Check the original is untouched.** Compare the input file's size and
   modification time against the start of the task (or a saved hash). The
   input must be byte-identical. When it changed, stop and report it — do not
   deliver.
6. **Re-verify after any fix.** A fix after step 3 or 4 restarts the gate:
   re-run validate, proofread, and render. Deliver only a file that passed
   the gate in its final form.

## Stop conditions

- Validation fails → stop, fix, re-run. Never deliver an invalid file.
- Render shows overflow, a broken table, or broken Bengali shaping → stop,
  fix in the Create/Edit phase, re-run the gate.
- LibreOffice is absent → render check is skipped and the report says so
  explicitly; the TOC is marked `updateFields` instead of filled.
- The input file changed → stop and report; do not deliver.

## Return contract

Return to the coordinator:

- `validation:` VALIDATION OK with paragraph count, or the failure and fix.
- `toc_fields:` PAGE fields refreshed by LibreOffice; static TOC verified
  against the render (entry count and page numbers checked), or TOC field
  filled / still empty (defect — replaced with a static TOC) / marked
  `updateFields` (unfilled until opened in Word).
- `proofread:` flag count, what was fixed, and confirmation the full text
  was read.
- `render:` pages read (count), layout defects found and fixed, or the
  render step skipped with its reason.
- `original_kept:` input untouched — yes, with its path.
- `deliver:` the final `.docx` path, only when every step above passed.
