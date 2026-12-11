---
name: design-system
description: Generate a design system from an existing codebase or audit one for visual consistency — extract tokens (colour, type, spacing, radius, shadow) into JSON + CSS custom properties with rationale and a preview, score the UI across ten dimensions, and flag generic template-looking patterns. Use when starting a design system, auditing before a redesign, or reviewing styling-heavy changes.
---

# Design System — Generate & Audit

A design system is a set of decisions made once so they stop being remade per screen. This skill has three modes; pick by intent, not by habit.

## Mode 1: Generate from what exists

1. **Inventory before inventing.** Scan stylesheets, Tailwind config, styled-components, and component code. Extract actual values in use: colours, font sizes/weights, spacing, radii, shadows, breakpoints — with usage counts.
2. **Cluster ruthlessly.** Fourteen near-identical greys are three greys plus drift. Propose a token scale (e.g. 4px spacing base, a type ramp, semantic colour roles: surface/text/accent/danger) and show what collapses into what.
3. **Name by role, not appearance** (`--color-text-muted`, not `--grey-500` at usage sites) so dark mode and rebrands are token swaps.
4. **Emit artifacts:** `design-tokens.json` (source of truth), CSS custom properties generated from it, `DESIGN.md` recording rationale per decision, and a self-contained HTML preview rendering swatches, type ramp, spacing, and core components in light/dark.
5. **Migration path:** list the highest-traffic files to convert first; a token file nobody adopts is documentation, not a system.

Reference competitors for inspiration only where the user asks — copying a competitor's palette wholesale is neither design nor differentiation.

## Mode 2: Visual audit (score 0–10 each, evidence required)

1. Colour consistency — palette vs stray hex values
2. Typography hierarchy — clear, monotonic scale
3. Spacing rhythm — one scale vs arbitrary values
4. Component consistency — same element, same look everywhere
5. Responsive behaviour — fluid at breakpoints, no overflow/orphans
6. Dark mode completeness — every surface, not just the hero
7. Motion — purposeful, respects reduced-motion
8. Accessibility — contrast ratios, visible focus, touch targets ≥44px
9. Information density — scannable, not cluttered or cavernous
10. Polish — hover/active/loading/empty/error states exist

Every score cites concrete `file:line` examples and a fix. A score without evidence is an opinion; the audit's value is the fix list ordered by user impact ÷ effort.

## Mode 3: Generic-look detection

Flag patterns that signal unconsidered defaults: gradient on everything, purple-to-blue hero, glassmorphism cards without purpose, uniform oversized radii, scroll animations on every block, centred hero over stock gradient, personality-free font stack. For each hit, say what decision would replace the default — detection without an alternative is just criticism.

## Verification gate

- Tokens in JSON and CSS match (generated, not hand-synced).
- Preview renders all tokens/components in both themes without console errors.
- Contrast pairs used for text meet WCAG AA (4.5:1 body, 3:1 large).
- Audit fixes reference real locations; re-audit after fixes shows score movement or explains why not.

## Pitfalls

Designing tokens in a vacuum then forcing the codebase into them · naming by appearance · auditing screenshots without reading code (or vice versa) · ten-dimension scores averaged into a meaningless single number · preview page that drifts from the tokens it previews.
