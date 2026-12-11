---
name: brand-guidelines-color-type
description: Use when a brand sheet needs its colors and fonts, or when an existing palette needs fixing — Phase 2 of brand-guidelines: define the brand's canonical color palette (roles, hex values, contrast-checked pairs) and typography (heading and body fonts, fallbacks, scale, hierarchy), and hand the result to frontend-design as tokens. Do NOT use for per-page token systems or layout (use frontend-design system) or for choosing a palette for a single page with no brand behind it.
---

# Color & Type (Brand Guidelines, Phase 2)

Decide the brand's canonical colors and fonts. These are the brand's own decisions — frontend-design later turns them into per-page tokens, but it never re-decides them.

## Inputs

- The identity section of `brand-sheet.md` (read it first — the palette and fonts must fit the personality, not fight it).
- Any colors or fonts the user already uses. Existing choices are kept unless they fail a rule below, and a kept choice is noted as kept, not re-decided.

## Steps

1. **Build the palette.** One primary, one secondary, one accent, three neutrals (dark, mid, light), one success and one error color. Each entry: role, hex, and where it is used (e.g. "primary — buttons and links, never body text on light").
2. **Check every text/background pair for contrast.** Body text pairs must pass WCAG AA 4.5:1, large text 3:1. State the ratio for each pair in the sheet. A pair that fails is revised now — never shipped with a note saying it fails.
3. **Ground the palette in the subject.** Say in one line per color why this hue fits this brand's industry and audience. A color defended only by "looks nice" is replaced.
4. **Choose the type.** One heading font, one body font, each with a system fallback (e.g. "Inter, system-ui, sans-serif"). Both must be actually available where the brand is used — Google Fonts or system fonts, never a font the user's stack cannot load. If the brand needs Bengali text, the body font must support Bengali (e.g. Noto Sans Bengali / Hind Siliguri) — a Latin-only body font for a Bengali brand is a failure, not a choice.
5. **Set the scale and hierarchy.** Heading sizes for H1–H3, body size, line-height, and the rule for when a heading drops a level. Write it as numbers, not adjectives.
6. **Write the section into `brand-sheet.md`.** Sections 2 (Color) and 3 (Type), with contrast ratios. Then append a **Tokens handoff** block: the palette and fonts as named tokens (`color-primary`, `font-heading`, …) in the exact format frontend-design's `system` phase consumes — so the handoff needs no re-typing.

## Return contract

Return to the coordinator:

- `palette:` role, hex, use, and contrast ratio per text/background pair.
- `type:` heading font + fallback, body font + fallback, scale numbers, hierarchy rule.
- `handoff:` the tokens block as written into the sheet, ready for frontend-design.
- `sheet_updated:` the path to `brand-sheet.md` and which lines changed.

## Rules

- Never copy another brand's palette or type pairing. A reference is a quality bar, not a source.
- Never ship a failing contrast pair. A palette that fails AA is revised, not documented as failing.
- Never choose a font the brand's stack cannot load, and never choose a Latin-only body font for a brand that writes Bengali.
- Do not build the per-page token system here — that is frontend-design `system`. This phase decides the canonical values and hands them over.
