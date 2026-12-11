---
name: algorithmic-art-generate
description: "Use when turning a philosophy brief into working code — build the params object and the p5.js algorithm, wire the interactive viewer from the template, and deliver the artifact. Phase 2 of algorithmic-art; runs after concept and feeds refine."
---

# Generate (Algorithmic Art, Phase 2)

Express the philosophy in code. The brief dictates what gets built; this phase decides how it runs, how it is controlled, and how the user opens it.

## Inputs

- The `<piece>-philosophy.md` from phase 1 — read it in full before writing any code.
- `templates/viewer.html` — the viewer shell; read it before writing the artifact.
- `templates/generator_template.js` — structure and principles reference.

## Steps

1. **Read the philosophy and list the build facts.** System family, palette with roles, parameter table with ranges and defaults, default seed. If any of these is missing, stop and ask the coordinator for the concept phase output — never invent a parameter the brief did not name.
2. **Build the params object.** One object, all tunable parameters, seed included. Keep the exact names from the philosophy so the controls and the code never drift apart.
3. **Write the p5.js algorithm.** Seeded randomness first (`randomSeed(seed)`, `noiseSeed(seed)`), then the system: setup creates the initial state, draw advances it. Static pieces generate in setup and call `noLoop()`; animated pieces advance one frame at a time. Keep update logic separate from display logic; keep classes small (one entity type per class).
4. **Build the viewer artifact from `templates/viewer.html`.** Start from the shell file, never from scratch. Keep the FIXED sections exactly as marked (seed navigation, actions, layout); replace only the VARIABLE sections (the algorithm, the params object, the parameter controls, the colors section when the art needs color pickers). Build it with the artifact tools so the user can open it at once.
5. **Wire every control.** Each parameter in the philosophy gets one control (slider for numbers, color picker for palette colors). Changing a control updates the value display and regenerates or redraws. Reset restores the defaults from the philosophy. Download PNG saves the canvas at the current seed.
6. **Check the artifact loads.** Open the artifact and confirm the canvas renders and the seed controls respond. If it cannot be opened, report COULD NOT VERIFY and say what blocked the check — a code read is never a pass.

## Return contract

Return to the coordinator:

- `artifact:` the artifact path or identifier of the delivered viewer.
- `params:` the parameter table as built (name, range, default) — identical to the philosophy table.
- `default_seed:` the seed the artifact opens with.
- `verification:` RENDERS or COULD NOT VERIFY, with the evidence (what was seen) or the blocker.

## Example

**Input:** `shop-example-flow-philosophy.md` — "Quiet Current", flow field, 5,000 particles, green palette.

**Output:** one HTML artifact. `params` holds seed 12345, particleCount 5000, flowSpeed 0.5, noiseScale 0.005, trailLength 8, palette `['#4ade80', '#a7f3d0', '#facc15']`. Particles follow a layered-noise vector field; trails fade over `trailLength` frames; fast particles draw in accent gold. Sidebar shows seed navigation, four sliders, three color pickers, Regenerate / Reset / Download PNG. Verification: RENDERS — canvas shows green trails on the dark ground, seed Next advances the field.

## Rules

- **Seeded randomness always.** `randomSeed(seed)` and `noiseSeed(seed)` run before any generation, in `setup` and in every regeneration path. Same seed, identical output.
- **The shell is the starting point.** Never rebuild the viewer from scratch; never change the FIXED sections of the template.
- **Every control does something.** A slider with no effect on the system is removed, not shipped.
- **Performance is part of the piece.** If the default settings stutter, reduce counts or pre-calculate before shipping — never ship a viewer that lags at its defaults.
- **Never substitute an AI-generated image for the algorithm's output.** The picture comes from the code running, not from an image model.
