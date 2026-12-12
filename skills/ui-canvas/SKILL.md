---
name: ui-canvas
description: "Preview a UI component as an editable local mockup before building it for real: the human moves, resizes, retexts, and restyles elements in a browser canvas across mobile/desktop viewports, chats feedback, then clicks Save and Finish; you port the exported markup into the production component. Use to approve a visual change before committing to a rebuild."
---

# UI Canvas

Rebuilding a component to discover the spacing feels wrong is an expensive loop. This skill shortens it: mock the component as standalone HTML, let the human manipulate it directly, and only write production code once the look is approved.

## When it fits

Visual questions — layout, hierarchy, color, copy placement, responsive behavior — where the human's eye is the spec. It does not fit behavior-heavy work (state machines, data fetching, animation timing); mock those in the real stack.

## Workflow

1. **Write the mockup.** One self-contained HTML file (e.g. `.claude/previews/pricing-card.html`) with inline CSS. Use the project's real design tokens — read them from the codebase (`tokens.css`, theme file, Tailwind config) and reference the same values, so approval of the mockup means approval of something buildable. Use realistic content lengths: the longest plausible headline, real-ish prices, an empty state if one exists. Lorem ipsum hides overflow bugs.
2. **Open and listen.** Serve/open the canvas and wait for structured feedback events rather than polling the human in chat. Feedback arrives as items: direct edits (element moved, text changed, style adjusted), chat messages anchored to a selector, viewport switches.
3. **Respond in the mockup.** Apply chat feedback to the HTML file and let the human see the change in place. Each round stays in the cheap medium. If a request can't be represented in static HTML (hover physics, real data), say so and note it for the production pass instead of faking it.
4. **Finish.** When the human clicks Save and Finish, read the exported edited markup. That export — not your memory of the conversation — is the spec. Port it into the real component: same structure, spacing, and tokens, expressed in the project's framework and conventions. Then show the production result (screenshot or dev server) for a final visual check against the approved mockup.

## What the human can do in the canvas

Drag elements, resize them, edit text inline, delete elements, adjust styles (color, spacing, typography), switch between mobile / desktop / custom viewport widths, and leave anchored comments. Design the mockup to survive this: semantic-ish structure and stable IDs/classes on major elements make edits and comments mappable back to components.

## Example

"Make the pricing card friendlier, show me before you commit." → Write `pricing-card.html` using tokens from `src/styles/tokens.css`. Human drags the CTA above the feature list, softens the background, comments "dark gray from brand colors" anchored to the card. You update the mockup's background to `var(--gray-800)`. Human finishes with 5 edits; export saved. You port the final structure into `src/components/PricingCard.tsx`, run the app, and screenshot it beside the mockup for confirmation.

## Rules

- The mockup is throwaway; the export is the contract. Don't commit preview files unless the project keeps them deliberately.
- Never silently "improve" the approved design during porting. If production constraints force a deviation (a token doesn't exist, the framework can't do that layout), surface it and get a decision.
- Check every viewport the human checked, plus one they didn't (usually the awkward in-between width).
- Accessibility survives the port: the mockup's div-soup becomes real buttons, labels, and heading order in production, with contrast checked against the approved colors.

## Verification gate

- Production component visually matches the exported mockup at mobile and desktop widths (side-by-side screenshots).
- Design tokens used, no hard-coded one-off values that duplicate existing tokens.
- Interactive states the mockup couldn't show (hover, focus, disabled, loading) are implemented and noted.
- Preview artifacts cleaned up or intentionally kept, per project convention.

## Pitfalls

- Mocking with idealized content, then production data breaks the approved layout.
- Approving colors in the mockup that fail contrast in the real theme (dark mode especially) — preview both themes if the product has them.
- Treating chat feedback as applied when it never made it into the file; the export is the only truth at the end.
- Spending canvas rounds on pixel trivia while a structural question (what's on the card at all) remains undecided. Settle structure first.

## Deep reference

### Writing a mockup that converts cleanly

Structure the HTML the way the production component will be structured: same nesting, same semantic landmarks (header/main/section/button), class names echoing component parts (`pricing-card__cta` or utility classes mirroring the project's system). When the export comes back, porting becomes translation, not reinterpretation. Inline the project's design tokens as CSS custom properties copied from source (colors, spacing scale, radii, font stacks, shadows) and reference them everywhere — a mockup built on ad-hoc hex values approves a design the token system can't reproduce.

```html
<style>
  :root { --gray-800:#1f2937; --brand:#e11d48; --radius:16px; --space-4:16px; }
  .pricing-card { background: var(--gray-800); border-radius: var(--radius); padding: var(--space-4); }
</style>
<section class="pricing-card" id="pricing-card"> … </section>
```

Content realism rules: longest plausible strings (German-length labels, two-line headlines), real number formats, one item and many items variants if lists are involved, empty state if the component has one, avatar/image placeholders at true aspect ratios. Include every state that affects layout: default, hover (as a static variant or `:hover` CSS), disabled, loading skeleton, error. States discovered during production porting are rework.

### Viewport matrix

Preview at minimum: small phone (360×740), large phone (430×932), tablet (768×1024), laptop (1280×800), desktop (1440×900) — narrowed to the product's actual audience analytics where known. Custom widths for the awkward breakpoint-adjacent sizes (one pixel above/below each media query). The human switching viewports in the canvas is exercising responsive behavior; make sure the mockup's CSS actually responds (fluid units, media queries matching production breakpoints) rather than being a fixed-width poster that merely gets clipped.

### Feedback event handling

Feedback arrives as structured items; handle each kind explicitly:

| Kind | Meaning | Your move |
|---|---|---|
| edit | human moved/resized/retexted/restyled an element | acknowledge; the export will carry it — don't re-apply manually |
| chat (anchored) | comment tied to a selector | apply to mockup file, show result, confirm in one line |
| chat (global) | overall direction | apply or clarify if ambiguous |
| viewport | switched preview size | note which sizes were reviewed (verification input) |
| finish | Save and Finish clicked, export path given | read export, port to production |

Anchors matter: a comment anchored to `#pricing-card .cta` is about that button, not the card. When applying chat feedback, change the mockup file (not just your mental model) so the human sees it and the export includes it. Batch multiple chat items into one mockup update + one confirmation, rather than a round-trip per item.

### The export as spec

On finish, read the exported edited markup fully before writing production code. Diff it against your original mockup to enumerate exactly what the human changed — that diff is the design decision list. Port each change; if a change can't be reproduced in production (token missing, framework constraint, accessibility conflict), list it as a deviation needing a decision instead of silently approximating. Keep the export file until production is verified, then clean up per project convention.

### Porting checklist

Structure/semantics preserved (headings order, button vs link, list markup) · tokens used, no duplicated hard-coded values · spacing/type scale from system · responsive behavior at all reviewed viewports + breakpoint-adjacent widths · interactive states implemented (hover/focus-visible/active/disabled/loading/error) · keyboard operability and focus order · contrast checked in both themes · motion respects `prefers-reduced-motion` · real data lengths tested (long names, empty lists, huge numbers) · i18n: no fixed-width text containers, RTL check if supported.

### Worked example, second scenario

"Dashboard header feels cramped; explore alternatives." Mock three header variants in one canvas file as separate sections (compact single-row, two-row with search below, sidebar-collapsed). Human deletes variant 2, moves the avatar menu in variant 3, comments "search must stay visible on mobile" anchored to variant 1's search. You update variant 1, human finishes with variant 1 + the avatar change. Port that combination; note variant exploration in the summary so the decision is recorded. Showing variants in-canvas beats describing them in chat — the human edits the winner instead of picking from prose.

### When not to use the canvas

Behavior-first work (complex forms, data grids with real interactions, animation choreography, drag-and-drop logic), design-system token changes (affect everything; review in the system itself), and tiny text tweaks (just make them). Also skip when the human can't open a local browser session — fall back to screenshots + annotated feedback, and say that's the fallback.

### Anti-patterns (expanded)

Lorem-ipsum content hiding overflow · mockup in different fonts than production (metrics differ, layout shifts) · approving in light theme only · pixel-perfect mockup with absolute positioning that production flow layout can't match · treating chat agreement as applied change · porting from memory instead of the export · endless canvas rounds on trivia while structure undecided · committing preview files into the app bundle path.

## Decision tables

### Canvas vs alternatives

| Situation | Tool |
|---|---|
| Visual layout/hierarchy/copy placement | UI canvas |
| Behavior, state, data flow | Real stack prototype |
| Design-system token change | System docs/storybook review |
| One-line text/color tweak | Just edit + screenshot |
| Animation/motion feel | Real stack (canvas can't judge timing) |
| Human unavailable for live session | Screenshots + annotated async feedback |

### Feedback triage

| Feedback type | Action |
|---|---|
| Direct edit in canvas | Carried by export; verify at port |
| Anchored comment, clear | Apply to mockup, confirm |
| Anchored comment, ambiguous | Ask one clarifying question with options |
| Global direction change | Update mockup structure, re-preview |
| Request canvas can't represent | Note for production pass, tell human |
| Contradicts earlier approved edit | Surface conflict, human decides |

### Accessibility in the mockup

Semantic elements from the start (button not div-onclick), labels tied to inputs, heading order sane, focus styles visible in mockup CSS, color pairs checked for contrast before human approval — approving an inaccessible palette in canvas guarantees rework at port. Alt text placeholders note intended image meaning.

### Performance of the mockup

Mockup should load instantly: inline CSS, placeholder images sized correctly, no webfont downloads beyond project fonts. A slow canvas breaks the feedback loop's rhythm. Large lists: render representative subset with note, not 500 rows.

### Recording decisions

Canvas exploration produces decisions (variant chosen, alternatives rejected, reasons). Summarize them in the PR/commit description so future readers know the design was explored, not arbitrary. Export file retained until production verified, then cleaned.
