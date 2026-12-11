---
name: pptx-pdf-deck-edit
description: "Use when the user wants an existing deck or template read or edited (Phase 2 of pptx-pdf) — read and edit a .pptx/.potx deck or template with python-pptx: text, tables, charts, speaker notes, slide add/delete/reorder, legacy .ppt conversion. Use when the user wants an existing presentation changed, read, combined or split — not for a brand-new deck (that is deck-build) and not for XML-level template surgery (that hands off to document-formats)."
---

# Deck Edit (pptx-pdf, Phase 2)

Read and edit an existing deck or template with `python-pptx`. Editing keeps
the original's layouts, notes and charts; rebuilding from scratch silently
drops them — so edit, don't rebuild.

## Inputs

- The file path (`.pptx` or `.potx`), and the task: read, edit, build from a
  template, combine, or split.
- Never overwrite the input in place — write to a new file (`-edited`, `-v2`)
  and keep the original.

## Steps

1. **Read first — text and pictures.** Run `python3 scripts/deck_text.py
   deck.pptx`: every slide's title, text, tables, chart data and speaker
   notes, one block per slide. Then render the deck (LibreOffice → PDF →
   `pdftoppm` images) and look at every slide: text extraction alone never
   proves layout. For a template, map each content section onto a template
   slide and vary the layouts — never put every section on the same
   title-and-bullets slide.
2. **Structural work before content work.** Add, delete and reorder slides
   first; edit slide content after. With python-pptx: add slides only via
   `add_slide(layout)` — it cannot duplicate a slide. Deleting/reordering via
   python-pptx means manipulating the slide list; if that cannot express the
   change, hand off to document-formats (`skills/pptx`) for the XML-level
   operation (`<p:sldIdLst>` edit, slide duplication with full registration) —
   do not hand-copy slide files.
3. **Edit text at run level.** `text_frame.text = "…"` collapses a paragraph
   to a single unstyled run — assign `run.text` instead, preserving the run's
   formatting. One paragraph per list item. Copy the sibling paragraph's
   properties to preserve spacing; bold the runs of titles, section headers
   and inline labels. Let bullets inherit from the layout — never a literal
   `•` in the text. Text with leading or trailing spaces needs
   `xml:space="preserve"` on its text element.
4. **Template slots are not source items.** If the template shows 4 team
   members and you have 3, delete the 4th member's entire group (image + text
   boxes), not only its text — then check for orphaned visuals in QA.
5. **Tables and charts.** Edit table cell text at run level, same as body
   text. Edit chart data through the chart object, never by pasting a rendered
   chart image over it — a duplicated slide still references its source's
   chart parts, so editing one slide's chart changes the other's; check for
   that after any duplication.
6. **Legacy `.ppt` must be converted first:**
   `soffice --headless --convert-to pptx file.ppt`. `.potx` templates are
   read and written the same way as `.pptx` — keep the `.potx` extension on
   the output.
7. **python-pptx limits — know them.** It cannot duplicate a slide; it cannot
   read the SVG/EMF most template art uses (`add_picture` raises
   `UnidentifiedImageError` on those); `text_frame.text` collapses formatting
   (step 3). When a limit blocks the job, hand off to document-formats
   (`skills/pptx`) for the XML-level path and say which limit was hit — do not
   silently work around it with a lossy rebuild.
8. **Combine / split.** Combine: build a new deck from the chosen slides of
   each source (python-pptx, layout by layout) and verify the result slide by
   slide. Split: write one new file per slide range. Either way, verify the
   output page count and slide order match the request exactly.

## Verify (required — done by the verify phase, not skipped here)

- **Content QA:** re-read every slide's text after the edit with
  `scripts/deck_text.py` — check for missing content, typos, wrong order,
  and leftover placeholder text (`lorem`, `TODO`, `[insert`, `xxx`).
- **Visual QA:** convert to images and inspect every slide fresh. Look first
  for text overflow or text cut off at a box or slide boundary (the commonest
  defect), then overlaps, colliding footers, gaps under 0.3″, margins under
  0.5″, titles at different heights across same-type slides, and chart labels
  that differ from chart to chart. After fixes, regenerate and re-inspect only
  the slides changed — then stop.
- **File QA:** open the output in LibreOffice and confirm it opens without a
  repair prompt.

## Rules

- Never ship text that overflows its shape. If text does not fit, reduce font
  size (down to the 14pt body floor), split across slides, or enlarge the
  container — never leave content cut off. When editing an existing deck or
  template, match its sizes rather than imposing the build-phase sizes.
- A layout is the frame, not the design: cards, icons, stat callouts and
  images are still composed slide by slide on top of it.

## Return contract

Return to the coordinator, in a few lines:

- `done:` output file path and what changed (slides added/edited/removed,
  template used).
- `verification:` content QA + every slide image inspected — or what could not
  be checked.
- `original kept:` input path, untouched.
