---
name: canvas-design-canvas
description: Phase 2 of canvas-design — express the design philosophy on one canvas and export it as a PDF or PNG. Use when the philosophy file exists and the piece is ready to be made.
---

# Canvas (Canvas Design, Phase 2)

Turn the philosophy into one finished page. The canvas is 90% visual design and 10% essential text.

## Inputs

- The philosophy `.md` file path, the movement name, and the subtle reference from Phase 1.
- The brief: format, size, orientation, real material.
- Any brand sheet that exists (palette, fonts).

## Steps

1. Choose the output: one single-page PDF or PNG (more pages only when the user asked for them).
2. Plan the composition from the philosophy: the dominant form, the palette, the focal element, the spatial rule. Write the plan in 5–8 lines before building.
3. Build the canvas with the artifact tools as an HTML page, using real photographs from image-search or the user's files where the philosophy calls for imagery.
4. Set the type: minimal, essential-only text; a display face for the focal words and a quiet face for labels. Use fonts available in the rendering environment.
5. Prove the piece with the render gate (main skill, "Render gate" section): export the PDF or PNG, then Route A — for a PDF, `pdftoppm -png -r 150 <file.pdf> <prefix>` and read the PNG page(s) as images; for a PNG export, read the PNG directly. Run the four-item proof checklist (layout, text overflow, contrast, print size) against the rendered image, and record each item PASS / FAIL / UNCHECKED. A FAIL means fix the canvas and re-prove; a render you never saw means UNCHECKED.
6. If Route A is inconclusive, or the user asked for a screen-accurate check, write a browser brief (artifact page URL, target size, what to screenshot) for the parent agent to run — do not run the live browser yourself — and record the verdict as pending until the screenshot returns. If the user wants an editable Canva design instead, stop and route to the Canva connector (Route C).
7. Export the final PDF or PNG, label it PRINT-READY only when a render was seen and all four checks pass; otherwise label it MOCKUP ONLY, and report its path with the label.

## Rules

- Treat the philosophy as the authority. When a layout choice and the philosophy disagree, the philosophy wins.
- Text stays sparse and visual-first. A poster for a loud event may carry larger, bolder type; a quiet piece keeps type whispered. Context decides the scale, and the scale never breaks the margins.
- Repeating patterns and perfect shapes are preferred over one-off decoration.
- Never copy an existing artist's work, a reference poster's layout, or a signature effect.
- Never invent reviews, quotes, customers, or figures. A stand-in image is labelled as one.
- When the user wants an editable Canva design instead of a finished PDF or PNG, stop and route to the Canva connector — this phase does not edit Canva designs.

## Return contract

Return to the coordinator: `canvas_file:` the PDF or PNG path, `size:` dimensions and orientation, `render_route:` A, B, C, or none, `render_proof:` the PNG path(s) actually read as images (or the browser brief handed to the parent), `proof_checklist:` layout / text overflow / contrast / print size, each PASS / FAIL / UNCHECKED, `label:` PRINT-READY or MOCKUP ONLY, and `deviations:` any place the build departed from the philosophy, with the reason.
