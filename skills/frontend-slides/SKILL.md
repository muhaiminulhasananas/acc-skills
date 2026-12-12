---
name: frontend-slides
description: Create animation-rich HTML slide decks from scratch or by converting PowerPoint files — discover content and visual style with the presenter, enforce viewport fit so nothing overflows, and validate before delivery. Use when building a presentation, pitch deck, or talk slides as a web page, or converting PPT/PPTX to HTML. Helps non-designers choose a look through visual options rather than abstract questions.
---

# Frontend Slides

An HTML deck is a small website with one job: each slide fills the viewport,
says one thing, and never scrolls. The craft is in the constraints —
content density, type scale, and motion that serves the talk instead of
competing with it.

## Non-negotiables

- Every slide fits exactly one viewport at common sizes (test 1920×1080,
  1366×768, and a phone portrait). No scrollbars, no clipped text, no
  overflow hidden hiding a layout bug.
- One idea per slide. If a slide needs a paragraph, it is two slides or a
  handout.
- Keyboard navigation (arrows/space), visible slide counter or progress,
  and a print stylesheet that produces sane pages.
- Text remains text: selectable, accessible, translatable. Images carry alt
  text; colour contrast holds on the projector, not just your monitor.

## Workflow

### 1. Detect the mode
New deck, restyle of existing content, or PPT/PPTX conversion. Conversion
means extracting text, images, and structure first (a script with
python-pptx works well), then redesigning — not pixel-copying slides that
were built for a different medium.

### 2. Discover content before style
Audience, occasion, duration, the one message, and the outline. Duration
sets slide count (roughly one slide per 1–2 minutes of talk). Get the
outline approved before designing; restyling is cheap, restructuring a
finished deck is not.

### 3. Discover style visually
Non-designers can't answer "what aesthetic?" but can pick between options.
Offer two or three rendered directions (type pairing, palette, density,
motion level) on a real content slide, then commit to the chosen one as
design tokens: fonts, colours, spacing scale, slide layouts (title,
section, content, two-column, image-led, quote, closing).

### 4. Build with a viewport-fit system
Size type and spacing in viewport-relative units with `clamp()` bounds, so
slides scale from laptop to projector. Each layout has a content budget —
for example title ≤ 8 words, bullets ≤ 5 at ≤ 12 words, one chart or image
per slide. Budgets are enforced during authoring: overflow means cut
content or split the slide, never shrink type below readability (~24 px
equivalent floor for body text at presentation size).

### 5. Motion with intent
Entrance animations reveal in speaking order (builds), transitions orient
between sections, and nothing loops distractingly behind text. Respect
`prefers-reduced-motion`. Stagger is seasoning: 60–120 ms steps, total
under a second.

### 6. Validate
Walk every slide at the test viewports; check overflow, contrast, image
loading, navigation, and print output. Read the deck aloud against the
clock. Fix, then re-check affected slides.

### 7. Deliver
Single self-contained HTML file where possible (inline CSS/JS, embedded or
linked assets with fallbacks), plus PDF export via print-to-PDF when asked.
State how to present (open file, arrows, fullscreen) in one line.

## Conversion notes

Extract per-slide text, notes, and images; map PowerPoint layouts to your
layout set; rebuild charts as HTML/SVG rather than screenshots where data
allows; keep speaker notes accessible (notes view or companion file) if the
presenter relied on them. Flag slides whose density cannot survive
conversion instead of silently cramming.

## Anti-patterns

Walls of bullets read aloud; clip-art decoration; five fonts; animation on
every element; slides that only work at the author's exact window size;
screenshots of text; a title slide that promises a design the rest of the
deck doesn't deliver.

## Example

10-minute product pitch: 8 slides, outline approved first, three style
directions rendered on the problem slide, chosen direction tokenised,
viewport-fit build, builds on the metrics slide only, validated at three
sizes, delivered as one HTML file plus PDF.

## Verification gate

No slide overflows at tested viewports; navigation and print work; density
budgets respected; deck timed against the slot; assets load offline or
degrade gracefully.

## Detailed reference index

The reference files below expand every topic of this skill with procedures,
worked examples, decision tables, edge cases and verification checklists.
Read the entry for the exact topic you are touching before improvising.

- [references/deep-01.md](references/deep-01.md)
- [references/deep-02.md](references/deep-02.md)
- [references/deep-03.md](references/deep-03.md)
- [references/deep-04.md](references/deep-04.md)
- [references/deep-05.md](references/deep-05.md)

- [references/core-depth.md](references/core-depth.md) — hand-written core depth: decision tables, worked examples, verification

### Topic coverage

- Frontend Slides
- When to Activate
- Non-Negotiables
- Workflow
- Detect Mode
- Discover Content
- Discover Style
- Build the Presentation
- Enforce Viewport Fit
- Validate
- Deliver
- PPT / PPTX Conversion
- Implementation Requirements
- HTML / CSS
- JavaScript
- Accessibility
- Content Density Limits
- Anti-Patterns
- Related ECC Skills
- Deliverable Checklist
- Style Presets Reference
- Viewport Fit Is Non-Negotiable
- Golden Rule
- Density Limits
- Single-Slide / One-Pager Architecture Mode
- Mandatory Base CSS
- Viewport Checklist
- Mood to Preset Mapping
- Preset Catalog
- Bold Signal
- Electric Studio
- Creative Voltage
- Dark Botanical
- Notebook Tabs
- Pastel Geometry
- Split Pastel
- Vintage Editorial
- Neon Cyber
- Terminal Green
- Swiss Modern
- Paper & Ink
- Direct Selection Prompts
- Animation Feel Mapping
- CSS Gotcha: Negating Functions
- Validation Sizes
- Animation Patterns Reference
- Effect-to-Feeling Guide
- Entrance Animations
- Background Effects
- Interactive Effects
- Troubleshooting
- HTML Presentation Template
- Base HTML Structure
- Required JavaScript Features
- Inline Editing Implementation (Opt-In Only)
- Image Pipeline (Skip If No Images)
- Image Processing
- Image Placement
- Code Quality
- File Structure
