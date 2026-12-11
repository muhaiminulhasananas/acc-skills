---
name: pptx-pdf-deck-build
description: "Use when the user wants a new deck built from scratch (Phase 1 of pptx-pdf) — build a new .pptx deck with python-pptx: theme, layouts, design rules, speaker notes, native charts, Bengali slides. Use when the user wants a new presentation, pitch deck, or study deck created, not when editing an existing deck (that is deck-edit)."
---

# Deck Build (pptx-pdf, Phase 1)

Build a new deck from scratch with `python-pptx` — the primary builder in this
skill. (The Anthropic original builds with pptxgenjs/Node; here python-pptx is
primary because it is installed and verified in this VM, and pptxgenjs is not.
Use pptxgenjs only if a python-pptx limit blocks the job — `npm install
pptxgenjs` first, and say so.)

## Inputs

- The topic, the audience, how the deck will be used (live talk vs pre-read),
  and the language — Bengali for study/exam material, otherwise the user's
  language.
- The content per slide, or the source material (a PDF, notes, an outline) to
  build from. If the source is a PDF, pdf-read runs first — never build slides
  from an unread source.
- Output path. Never write over an existing file without the user confirming.

## Steps

1. **Plan the deck before writing code.** One message per slide; about 1.5–2
   minutes of talk per slide for a live deck. Structure: main message up front,
   executive summary previewing the sections, the sections themselves, then a
   conclusion with next steps. A short deck may skip intro/conclusion; a long
   deck gets dividers between topics. Match the size to the job.
2. **Set the theme first.** One layout per slide frame (title, section divider,
   title only, chart + commentary, table), dark and light variants if the design
   alternates. Default canvas 16:9 = 10″ × 5.625″ (wide 13.3″ × 7.5″) — set the
   slide size before adding slides; coordinates past the edge are written, not
   clamped, so the shape is not on the slide. Footer text, logo and
   slide number go on the layout, never on a slide.
3. **Pick a bold, content-informed palette** — one colour dominates (60–70%),
   1–2 supporting tones, one sharp accent; never default to generic blue.
   Hex colours: never `#`, never 8 digits (`FF0000`, not `#FF0000`).
   Never default to cream/beige backgrounds — white or the user's brand palette.
4. **Build slide by slide on the layouts.** One layout per frame; cards, icons,
   stat callouts and images are composed on top of it. Every slide needs a
   visual element — image, chart, icon or shape; text-only slides are
   forgettable. Vary the layouts — never put every section on the same
   title-and-bullets slide.
5. **python-pptx rules that prevent corrupt decks.**
   - `text_frame.text = "…"` collapses a paragraph to a single unstyled run —
     assign `run.text` instead, and preserve run formatting.
   - `add_slide(layout)` is the only entry point — there is no duplicate-slide
     call; build each slide from its layout.
   - Speaker notes go in the notes slide (`notes_slide.notes_text_frame`),
     plain text, once per slide — never in a text box on the slide.
   - Keep charts native (`add_chart`) — only chart types PowerPoint has no
     native form for (Sankey, network, chord) go in as images. Set chart title,
     data labels and palette colours explicitly; default charts render bare.
   - Let bullets inherit from the layout — never a literal `•` in the text.
   - One paragraph per list item — never concatenate items into one paragraph.
6. **Typography (safe fonts render true-to-width in QA *and* ship with Office):
   Arial, Calibri, Cambria, Times New Roman, Courier New, Bookman Old Style,
   Century Schoolbook.** Title 36–44pt bold, section header 20–24pt bold, body
   14–16pt, captions 10–12pt muted. 0.5″ minimum margins, 0.3–0.5″ between
   blocks. Never shrink body text below 14pt — once you reach that floor, cut
   words, enlarge the container, or split the slide. Never use accent lines
   under titles or decorative colour bars/stripes — they read as AI-generated
   filler; use whitespace, background tint or a drop shadow instead.
7. **Bengali slides.** Body font must support Bengali — Noto Sans Bengali is
   installed in this VM and renders correctly in QA; Calibri/Arial do not
   contain Bengali glyphs and will show tofu boxes on the user's machine if no
   Bengali font is installed there. Say which font the deck uses. Leave ~10%
   extra slack in Bengali text boxes: Bengali conjuncts render wider than the
   Latin metrics python-pptx assumes, so a box that fits in QA can still
   overflow in PowerPoint.
8. **Write the deck, then hand off to verify.** Do not declare success before
   the verify phase has read every rendered slide.

## Design pitfalls (from the original, kept because they still bite)

- Don't repeat the same layout; don't end a slide title with a period; don't
  center body text (left-align; center only titles); don't change how chart
  labels look from chart to chart; don't let titles drift between slides of
  the same type; don't style one slide and leave the rest plain; don't ship
  text that overflows its shape.
- A layout is the frame, not the design: cards, icons, stat callouts and
  images are still composed slide by slide on top of it.

## Verify (required — done by the verify phase, not skipped here)

- **Content QA:** `python3 scripts/deck_text.py output.pptx` — check for
  missing content, typos, wrong order, leftover placeholder text (`lorem`,
  `TODO`, `[insert`, `xxx`).
- **Visual QA:** every slide rendered and read (see verify sub-skill).
- **File QA:** open the output in LibreOffice and confirm it opens without a
  repair prompt.

## Return contract

Return to the coordinator, in a few lines:

- `done:` output file path, slide count, theme/palette used.
- `bengali:` if Bengali slides — font used, and whether the rendered-image
  Bengali check passed.
- `verification:` content QA done, visual QA done by verify phase — or what
  could not be checked.
- `original kept:` n/a (new file) — or the source file path, untouched.
