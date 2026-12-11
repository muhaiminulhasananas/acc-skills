---
name: hyperframes-cli-check
description: "Use when a HyperFrames composition needs verifying — after the first HTML pass, after any structural change, and before every preview or render: run lint for fast feedback, check as the required gate, verify motion intent with sidecars, and look at the actual pixels with snapshot and zoom. Do NOT use to edit the timeline or render — check only verifies. Phase 2 of hyperframes-cli — runs after any edit and before every preview or render."
---

# Check (HyperFrames CLI, Phase 2)

Prove the composition is correct before anyone watches it. `lint` is the fast iteration aid; `check` is the gate; `snapshot` is how you see the video. A code read is never a PASS.

## Steps

1. **Run `lint` after the first HTML pass and after structural changes.** Run `npx hyperframes lint` (add `--json` for agent output, `--verbose` for info-level findings). It lints `index.html` and all files in `compositions/`: errors must be fixed, warnings should be fixed. It catches a missing `data-composition-id`, overlapping tracks on the same `data-track-index`, unregistered timelines, and GSAP/CSS transform conflicts. Do not chain a redundant standalone `lint` immediately before `check` — `check` reruns the linter.
2. **Run `check --json` as the required gate.** Run `npx hyperframes check --json` — never through `npm run` (a tool timeout's SIGTERM ends npm at once, while `check` goes on and saves its report to the file it names on stderr, under `.hyperframes/artifacts/checks/`). It runs the linter first, then audits runtime (console errors, unhandled exceptions, failed requests, HTTP 4xx/5xx), layout (overflow, clipping, overlaps, occlusion), motion (sidecar assertions), contrast (WCAG AA, failures are errors with a `suggestedColor`), craft (warnings only), and audio (unreadable or missing audio sources are errors). If `browserSkipped` is `true`, the layout, motion, and contrast sections are empty, not clean — the browser never ran, so nothing was verified.
3. **Fix every error, in priority order.** Apply contrast failures from the finding's `suggestedColor` (nearest compliant color in the right direction; thresholds 4.5:1 normal text, 3:1 large text). Mark intentional layering with the escape hatches (`data-layout-allow-overflow`, `data-layout-allow-overlap`, `data-layout-allow-occlusion`, `data-layout-allow-caption-zone`, `data-layout-ignore`, `data-hold`) and re-run — never silently ignore a finding. A dynamic issue seen at a single sample is info, never gating; a held issue gates. A 3 s+ composition with no visible change fails `sweep_static` — spread the reveal or give the hold a real next action; never bolt on a slow drift or blinking caret to appease the check.
4. **Verify motion intent with a `*.motion.json` sidecar.** Drop the sidecar next to the composition (matching the HTML basename when several compositions share a directory); `check` discovers it automatically. Assert what the motion is supposed to do: `appearsBy` (visible by `bySec`), `before` (a appears strictly before b), `staysInFrame` (box never leaves the canvas once visible), `keepsMoving` (no fully-static window over `maxStaticSec`, default 2 s; the final 3 s never count). Findings are errors by default; a selector that matches nothing fails loudly as `motion_selector_missing`.
5. **Look at the actual pixels with `snapshot`.** Run `npx hyperframes snapshot` (5 key frames as PNG under `.hyperframes/artifacts/snapshots/`) and read the PNGs — that is how you see the video. Snapshot a midpoint of every scene when sub-compositions exist; a tiny unstyled content block or a missing hero is a mount defect. Use `--at <t,…>`, `--range START,END`, or `--composition <id>` to target frames, `--review` for a beat sheet with seam strips and a phone-size sheet, and `--zoom "<selector>"` (or `--zoom "x,y,w,h"`) to crop a reported finding at high density. A selector matching nothing is a loud error, not a silent full-frame fallback.
6. **Compare variants with `compare` and `grade-compare` when asked.** Run `npx hyperframes compare <path-a> <path-b> --at <seconds> --labels baseline,candidate --out compare.png` (at most 16 variants) for baseline-vs-candidate checks, and `grade-compare --for frame.png --grades grades.json` (or `--luts a.cube,b.cube`) to pick a color grade. Both are review surfaces, not quality gates — inspect the generated image; command success is not visual approval.

## Example

**Input:** "Check this composition — the title looks wrong at 2 seconds."

**Output:** `lint` run first, then `check --json --snapshots`; the finding returned with selector, file, bbox, and sample time (`content_overlap` on `#cta` at 2.1 s); `snapshot --zoom "#cta"` read to confirm the defect in pixels; the fix applied (or the intentional layering marked with `data-layout-allow-overlap`); `check` re-run until it passes.

**Input:** "Verify the entrance animation actually fires."

**Output:** A `*.motion.json` sidecar written (`appearsBy` for the headline by 0.5 s, `before` headline-then-CTA, `staysInFrame` for the cards); `check` run; a `motion_appears_late` finding returned with the exact sample time instead of an eyeballed guess.

## Return contract

Return to the coordinator: `lint` verdict (errors / warnings), `check --json` verdict (`ok` true/false, `browserSkipped` true/false), every finding with selector, file, bbox, and sample time, the snapshots read (paths + what they showed), and the list of fixes applied or escape hatches marked. If `browserSkipped` is true, say so explicitly — nothing was verified.

## Rules that never bend

- **Run `check` directly, never through `npm run`.** A timeout must not lose the report.
- **A code read is never a PASS.** Snapshots are read; findings carry sample times.
- **Contrast failures are errors.** Apply the `suggestedColor` or adjust within the palette family, then re-run.
- **Never bolt on motion to appease `check`.** A slow drift or blinking caret is not a fix.
- **`validate`, `inspect`, and `layout` are deprecated aliases of `check`.** Do not run them.
