---
name: pptx-pdf-verify
description: "Use when a deck or PDF job needs its final check before delivery (Phase 4 of pptx-pdf) — the verification gate for decks and PDFs: content QA, visual QA on rendered slide/page images, file QA, Bengali-render check, and the return contract. Runs last on every deck or PDF job; never skipped, never replaced by a subagent's summary."
---

# Verify (pptx-pdf, Phase 4)

The gate every deck and PDF job passes through last. A job is not done when
the build/edit/read phase says so — it is done when this phase has checked the
actual output files. A subagent's "success" report is never evidence on its
own; this phase reads the files.

## Inputs

- The output file path(s) from the build/edit/read phase, the input file
  path(s), and what the task asked for (slide count, page order, content that
  must be present).
- The language of the material — Bengali material gets the Bengali-render
  check below.

## Steps

1. **Content QA (required).**
   - Decks: `python3 scripts/deck_text.py output.pptx` — check for missing
     content, typos, wrong order, leftover placeholder text
     (`lorem`, `TODO`, `[insert`, `xxx`). When a template was used, grep for
     leftovers:
     `python3 scripts/deck_text.py output.pptx | grep -iE "\bx{3,}\b|lorem|ipsum|\bTODO|\[insert|this.*(page|slide).*layout"`.
     Any hit is fixed before declaring success.
   - PDFs: `python3 scripts/pdf_check.py file.pdf` — page count and order
     match the request exactly; per-page text present where the answer
     depends on it; scanned pages flagged, not silently skipped.
   - Numbers: every number in the deliverable traces to the source file. A
     number that cannot be traced is labelled an estimate with its basis —
     or left out.
2. **Visual QA (required) — render and read every slide/page.**
   ```bash
   soffice --headless --convert-to pdf output.pptx   # decks; PDFs need no conversion
   rm -f slide-*.jpg
   pdftoppm -jpeg -r 150 output.pdf slide
   ls -1 "$PWD"/slide-*.jpg
   ```
   Read the images fresh — after staring at the generating code you tend to
   see what you expect rather than what rendered. Check, in this order:
   - Text overflow or text cut off at a box or slide/page boundary — check
     this first; it is the most common defect and always user-visible.
   - Overlapping elements (text through shapes, lines through words, stacked
     elements); source citations or footers colliding with content above.
   - Elements too close (< 0.3″ gaps) or cards/sections nearly touching;
     uneven gaps; insufficient margin from edges (< 0.5″).
   - Columns or similar elements not aligned consistently; titles at
     different heights across slides of the same type; chart labels that
     differ from chart to chart — compare slides with each other, not only
     each slide with itself.
   - A word or number broken across two lines — a word split mid-word, or a
     figure separated from its unit ("26" on one line, "M" on the next).
   - Low-contrast text or icons; leftover placeholder content; template
     decoration mispositioned after text replacement.
   - After fixes, regenerate the PDF and re-inspect only the slides/pages
     changed — then stop. Do not re-inspect the whole deck forever.
   - `pdftoppm` zero-pads by page count: `slide-1.jpg` under 10 pages,
     `slide-01.jpg` for 10–99, `slide-001.jpg` for 100+. The `rm` clears
     stale images from prior runs.
3. **Bengali-render check (required for Bengali material).** On every Bengali
   slide/page image: read the Bengali text as rendered. Conjuncts intact,
   no tofu boxes, no misordered characters, numbers in the right places.
   Extracted Bengali text is confirmed against the image, never the other way
   round. A page whose Bengali cannot be confirmed from the image is reported
   as unverified — never presented as checked.
4. **File QA (required).** Open the output in LibreOffice (decks) or with
   `pypdf` (PDFs) and confirm it opens without a repair prompt. For a
   template-derived deck, confirm the output still opens and the template's
   own pre-existing faults are not reported as new ones.
5. **Original kept.** Confirm the input file is untouched (same path, not
   overwritten). If any step could not run — a render failed, a page could
   not be read, a font was missing — name it explicitly in the return.

## Budgets — stop conditions

- At most **2 fix-and-re-render rounds** per defect set. If the same defect
  survives 2 rounds, stop, report the defect with the slide/page number, and
  hand the decision to the user — do not keep iterating silently.
- Visual QA reads every slide/page once; re-inspection covers only changed
  slides/pages. Never claim a full re-check that did not happen.

## Return contract

Return to the coordinator, in a few lines:

- `done:` output file path(s) — verified or not, with the verdict per file.
- `content QA:` pass/fail, with any leftover-placeholder hits.
- `visual QA:` slides/pages inspected (count), defects found and fixed,
  defects still open with slide/page numbers.
- `bengali:` for Bengali material — rendered-image check passed/failed per
  page/slide, and any unverified Bengali.
- `file QA:` opens cleanly — yes/no, and what failed if not.
- `original kept:` input path, untouched — yes.
