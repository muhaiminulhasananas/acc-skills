---
name: canvas-design-refine
description: Phase 3 of canvas-design — take a second pass over the finished canvas and sharpen what exists without adding new graphics. Use when the canvas is built and needs a final polish before delivery.
---

# Refine (Canvas Design, Phase 3)

Make what exists more of a piece of art. Refinement sharpens; it never adds.

## Inputs

- The canvas file path from Phase 2 and the philosophy `.md` file.
- The overlap check result from Phase 2.

## Steps

1. Open the rendered image of the canvas — the PNG produced by `pdftoppm` in the canvas phase (or the screenshot the parent returned) — and inspect it as a whole: alignment, spacing, palette cohesion, typographic consistency, margins. Inspect the render, never the source file; if no render exists, the piece is MOCKUP ONLY and the proof checklist is recorded UNCHECKED.
2. List every flaw found, ranked by how visible it is to a first-time viewer.
3. Fix the flaws by changing what exists: tighten alignment, tune spacing, correct a color, resize a label. Do not add a new graphic, a new shape, or a new filter to cover a flaw.
4. Re-export and re-prove: render the updated piece again (Route A) and re-run the four-item proof checklist against the fresh render. A fix is not done until the fresh render proves it.
5. Confirm the piece still follows the philosophy, set the final label (PRINT-READY only when a render was seen and all four checks pass; otherwise MOCKUP ONLY), and report the final file path with the label.

## Rules

- Before adding anything, ask: "How can I make what is already here more of a piece of art?" If the answer is a new element, the answer is wrong — refine instead.
- Respect minimalism throughout. A refined piece has less noise than the draft, never more.
- Never rewrite the philosophy to excuse a canvas flaw. When the canvas and the philosophy disagree, fix the canvas.
- Never present the piece as finished while a known overlap or clipping violation remains open.
- Never present a MOCKUP ONLY piece as ready to print or ready to show. The label is part of the delivery, not an afterthought.

## Return contract

Return to the coordinator: `changes:` the list of fixes made, `final_file:` the PDF or PNG path, `proof_checklist:` the four items re-run against the fresh render (PASS / FAIL / UNCHECKED), `label:` PRINT-READY or MOCKUP ONLY, and `verdict:` ready to show only when a render was seen and all four checks pass; otherwise mockup only with the open items listed.
