---
name: accessibility
description: Build and audit interfaces that work with keyboards, screen readers, switch devices, and zoom, targeting WCAG 2.2 AA on web, iOS, and Android. Use when creating UI components, fixing focus or labeling problems, checking contrast and target sizes, or reviewing a screen before release for accessibility barriers.
---

# Accessibility: Ship UI Everyone Can Operate

Accessibility is not a coat of ARIA paint applied at the end. It is the
structure of the interface: what each control *is*, what it is *called*, what
state it is in, and whether a person can reach and operate it without a
mouse or perfect vision. Get the semantics right and most assistive
technology works for free; get them wrong and no amount of labeling rescues it.

## Start With the Job, Not the Widget

For every interactive element, answer three questions before writing code:

1. **What does it do?** Navigate somewhere → link. Trigger an action → button.
   Switch between panels → tab. Toggle a setting → switch or checkbox.
2. **What is its accessible name?** The text a screen reader announces. It
   must describe purpose, not appearance: "Delete invoice 1042", not "trash
   icon" or "click here".
3. **What state can it be in?** Expanded/collapsed, checked, selected,
   disabled, busy, invalid. State must be exposed programmatically, never
   conveyed by color or position alone.

Prefer the platform's native element for that job (`<button>`, SwiftUI
`Button`, Compose `Switch`). Native controls bring keyboard handling, focus,
and correct roles with them. Reach for a custom role only when no native
element fits, and then you inherit the full keyboard contract of that role.

## The Four Checks (POUR in Practice)

### Perceivable — can users sense the content?
- Text contrast at least **4.5:1** for body text, **3:1** for large text
  (≥18pt, or 14pt bold) and for essential UI graphics/borders.
- Every meaningful image, icon, and chart has a text alternative; purely
  decorative media is hidden from assistive tech (`alt=""`, `aria-hidden`,
  `contentDescription = null`) so it adds no noise.
- Layout survives 200% text scaling and 400% zoom (320 CSS px width) without
  horizontal scrolling or clipped controls.
- Meaning never rides on color alone: pair red borders with an error message
  and icon; pair chart colors with labels or patterns.

### Operable — can users drive it?
- Everything reachable by pointer is reachable and operable by keyboard, in
  an order that matches the visual reading order. No keyboard traps: focus
  can always leave a component, and `Escape` closes overlays.
- Focus is *visible* — a clear indicator with enough contrast and area
  (WCAG 2.2 focus-appearance criteria), never `outline: none` with no
  replacement.
- Pointer targets at least **24×24 CSS px** on web (WCAG 2.2 minimum);
  aim for 44×44 pt on touch platforms. Spacing can compensate for small
  targets, but bigger is simpler.
- Dragging has a single-pointer alternative (buttons, tap-to-place);
  motion/animation respects `prefers-reduced-motion` and can be paused.

### Understandable — can users predict it?
- Labels, instructions, and errors are in plain text next to the field they
  describe. Errors say what is wrong and how to fix it ("Enter a date as
  DD/MM/YYYY"), and are announced, not just shown.
- Don't ask for the same information twice in one flow (WCAG 2.2 redundant
  entry) — prefill or let users pick a previous value.
- Navigation and naming stay consistent across screens; changing a control
  never unexpectedly changes context (no auto-submit on focus or select).

### Robust — does assistive tech get the truth?
- Name, role, and value are correct in the accessibility tree — verify with
  the platform inspector, not by reading your markup and hoping.
- Dynamic updates (saved, 3 results, upload finished) go through a polite
  live region / announcement; urgent errors use an assertive one, sparingly.
- Custom widgets follow the established keyboard pattern for their role
  (arrow keys in menus/tabs/listboxes, Home/End, type-ahead where expected).

## Focus Choreography

Focus bugs are the most common serious defect. Rules that prevent them:

- **Opening a dialog/menu:** move focus into it (first control or the dialog
  itself), keep Tab cycling inside while it's modal, close on `Escape`.
- **Closing it:** return focus to the element that opened it. If that element
  is gone, focus the nearest logical heading or container — never dump focus
  on `<body>`.
- **Deleting the focused item from a list:** move focus to the next item, or
  the previous one if it was last, and announce the deletion.
- **Route/page changes in SPAs:** move focus to the new page heading and
  update the document title; otherwise screen-reader users hear nothing.

## Platform Notes

| Need | Web | iOS (SwiftUI) | Android (Compose) |
|---|---|---|---|
| Name | visible text, `<label>`, `aria-label` | `.accessibilityLabel()` | `contentDescription` |
| Extra context | `aria-describedby` | `.accessibilityHint()` | `stateDescription` in semantics |
| Role | native element first, else `role=` | traits (`.isButton`, `.isHeader`) | `role = Role.Button` in semantics |
| Announcements | `aria-live="polite"` region | `AccessibilityNotification.Announcement` | `liveRegion = LiveRegionMode.Polite` |
| Grouping | landmarks, headings outline | `.accessibilityElement(children: .combine)` | `Modifier.semantics(mergeDescendants = true)` |

Group deliberately: a card with title, subtitle, and chevron should usually
announce as one element ("Invoice 1042, due Friday, button"), not four stops.

## Worked Example: Icon-Only Delete in a List

Bad: a clickable `<div>` with a trash glyph — invisible to keyboard, unnamed
to screen readers, 16px target.

Good (web):

```html
<li>
  <span>Invoice 1042</span>
  <button type="button" class="icon-btn" aria-label="Delete invoice 1042">
    <svg aria-hidden="true" focusable="false">…</svg>
  </button>
</li>
```

`.icon-btn` is at least 24×24 (ideally 40×40) with a visible `:focus-visible`
ring. After deletion, focus moves to the next row's delete button and a
polite live region says "Invoice 1042 deleted. Undo available."

## Audit Workflow

1. **Keyboard-only pass:** Tab through the whole flow. Note invisible focus,
   illogical order, traps, and anything unreachable.
2. **Screen-reader pass:** Read the screen top to bottom; check names,
   headings outline, landmark structure, and form labels/errors.
3. **Zoom/reflow pass:** 400% zoom and largest text size; look for clipping,
   overlap, and lost controls.
4. **Automated pass:** Run axe/Lighthouse (web) or the platform accessibility
   scanner to catch contrast, missing labels, and duplicate IDs — then
   remember automation finds maybe a third of real barriers.
5. **Report by user impact**, not by rule number: "Keyboard users cannot
   close the checkout dialog" beats "violates 2.1.2". Include the fix.

## Verification Gate

Before calling UI accessible, demonstrate: full keyboard completion of the
main task; screen reader announces every control's name/role/state correctly;
contrast measured (not eyeballed) for text and focus indicators; 400% zoom
with no loss; errors identified in text and announced; modal focus contained
and restored. If you only ran an automated scanner, say so — that is a
partial check, not an audit.

## Pitfalls

- Sprinkling `aria-label` on static text, which overrides real content.
- `tabindex` values above 0 — they scramble the natural order.
- Placeholder text as the only label; it vanishes and often fails contrast.
- Alt text like "image of a chart" — describe the data, or mark decorative.
- Toasts that disappear before they can be read or reached.
- Testing only with a mouse and calling the result "accessible".
