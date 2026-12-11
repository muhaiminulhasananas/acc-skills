---
name: algorithmic-art-concept
description: "Use when starting a generative art piece — name the movement, deduce the conceptual seed, write the philosophy brief, and pick the system family, palette direction, and parameter list. Phase 1 of algorithmic-art; runs first and feeds generate."
---

# Concept (Algorithmic Art, Phase 1)

Turn the user's request into a philosophy brief tight enough to guide code and loose enough to leave the code room to surprise. The brief is the piece's DNA: everything later must trace back to it.

## Inputs

- The user's request, in their own words.
- An existing `<piece>-philosophy.md`, when one exists — read it first and change only what the task asks to change.

## Steps

1. **Read the request and name what it wants.** Pull out the aesthetic (calm, chaotic, geometric, organic), the mood, and any subject the art must carry. Write one line: what the piece feels like when it works.
2. **Deduce the conceptual seed.** Find the subtle reference embedded in the request — a place, a memory, a number, a story — and weave it into parameters and behavior, never as a label on the image. Someone who knows the reference feels it; everyone else sees a strong composition.
3. **Name the movement (1–2 words).** Examples: "Quiet Current", "Golden Branching", "Field Dynamics". The name carries the philosophy in miniature.
4. **Write the brief (3–5 short paragraphs).** Cover, once each: the computational process, the noise or randomness pattern, the particle or element behavior, the temporal evolution, and the parametric variation. Say how beauty emerges from the system running — never repeat the same point in a second paragraph.
5. **Pick the system family.** Choose the family the brief demands — flow field, particle system, recursive subdivision, circle packing / Voronoi, interference / harmonics, grid distortion — and write one line on why this family and not the others.
6. **Fix the palette direction and the parameter list.** Name the palette (2–4 colors with roles: ground, primary, secondary, accent) and list every tunable parameter with its range and default. Every parameter answers "what quality of this system can change?" — counts, scales, probabilities, ratios, angles, thresholds.
7. **Write `<piece>-philosophy.md`.** Sections, in order: movement name, the brief, the conceptual seed (one line, plain), the system family, the palette, the parameter table. Stop there — code belongs to phase 2.

## Return contract

Return to the coordinator:

- `philosophy_file:` the path of the philosophy file written.
- `movement:` the 1–2 word name.
- `system_family:` the chosen family plus one line of reasoning.
- `palette:` the colors with roles.
- `parameters:` the table (name, range, default) — the generate phase builds exactly these controls, no more, no fewer.

## Example

**Input:** "Make a flow-field poster for ShopExample's launch — green, organic, calm."

**Output:** `shop-example-flow-philosophy.md`. Movement: "Quiet Current". Brief: particles follow layered noise fields; trails accumulate into density maps; fast particles burn bright, slow ones fade; the field runs until equilibrium. Conceptual seed: the delivery routes of Dhaka at dawn — many small paths converging. System family: flow field, because the brief is about invisible forces made visible through traces. Palette: deep green ground `#0e2a1d`, primary `#4ade80`, secondary `#a7f3d0`, accent `#facc15` for fast particles. Parameters: particleCount 1000–10000 (5000), flowSpeed 0.1–2.0 (0.5), noiseScale 0.001–0.02 (0.005), trailLength 2–20 (8).

## Rules

- **One mention per idea.** A concept repeated in two paragraphs is a concept cut from one of them.
- **The seed stays subtle.** If the reference needs explaining on the image, it is too loud — move it deeper into the parameters.
- **No praise padding.** Never write that the algorithm took countless hours or comes from a master. The code carries the quality; the brief carries the idea.
- **Original work only.** A reference artist's piece, palette, or signature effect is never copied. References set a bar, not a source.
