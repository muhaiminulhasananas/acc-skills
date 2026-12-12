---
name: make-interfaces-feel-better
description: Polish an interface that feels off, flat, cramped, or jumpy with concrete design-engineering fixes — concentric radii, optical alignment, shadows vs borders, text wrapping, tabular numerals, hit areas, and interruptible motion. Use when reviewing or refining UI components, cards, lists, forms, toolbars, and interaction states.
---

# Make Interfaces Feel Better

Polish is mostly small, checkable details compounding. This skill is a review pass: walk the surface, apply the specific fix each detail calls for, and report before/after rather than vibes. Respect the project's existing design system — these are corrections within it, not a redesign.

## Workflow

1. Screenshot or render the surface at real size, light and dark.
2. Walk the checklist below top to bottom; note only items that actually fail.
3. Apply the smallest fix per item (a radius, a property list, a pseudo-element), not a component rewrite.
4. Re-render and verify each fix visually; report as before/after rows with file/property references.

## The details

### Concentric radii
Nested rounded surfaces look right when the outer radius accounts for the gap:
```text
outer radius = inner radius + padding
```
A card with 12px radius and 8px padding wants a 20px outer radius, not another 12. When padding is large the layers read as separate surfaces — stop forcing the formula.

### Optical alignment
Geometric centring often looks off-centre: play triangles, arrows, stars, and asymmetric icons need a 1–2px nudge toward their visual mass. Prefer fixing the SVG viewBox; otherwise a small margin/padding offset on the icon, verified at final size.

### Borders vs shadows
Borders separate and define focus; layered, transparent shadows create depth for cards, popovers, and menus. A hard grey border plus a heavy shadow is belt-and-suspenders — pick the mechanism that matches the elevation story, and keep shadow alpha low enough to work on any background.

### Text wrapping and numerals
```css
h1, h2, .card-title { text-wrap: balance; }   /* headings, short titles */
p, li, .caption     { text-wrap: pretty; }    /* short/medium body text */
.counter, td, .price { font-variant-numeric: tabular-nums; }
```
Balance/pretty prevent orphan words and ragged headings; keep them off long prose and code. Tabular numerals stop counters, timers, and prices jittering as digits change — any number that updates or aligns in a column wants them.

### Font smoothing and image edges
```css
html { -webkit-font-smoothing: antialiased; -moz-osx-font-smoothing: grayscale; }
img { outline: 1px solid rgb(0 0 0 / 0.1); outline-offset: -1px; }
@media (prefers-color-scheme: dark) { img { outline-color: rgb(255 255 255 / 0.1); } }
```
Apply smoothing once at the root if the project hasn't. The inset outline keeps pale images from bleeding into pale surfaces; keep it neutral black/white alpha, never brand-tinted.

### Motion that can change its mind
Use CSS transitions for interactive state (hover, press, expand) because they retarget mid-flight when intent changes; reserve keyframes for staged one-shot entrances and loaders.

- Enter: opacity + small `translateY` (4–8px), optionally slight blur.
- Exit: shorter and quieter than enter (~150ms) — leaving should not demand attention.
- Press: `scale(0.96–0.98)` on tactile buttons, removable where it distracts.
- Icon swaps: cross-fade with opacity/scale/blur instead of instant visibility flips.
- Honour `prefers-reduced-motion`: drop transforms, keep at most a short fade.

### Transition scope
```css
.button {
  transition-property: transform, background-color, box-shadow;
  transition-duration: 150ms;
  transition-timing-function: ease-out;
}
```
Never `transition: all` (animates properties you didn't intend, including layout) and never `will-change: all`. `will-change` is a targeted fix for first-frame stutter on `transform`/`opacity`/`filter`, added and removed deliberately.

### Hit areas
Interactive targets need ≥40×40px, ideally 44×44. When the visible icon is smaller, expand with a pseudo-element — and check expanded areas of neighbours don't overlap, which creates dead/ambiguous zones.

### States completeness
Every control needs hover, active, focus-visible, disabled, and (where async) loading states that don't shift layout: reserve space, keep the label, show progress in place. Empty states explain and offer the next action; they are not blank boxes.

## Review output format

| Detail | Before | After |
|---|---|---|
| Concentric radius | Card and inner panel both 12px | Outer 20px = 12 + 8 padding |
| Numerals | Timer width jitters each second | `tabular-nums` on the timer |
| Transition scope | `transition: all .2s` | Explicit property list |

Omit rows you checked and didn't change. Name files/properties when the snippet alone doesn't locate the fix.

## Verification gate

- [ ] Nested radii optically coherent; icons visually centred at final size.
- [ ] Headings balance, short text pretty, updating numbers tabular.
- [ ] No `transition: all` / `will-change: all` remains in touched code.
- [ ] Small controls have ≥40px hit areas without overlap.
- [ ] Enter/exit asymmetric and interruptible; reduced-motion respected.
- [ ] Checked in dark mode and at a narrow viewport, not just desktop light.

## Pitfalls

- Polishing one screen into a different visual language from the rest of the product.
- Adding motion to compensate for unclear hierarchy — fix spacing/type first.
- Pixel-nudging at 400% zoom what is invisible at 100%.
- Shadows so subtle they vanish on dark, or borders doing a shadow's job.
