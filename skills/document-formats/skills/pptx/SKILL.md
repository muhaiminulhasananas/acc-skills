---
name: document-formats-pptx
description: Phase 3 of document-formats — advanced presentation work: read and edit existing .pptx/.potx decks and templates, layouts, speaker notes, slide add/delete/reorder, theme and design rules, and visual QA. A brand-new deck from scratch routes to the built-in documents skill (artifact tools) instead.
---

# PPTX (Document Formats, Phase 3)

A `.pptx` is a ZIP archive of XML files. `python-pptx` is the primary tool — install it on first use (`pip install python-pptx`); it is not preinstalled here. LibreOffice renders for QA.

## Inputs

- The file path (`.pptx` or `.potx`), and the task: read, edit, build from a template, combine, or split.
- Never overwrite the input in place — write to a new file and keep the original.

## Steps

1. **Read first — text and pictures.** With `python-pptx`, read every slide's title, text, tables, chart data and speaker notes, one block per slide. Then render the deck (LibreOffice → PDF → `pdftoppm` images) and look at every slide: text extraction alone never proves layout. For a template, map each content section onto a template slide and vary the layouts — never put every section on the same title-and-bullets slide.
2. **Edit an existing deck at the XML level when python-pptx cannot.** Unzip → edit `ppt/slides/slideN.xml` → re-zip from inside the directory. Parse XML with `defusedxml` — round-tripping OOXML through `xml.etree.ElementTree` rewrites namespace prefixes and corrupts the deck. Legacy `.ppt` must be converted first (`soffice --headless --convert-to pptx file.ppt`). `.potx` templates unpack and pack identically — keep the `.potx` extension on the output.
3. **Structural work before content work.** Add, delete and reorder slides first: reorder/delete by editing `<p:sldIdLst>` in `ppt/presentation.xml`; duplicate a slide only with a full-registration copy (new slide part + rels + content types) — never copy a slide file by hand. Clean up orphaned slides, media and rels after deletions. Duplicating after editing clones the edited content; a duplicated slide still references its source's chart/SmartArt parts rather than cloning them, so editing one slide's chart changes the other's.
4. **Filling a template.** Template slots are not source items: if the template shows 4 team members and you have 3, delete the 4th member's entire group (image + text boxes), not just its text — then check for orphaned visuals in QA. One paragraph per list item — never concatenate items into a single paragraph. Copy the sibling paragraph properties to preserve spacing; bold the run properties of titles, section headers and inline labels. Let bullets inherit from the layout; only add a bullet character/numbering override — never a literal `•` in the text. Text with leading or trailing spaces needs `xml:space="preserve"` on its text element. When you delete an animated shape from a template slide, delete the slide's `<p:timing>` element too, or PowerPoint offers to repair the deck.
5. **python-pptx limits — know them.** It cannot duplicate a slide (its only entry point is `add_slide(layout)`); `text_frame.text = "…"` collapses a paragraph to a single unstyled run — assign `run.text` instead; and it cannot read the SVG/EMF most template art uses.
6. **Build new slides on a theme, not one by one.** One layout per slide frame (title, section divider, title only, chart + commentary, table), dark and light variants if the design alternates. Footer text, logo and slide number go on the layout, never on a slide. Set the layout before adding slides: the default canvas is 10″ × 5.625″ (16:9), wide is 13.3″ × 7.5″ — coordinates past the edge are written, not clamped, so the shape simply is not on the slide. Hex colours: never `#`, never 8 digits (`FF0000`, not `#FF0000`); translucency is `transparency` on fills/images, `opacity` on shadows — each ignored on the other. Speaker notes go in `addNotes("…")` (plain text, once per slide), never in a text box. Keep charts native (`addChart`) — only chart types PowerPoint has no native form for (Sankey, network, chord) go in as images. Every `addText` without a placeholder needs `isTextBox: true`, or screen readers announce it as a graphic.
7. **Design rules (distilled).** One message per slide; about 1.5–2 minutes of talk per slide. Pick a bold, content-informed palette — one colour dominates (60–70%), 1–2 supporting tones, one sharp accent; never default to generic blue. Every slide needs a visual element — image, chart, icon or shape; text-only slides are forgettable. Safe fonts (render true-to-width in QA *and* ship with Office): Arial, Calibri, Cambria, Times New Roman, Courier New, Bookman Old Style, Century Schoolbook. Title 36–44pt bold, section header 20–24pt bold, body 14–16pt, captions 10–12pt muted. 0.5″ minimum margins, 0.3–0.5″ between blocks. Never shrink body text below 14pt in a deck you create — once you reach that floor, cut words, enlarge the container, or split the slide. Never use accent lines under titles or decorative colour bars/stripes — they read as AI-generated filler; use whitespace, background tint or a drop shadow instead. Do not default to cream/beige backgrounds — use white or the user's brand palette.

## Verify (required)

- **Content QA:** re-read every slide's text after the edit — check for missing content, typos, wrong order, and leftover placeholder text (`lorem`, `TODO`, `[insert`, `xxx`).
- **Visual QA:** convert to images and inspect every slide fresh. Look first for text overflow or text cut off at a box or slide boundary (the commonest defect), then overlaps, colliding footers, gaps under 0.3″, margins under 0.5″, titles at different heights across same-type slides, and chart labels that differ from chart to chart. After fixes, regenerate the PDF and re-inspect only the slides you changed — then stop.
- **File QA:** open the output in LibreOffice (or validate the package: schema, relationships, content types, charts) and confirm it opens without a repair prompt.

## Rules

- A layout is the frame, not the design: cards, icons, stat callouts and images are still composed slide by slide on top of it.
- Never reorder the children of `<p:presentation>` — moving them can make the deck unopenable.
- Never ship text that overflows its shape. If text does not fit, reduce font size (down to the floor in step 7), split across slides, or enlarge the container — never leave content cut off.

## Return contract

Return to the coordinator, in a few lines:

- `done:` output file path and what changed (slides added/edited/removed, template used).
- `verification:` content QA + every slide image inspected — or what could not be checked.
- `original kept:` input path, untouched.
