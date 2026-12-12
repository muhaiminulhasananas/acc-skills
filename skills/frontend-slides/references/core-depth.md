# Core depth: slides that survive every viewport

## Viewport fit as an engineering constraint

Design each slide as a fixed-aspect stage scaled to the viewport, or
with viewport-relative units (`dvh/dvw`, `clamp()` type scales) and a
hard rule: no scrolling inside a slide, nothing clipped, at validation
sizes from small laptop to large display and portrait phone. Density
caps are the enforcement mechanism — one idea, a headline that states
the takeaway, a handful of bullets or one visual. When content exceeds
the cap, split the slide; never shrink type below legibility to cram.

## Style presets as systems, not skins

A preset is palette + type pairing + spacing rhythm + shape language +
animation feel. Pick by mood and audience (boardroom Swiss modern,
launch-day bold signal, editorial paper & ink, terminal green for
developer audiences), then apply it consistently: same headline
treatment, same chart colours, same footer. Mixing presets mid-deck
reads as two decks stapled together. Dark presets need contrast checks
for body text, not just headlines.

## Animation with a job

Entrance animations sequence attention (headline → evidence → takeaway);
background effects set mood at low contrast; interactive effects reward
exploration. Every animation must degrade: content visible if scripts
fail, `prefers-reduced-motion` honoured, no information carried by
motion alone. Stagger by tens of milliseconds, not seconds — the
presenter, not the deck, controls pace.

## HTML deck architecture

Single self-contained HTML file: inline CSS/JS, images embedded or
optimised (resize oversized images, circular-crop logos where the
preset wants it), keyboard/touch/click navigation, slide counter,
progress indicator, print stylesheet that lays slides out one per
page for PDF export. Inline editing is opt-in only and must never ship
enabled to an audience build. PPT/PPTX conversion: extract text and
images, rebuild in the preset, and accept that exact fidelity is the
wrong goal — the HTML deck should be better than the source.

## Accessibility and delivery

Semantic headings per slide, alt text, focus-visible states, colour
contrast ≥4.5:1 for body text, navigation that works keyboard-only.
Deliver with validation evidence: screenshots or checks at each
validation size, density report per slide, file size, and how to
present (fullscreen key, presenter notes if any).

## Verification

- [ ] No clipping or inner scrollbars at every validation size.
- [ ] Density caps hold on every slide (run the checker script).
- [ ] Keyboard, touch and click navigation all advance correctly.
- [ ] Reduced-motion and no-script states still show all content.
- [ ] Print/PDF export paginates one slide per page.
