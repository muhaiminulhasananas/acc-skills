---
name: algorithmic-art-refine
description: "Use when a generative piece exists and needs choosing — explore seed variations, tune parameters, select the best seed, export the PNG, and verify the artifact runs. Phase 3 of algorithmic-art; runs last."
---

# Refine (Algorithmic Art, Phase 3)

A generative piece is not finished when the code runs — it is finished when the best version of it has been found and kept. This phase explores the seed space, tunes what is weak, and selects.

## Inputs

- The viewer artifact from phase 2 — open it; never judge a piece from its code.
- The `<piece>-philosophy.md` — the brief the selection must still honor.

## Steps

1. **Sweep seeds.** Step through at least 12 seeds (Prev/Next, or a preset list) and note, per seed, one line: what works and what fails. Keep the sweep inside the artifact — no new files for seeds that lose.
2. **Name the failures.** For the seeds that fail, say exactly what fails: empty corners, muddy color, a clump that dominates, trails that vanish. A vague failure ("looks off") is not a finding — open the artifact again and point at the region.
3. **Tune one parameter at a time.** Change a single parameter, regenerate the same seed, and compare. When a change fixes the named failure without breaking what worked, keep it; when it breaks something else, revert it and record the trade-off.
4. **Select the best seed.** Pick the seed that best honors the philosophy and has the fewest failures. Record the seed number and one line on why it won.
5. **Export the PNG.** Use the artifact's Download PNG at the selected seed and save it as `<piece>-<seed>.png` in the workspace. The PNG is the kept piece; the artifact stays the living version.
6. **Verify the artifact runs.** Confirm the canvas renders, seed controls respond, and every parameter control changes the image. If a full test run is needed, route it to webapp-testing — this phase runs a smoke check, not a full suite. If the artifact cannot be opened, report COULD NOT VERIFY and name the blocker.

## Return contract

Return to the coordinator:

- `selected_seed:` the winning seed number and one line on why it won.
- `sweep:` the seed list explored with one line per seed (keep / reject + reason).
- `tuned:` parameters changed, old value → new value, and the failure each change fixed.
- `export:` the PNG path, or NONE when no export was requested.
- `verification:` RENDERS or COULD NOT VERIFY, with the evidence or the blocker.

## Example

**Input:** the ShopExample flow-field artifact, default seed 12345.

**Output:** 12-seed sweep. Seeds 12345–12349 rejected (trails too faint at the top edge); seed 4127 selected — dense center, bright gold fast-particle accents, calm edges. Tuned: trailLength 8 → 12 (fixes faint trails), particleCount 5000 → 6500 (fills the top edge). Export: `shop-example-flow-4127.png`. Verification: RENDERS — canvas, seed navigation, and all four sliders respond.

## Rules

- **Judge the image, never the code.** A parameter that reads well in code and looks wrong on canvas is wrong.
- **One change, one comparison.** Two changes at once leave the cause unknown — revert and redo them singly.
- **The philosophy decides ties.** When two seeds are close, the one closer to the brief wins, not the flashier one.
- **Never ship a piece that was not opened.** A PNG exported from code that was never seen running is not a delivered piece.
