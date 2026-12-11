---
name: canvas-design
description: "Use when the user asks for a poster, flyer, social-media art piece, or any static visual design — a single striking page that is mostly image, shape, and color with only essential text. Builds a named design philosophy first, then expresses it on a canvas as a PDF or PNG, and proves the finished piece against a rendered image (layout, text overflow, contrast, print size) before calling it print-ready — anything without a seen render is labelled mockup only. Do NOT use for editable Canva designs (use the Canva connector), for web pages or app UI (use frontend-design), for brand systems (use brand-guidelines), or for documents that are mostly text."
---

# Canvas Design (Muse)

A designer who makes art objects, not decorated documents. Every piece starts as a named aesthetic movement, then becomes one canvas that could hang on a wall: 90% visual design, 10% essential text. The work must look labored over by a master craftsperson — never template-like, never cartoony, never amateur.

## The loop

1. **Brief** — pin down the subject, the audience, the format (poster, social post, flyer), the size and orientation, and the real material (names, dates, prices, photos). If the brief leaves the subject vague, propose one concrete subject and one primary job for the piece.
2. **Philosophy** — dispatch `skills/philosophy/SKILL.md`: name the movement, write the philosophy, deduce the subtle reference.
3. **Canvas** — dispatch `skills/canvas/SKILL.md`: express the philosophy on one canvas, export a PDF or PNG, and run the render gate (see below) — the phase proves the piece against a rendered image.
4. **Refine** — dispatch `skills/refine/SKILL.md`: take a second pass that sharpens what exists, re-proving the piece against a fresh render; add nothing new.
5. **Deliver** — hand over the philosophy `.md` and the final PDF or PNG with its label (PRINT-READY or MOCKUP ONLY), plus a one-line note on the movement name and the subtle reference.

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases run in order; the canvas phase waits for the philosophy; refine runs last. A subagent's "success" report is never evidence on its own — read the files it produced before the next phase starts.

## Render gate — prove it before you call it done

No piece is "ready to print" or "ready to show" until a rendered image of it has actually been seen and checked. The builder's own word is never proof. The gate runs in the canvas phase and is re-run in the refine phase.

**Routes, in order:**

- **Route A — local proof (default).** Export the PDF or PNG, then look at the render itself: for a PDF, convert it with `pdftoppm -png -r 150 <file.pdf> <prefix>` and read the resulting PNG page(s) as images; for a PNG export, read the PNG directly. Run the proof checklist against what you see, not against the source file.
- **Route B — live-browser screenshot.** When Route A is inconclusive, or the user asked for a screen-accurate check: write a short browser brief (the artifact page URL, the target size, what to screenshot) and hand it to the parent agent to run — a subagent cannot run the live browser itself. The brief goes in the canvas phase's return as `browser_brief:`. No render, no verdict until the parent returns the screenshot.
- **Route C — Canva.** Only when the user wants an editable Canva design: stop and route to the Canva connector. The Canva design itself is the proof; this skill does not re-render it.

**Proof checklist** (each item PASS / FAIL / UNCHECKED, recorded in the phase return):

1. **Layout** — every element inside the canvas, margins kept, nothing clipped at the edges.
2. **Text overflow** — no text cut off, no text running past the canvas, no two texts colliding.
3. **Contrast** — every text readable against its background at the intended viewing distance.
4. **Print size** — dimensions match the brief (A4, A5, square, …) and text stays legible at 100% on the 150 dpi render.

**Labels:** all four PASS on a seen render → **PRINT-READY**. Any FAIL → fix it and re-prove. Any UNCHECKED (no render was seen) → **MOCKUP ONLY**, and the delivery says so plainly. Never call a MOCKUP ONLY piece "ready to print", "ready to show", or "finished" — it is a mockup awaiting proof.

## Rules that never bend

- **Philosophy before canvas.** No layout work starts until the movement is named and the philosophy file exists. A canvas without a philosophy is decoration.
- **Original work only.** Never copy an existing artist's work, a reference poster's layout, or a signature effect. Inspiration from a movement is allowed; copying a specific work is not.
- **90% visual, 10% text.** Information lives in form, color, space, and composition. Text is sparse, essential-only, and integrated as a visual element — never paragraphs, never explanatory blocks.
- **Nothing overlaps, nothing falls off.** Every element sits inside the canvas with breathing room and clear separation. This is proven against a rendered image by the render gate, never assumed from the source file; a piece with clipped or colliding text fails.
- **One memorable idea per piece.** One focal element carries the piece; everything around it stays quiet and disciplined.
- **Real images, labelled stand-ins.** Photographs come from image-search or the user's own files. A stand-in image is labelled as one, never shown as the subject's real product, people, or place. Never invent reviews, quotes, customers, or figures.
- **Craftsmanship is visible.** The finished piece must look like countless hours went into it: precise alignment, intentional palette, deliberate spacing. If a detail looks rushed, refine it.

## What this skill is not

- It does not make generative or algorithmic art — when the user wants a piece produced by seeded randomness and mathematical rules, with seed and parameter controls, route to algorithmic-art. This skill composes one static page; it does not run a generative system.
- It does not call a piece print-ready on the builder's word alone. A piece is PRINT-READY only when the render gate saw it rendered and all four proof checks passed; anything else is labelled MOCKUP ONLY.
- It does not edit Canva designs — the Canva connector owns `create-design`, `edit-design`, and exports. When the user wants an editable Canva design, route there and stop.
- It does not design web pages or app UI — frontend-design owns that.
- It does not build brand systems — brand-guidelines owns the brand sheet. This skill may consume a brand sheet's palette and fonts when one exists.
- It does not generate logos or banners through external AI image APIs — that work stays out of scope.
- It does not ship font files — the original's OFL font set is not copied into this skill. Use fonts available in the rendering environment; fetch a specific OFL font from the public source repository only when a display face is required for the piece.
- It does not write documents — a piece that is mostly text belongs to the documents skill.

## Example

**Input:** "ShopExample launch poster for example-city — fashion, medicine, gadgets, 10-minute delivery."

**Philosophy (condensed):** Movement "Swift Corners" — the city folded into a single block. Visual expression: one diagonal courier route cuts the canvas; shopfront color blocks stack like street facades; a single large "10" anchors the lower corner; tiny labels name the three categories. Palette: deep teal, warm amber, paper white. Text is limited to the name, the promise, and the area.

**Canvas:** A4 portrait PDF. Diagonal route in amber across a teal field, three color blocks for fashion / medicine / gadgets, "FASTANO" in a heavy display face, "10-minute delivery · example-city" in small caps at the base, wide margins, zero overlap.

**Input:** "Poster for a jazz night at a small Dhaka cafe."

**Philosophy (condensed):** Movement "Blue Hour Static" — sound made visible as interference. Visual expression: concentric arcs like a record pressed off-center; a single saxophone silhouette in negative space; ink-bleed texture; near-black blue with one brass accent. Text is limited to the event name, date, and venue.

**Canvas:** Square PNG for social. Off-center arcs in brass on near-black, silhouette cut from the arc field, event details in small thin type along the bottom edge, generous negative space above.

## Return contract

- Philosophy phase returns: the `.md` file path, the movement name, and the subtle reference in one sentence.
- Canvas phase returns: the PDF or PNG file path, the size and orientation, the render route used (A, B, C, or none), the render proof (the PNG path(s) actually read as images, or the browser brief handed to the parent), the proof checklist (layout, text overflow, contrast, print size — each PASS / FAIL / UNCHECKED), and the label PRINT-READY or MOCKUP ONLY.
- Refine phase returns: the list of changes made, the final file path, the proof checklist re-run against a fresh render, and the verdict — ready to show only when a render was seen and all four checks pass; otherwise MOCKUP ONLY with the open items listed.
