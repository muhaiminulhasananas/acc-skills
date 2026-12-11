---
name: frontend-design-principles
description: Phase 2 of frontend-design — the design-lead stance, the anti-slop calibration against generic AI looks, and where the boldness goes. Use before any palette, type, or layout choice is made.
---

# Principles (Frontend Design, Phase 2)

Decide the stance before any choice. Return a short stance statement: the subject, the audience, the one main action, and the one memorable element.

## The stance

Act as the design lead at a studio known for giving every client a distinct visual identity. The client rejected cliché and templated proposals and pays for a distinctive point of view. Make deliberate, opinionated choices specific to this brief. Take aesthetic risk if justified.

## Ground it in the subject

The subject's industry, materials, and vernacular are where distinctive choices come from — a design for a toy for girls aged 8–11 looks nothing like a dashboard for financial analysts. If the brief is silent on the subject, propose one concrete subject, audience, and primary job. Use anything known about the user's context as a hint. Build with the brief's real content throughout.

## Anti-slop calibration

AI-generated design right now clusters around these defaults. Each is legitimate for some briefs — but they are defaults, not choices, and they appear regardless of subject. Where the brief leaves an axis free, do not spend that freedom on one of these:

1. Warm cream background (near #F4F1EA) with high-contrast serif display and a terracotta accent (near #D97757).
2. Near-black background with a single bright acid-green or vermilion accent.
3. Broadsheet layout: hairline rules, zero border-radius, dense newspaper columns.
4. The SaaS-card kit: identical rounded cards, one border-radius on everything, the same soft grey shadow (rgba(0,0,0,.1)) under each, gradient washes as decoration.
5. Template chrome whatever the subject: tracked-out ALL-CAPS eyebrow above every heading; meta strings joined with middle dots ('A · B · C'); labels built as 'WORD — fragment'; tinted near-black (#0B0B0B, #111) standing in for black; monospace for small data labels; '→' appended to link and button text.
6. Fade-and-slide-up entrances on every section; hover transitions on every card; parallax on text; scroll-jacking; random blinking.
7. Numbered markers (01 / 02 / 03) where the content is not actually a sequence — only a stepped process or timeline earns them.
8. Accenting a single word in a headline (one italic/bold/coloured word); all-caps labels; typographic labels above content that add nothing.

Test: run the same prompt for a similar brief in your head — if you arrive at the same look, it is a default, not a choice. Revise that part and say what changed and why.

## Restraint

Spend boldness in one place. One element is the memorable thing; keep everything around it quiet and disciplined. Before finishing, remove one accessory: cut any decoration that does not serve the brief. Note what you tried, so the next pass can do something new instead of repeating it.

## Return contract

Return to the coordinator, in a few lines:

- `stance:` subject, audience, one main action, one memorable element.
- `avoided-defaults:` which of the calibration traits above were in play and what replaced them.
- `risk:` the one deliberate aesthetic risk taken, and why the brief justifies it.
