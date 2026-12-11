---
name: frontend-design-review
description: Phase 7 of frontend-design — the accessibility and quality gate: contrast, keyboard, responsive widths, motion, and a pre-delivery checklist. Use last, after the build, before delivering.
---

# Review (Frontend Design, Phase 7)

The gate. Run it after the build and before delivering. Every FAIL is fixed or waived with a written reason — never fixed by hiding it. Return the gate line first (`GATE: PASS` or `GATE: OPEN` with the open items), then the findings.

## Accessibility — the quality floor

- **Contrast:** text contrast 4.5:1 (3:1 for large text). No gray-on-gray. Accessible colour pairs in dark mode too.
- **Keyboard:** every control named and reachable; visible focus ring that never hides under the header; headings one level at a time; no tabindex above 0; skip link first in Tab order; menu button announces its state.
- **Images and forms:** alt on pictures; visible field labels; errors under their own field.
- **Touch:** every link and control outside running text at least 44px tall, 8px from the next target.
- **Motion:** under reduced motion everything rests and nothing stays hidden; anything moving past 5 s has a pause button.

## Layout and visuals

- **First screen:** says what is sold, for whom or where, with one hard fact; the hero fills it alone at every width; its main button sits inside it.
- **One section per screen; equal edges:** no neighbour's heading or picture in a section's tile; nothing sparse or half empty; every block on the wrap lines; no sideways scroll at any width.
- **Every visual draws** at 1440, 1024, 768, and 390 — never an empty ground, never a broken image. No caption under any visual; credits in one footer line.
- **The right things for the kind:** outside tech, no effect ground, print, or scene; the product big and whole in at most three sections, a new picture each; no fact twice.
- **One system:** one button pair, one card style, one radius scale, one link look, one heading scale; two boxes deep at most.
- **Responsive:** sections stay on their screens at 820, 768, 390, and 320; on a phone a section is at least its screens and grows with what it holds; one column at 390, buttons full width, full-screen menu; nothing past the screen at 320.

## Copy and links

Headings name things; buttons are a verb and an object; one action twice a screen at most. Every link lands; forms send; a confirmation only after a real send. No slop word, stock line, leftover, or device used as a tic. Assumed facts marked, never an open-now line from them.

## Performance

No layout shift; images sized and lazy-loaded where below the fold; at most one heavy effect. Fast is part of the design, not a later fix.

## Self-critique — your eyes

Look at the result beside the figma.com and x.ai bar: it reads as a professional company site. Nothing tilted, staggered, cut, or overlapping. The hero is the work, not a mood. Before finishing, remove one accessory — one decoration that does not serve the brief. If the same look would come out of the same prompt for a similar brief, it is a default: say so and change it.

## Muse adaptation

The originals check with headless-Chrome scripts and a scripted gate; Muse has none of those. The gate here is this checklist plus a visual look at the built artifact's preview at desktop and phone widths. Say plainly what could not be checked (e.g. a real browser's keyboard flow) instead of claiming it passed.

## Return contract

Return to the coordinator:

- `gate:` PASS or OPEN, with the open items listed.
- `findings:` every FAIL with its fix, and every waiver with its reason.
- `uncheckable:` what could not be verified in this environment.
- `verdict:` one line — does it read as a professional company site, and what one thing would you still change?
