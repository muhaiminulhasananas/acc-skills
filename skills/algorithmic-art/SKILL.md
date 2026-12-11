---
name: algorithmic-art
description: "Use when the user wants generative or algorithmic art made with code — a flow field, particle system, recursive pattern, circle packing, interference pattern, or any piece where seeded randomness and mathematical rules produce the image; when they ask for p5.js art, an interactive art viewer with seed and parameter controls, or variations of one generative piece. Do NOT use for a single static illustration or photo-style image (use the media tools directly), for page or app UI design (use frontend-design), or to copy an existing artist's work."
---

# Algorithmic Art (Muse)

Generative art where the algorithm is the artwork: a short philosophy brief names the system, code expresses it with seeded randomness, and an interactive viewer lets the user explore seeds and parameters. The original this is built from (Anthropic's official skill) forces Anthropic branding on every piece, hands the work to "the next Claude" in two steps, and pads its philosophy with repeated craftsmanship praise. This version drops all three: the art's own palette leads, one run carries concept through delivery, and the brief stays tight enough to leave room for the code.

## The deliverable

Every run produces two things, in the workspace next to the work they belong to:

1. **`<piece>-philosophy.md`** — the movement name, the brief (3–5 short paragraphs), the system family, the palette direction, and the parameter list.
2. **One self-contained HTML artifact** — p5.js from CDN, the algorithm inline, seed navigation, parameter controls, and a Download PNG button. Built with the artifact tools so the user can open it at once.

A run that finds a philosophy file already exists reads it first and changes only what the task asks to change — a philosophy is edited, never silently rewritten.

## The loop

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Concept | `skills/concept/SKILL.md` | Name the movement, deduce the conceptual seed, write the brief, pick the system family, palette direction, and parameter list |
| 2. Generate | `skills/generate/SKILL.md` | Build the params object and the p5.js algorithm, wire the viewer from `templates/viewer.html`, deliver the artifact |
| 3. Refine | `skills/refine/SKILL.md` | Explore seed variations, tune parameters, select the best seed, export PNG, verify the artifact runs |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases run in order; each feeds the next. A subagent's "success" report is never evidence on its own — read the file it produced before the next phase starts. Skip phase 1 only when the user already gave a complete brief (system, palette, parameters all named).

## Example

**Input:** "Make a flow-field poster for ShopExample's launch — green, organic, calm."

**Output:** `shop-example-flow-philosophy.md` ("Quiet Current": particles follow layered noise, trails accumulate into density maps, green palette from slow to fast) plus one HTML artifact: 5,000 particles, noise scale and flow speed sliders, seed navigation, Download PNG. Refine picks seed 4127 after a 12-seed sweep and exports `shop-example-flow-4127.png`.

**Input:** "A recursive tree for a birthday card, gold on dark."

**Output:** `birthday-tree-philosophy.md` ("Golden Branching": recursive subdivision constrained by golden ratios, noise breaking perfect symmetry) plus one HTML artifact: branch angle and depth sliders, gold palette on a dark ground, seed navigation. Refine selects seed 88 and exports the PNG.

## Routing — what this skill does NOT do

- **A single static illustration or photo-style image** belongs to the media tools directly — no philosophy, no code, no viewer. If the user asks for "a picture of X", that is not this skill.
- **Page or app UI design** belongs to frontend-design. This skill's viewer chrome stays neutral so the art leads; frontend-design owns pages, tokens, and accessibility review.
- **Brand work** (logo, palette, voice for a product) belongs to brand-guidelines. A palette direction inside a philosophy is not a brand sheet.
- **Verifying a built web app** belongs to webapp-testing. Refine runs a smoke check on the viewer artifact and routes a full test run there when the user asks for one.
- **AI image generation never substitutes for the algorithm's output.** A still of a generative piece comes from the artifact's own Download PNG, never from an image model — the image model would replace the algorithm with a different picture.

## Rules that never bend

- **Seeded randomness always.** `randomSeed(seed)` and `noiseSeed(seed)` run before any generation. The same seed produces the identical output every time. A piece that cannot reproduce its own output is not shipped.
- **The algorithm flows from the philosophy, not from a menu.** Never pick a pattern first and fit the brief to it. If the philosophy says organic emergence, the code accumulates and grows; if it says mathematical beauty, the code uses ratios and harmonics.
- **Process over product.** The viewer exposes seeds and parameters because each run is a new piece. A static image with randomness sprinkled on top is not generative art.
- **Parameters come from the system, not from a list.** Every control answers "what quality of this system can change?" — counts, scales, probabilities, ratios, angles, thresholds. A slider with no effect on the system is removed.
- **Original work only.** Never copy an existing artist's piece, palette, or signature effect. References set a bar for quality; the algorithm itself is new.
- **Performance is part of the piece.** A viewer that stutters at its default settings is a failed piece — reduce particle counts or pre-calculate before shipping.
- **A code read is never a pass.** The artifact must be opened and seen running (canvas renders, controls respond) before the run is called done. If it cannot be opened, the report says COULD NOT VERIFY.

## What this skill is not

- It does not make static illustrations, photographs, or AI-generated images — that is the media tools.
- It does not design pages, apps, or brand systems — that is frontend-design and brand-guidelines.
- It does not apply Anthropic's branding to anything. The original's palette and Poppins/Lora pairing are a reference example of a complete spec, never the default for the user's art.
- It does not copy an existing artist's work, and it does not pad a brief with repeated praise to sound masterful — the code carries the quality.
