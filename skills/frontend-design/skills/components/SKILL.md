---
name: frontend-design-components
description: Phase 5 of frontend-design — buttons, cards, forms, navigation, motion, and icons, with states and feedback. Use after layout, before copy.
---

# Components (Frontend Design, Phase 5)

One of each, used everywhere. Return the component rules as a short list: the one button pair, the one card style, the one link look, the motion rules, the icon rules.

## Buttons and links

- **One button pair:** one primary, one secondary — same shape, same radius scale, same motion. A call to action says exactly what happens when used: "Save changes", not "Submit". The action keeps the same name through the whole flow: the button that says "Publish" produces a toast that says "Published".
- **Buttons step on hover and press on click.** Every button, link, linked card, and linked photograph visibly answers the pointer.
- **Links:** one link look across the page. No '→' appended to link or button text. Underlines draw on hover.

## Cards

- **One card style, one card layout.** Cards do not all get the same treatment regardless of hierarchy — but there is one family, not five. Two boxes deep at most.
- **A linked card lifts 2px on hover; a photo zooms 1.02–1.03 inside its frame.** Card loops cycle in 2.5–4 s, repeat and restart on hover. No tilt, no carousels, no timed tabs.
- **Diagrams:** small diagram visuals in cards — a hub with branches; one input, a main processor, three parallel lanes; pulses running along the lines. At most two diagram cards on tech, one on product/service, none on place.

## Forms and feedback

- **Visible labels** on every field — never placeholder-only. Error under its own field, helper text where it helps, progressive disclosure instead of overwhelming upfront.
- **Feedback is direction, not mood.** Errors explain what went wrong and how to fix it, in the interface's voice; they never apologise and are never vague. An empty screen is an invitation to act. A confirmation appears only after a real send.
- **Loading feedback** on every state change; no instant 0ms jumps. Touch targets at least 44×44px with 8px+ spacing.

## Navigation

Predictable back behaviour, deep linking, bottom nav of five at most. The menu button says its state. The skip link is first in Tab order; its ring shows at once and never hides under the header.

## Motion

- **One orchestrated moment:** one page-load sequence or one reveal — never fade-and-slide-up on every section. The hero enters once on load.
- **Motion answers action:** opening, expanding, confirming. Nothing moves because the page scrolled, except a dealt moment inside its own section. No parallax on text.
- **Reduced motion:** under reduced motion everything rests and nothing stays hidden. Anything moving past 5 s has a pause button.

## Icons

- **Real full-colour icons** (a known product's real icon, never a drawn one). Small data labels use the text face, not monospace as a decoration.
- **Never emoji as icons.** SVG icons only; every icon has an accessible label or is hidden from screen readers when decorative.

## Return contract

Return to the coordinator:

- `components:` the one button pair, one card style, one link look, form pattern, nav pattern.
- `motion:` the hero entrance and the one or two dealt moments; what stays still.
- `icons:` which icons are real product icons and which are drawn (drawn only where no real icon exists).
