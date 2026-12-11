---
name: frontend-design-system
description: Phase 3 of frontend-design — the token system: color palette dealt for the trade, typefaces and scale, spacing and radius. Use after principles, before layout.
---

# System (Frontend Design, Phase 3)

One compact token system: color, type, spacing, radius. Everything built later uses these tokens and nothing else. Return the tokens as a `:root` block plus a one-sentence rationale per axis.

## Color — deal, never choose by taste

Propose three palettes made for the trade, then take the first — the next only when the first clashes with the client's own logo or photographs. Never violet or lavender in the page's own design (a real third-party logo keeps its own colours).

- **Base:** 4–6 named hex values — ground, surface, ink, muted, accent, and one supporting tone. Flat grounds on non-tech pages; one contrasting ground per section at most.
- **Fit the trade:** the palette's reason comes from the subject — a bakery's warmth, a fintech's restraint, a clinic's calm. Write one sentence on why it fits.
- **Client colours win:** the client's own colours (a logo, a painted shopfront) replace a dealt palette instead of competing with it.
- **Dark pages, dark heroes, and shader grounds are tech only** (software, gaming, hardware, fintech). Every other kind stays on photographs, flat colour, and type.
- **Semantic tokens:** components use `--color-accent`, `--color-surface`, never raw hex. One accent does the work; a second accent needs a reason.

## Type — one or two families, clearly distinct

- **Families:** one family, or two that are clearly distinct (never two near-identical sans-serifs). Choose deliberately, not the default family you would reach for on any other project. Type carries the page's personality.
- **Scale:** a clear scale with intentional weights, widths, and spacing (Elements of Typographic Style as the guide). Headline type is an active part of the design, not a neutral delivery vehicle.
- **Line length:** under 80 characters; serif body may run slightly longer with slightly more line-height than sans. Base 16px, line-height ~1.5; body text never under 12px.
- **Pairing rules:** a display face earns its place by being unmistakable; body text earns its by being invisible. If the pairing does not pass the "would I recognise this page from its type alone" test, deal again.

## Spacing and radius

- **Spacing:** one scale (e.g. 8 / 16 / 24 / 48 / 96). Spacious for marketing pages, dense for dashboards — set it from the kind, not from habit.
- **Radius:** one scale, one value per hierarchy. Sharp for fintech and developer tools, soft by default, round for consumer apps, square on a place (cafe, shop, guesthouse). Never one radius on everything regardless of hierarchy.
- **Shadows:** one soft shadow at most, used sparingly — never the same grey wash under every card.

## Layout concept

Before building, sketch the layout in one-sentence prose plus a short ASCII wireframe: alignment (left / centre / justified), the hero treatment, and how sections stack. Compare two concepts and keep the one that is specific to this brief.

## Return contract

Return to the coordinator:

- `tokens:` the `:root` block (color, type, spacing, radius).
- `rationale:` one sentence per axis — why this palette, why these faces, why this radius.
- `layout-concept:` prose + ASCII wireframe, alignment stated.
