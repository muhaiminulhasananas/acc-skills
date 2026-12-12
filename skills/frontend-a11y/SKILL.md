---
name: frontend-a11y
description: Accessibility patterns for React/Next.js interfaces — semantic HTML first, labelled forms with described errors, keyboard navigation, focus management for modals and menus, live regions, and reduced motion. Use when building or reviewing forms, dialogs, dropdowns, tabs, and tooltips, fixing accessibility lint/review findings, or auditing a page for keyboard and screen-reader support.
---

# Frontend Accessibility

Accessibility is mostly using the platform correctly: real buttons, real
labels, visible focus, and state announced to assistive technology. ARIA is
the patch for when native semantics run out — not a substitute for them.
The test that matters: can someone complete the task by keyboard alone, and
does a screen reader tell the same story the pixels do?

## Semantic HTML first

Landmarks (`header`, `nav`, `main`, `footer`), heading order that outlines
the page, lists for list-shaped content, `button` for actions and `a` for
navigation. A clickable `div` fails keyboard, focus, and screen-reader
users simultaneously; no amount of ARIA fully repairs it. Images get `alt`
that conveys function (decorative images get empty `alt=""`); icon-only
controls get an accessible name.

## Forms people can complete

- Every input has a programmatically associated `<label>`; placeholder is
  not a label.
- Hints and errors connect via `aria-describedby`; errors also set
  `aria-invalid` and are summarised/moved to on submit failure.
- Required fields are marked in text and with `required`/`aria-required`,
  not colour alone. Nothing is conveyed by colour alone anywhere.
- Group related controls with `fieldset`/`legend`; use correct `type` and
  `autocomplete` so browsers and assistive tech can help.
- Error messages say what is wrong and how to fix it, next to the field.

## Keyboard and focus

Everything interactive is reachable and operable by keyboard, in a logical
order, with a clearly visible focus indicator — never `outline: none`
without a replacement. Composite widgets follow platform conventions:
arrow keys inside menus/tabs/listboxes, `Esc` closes, `Home`/`End` jump.
Skip links let keyboard users bypass repeated navigation.

**Modals** trap focus while open, label themselves (`aria-labelledby`),
return focus to the opener on close, and close on `Esc`. **Menus and
dropdowns** expose `aria-expanded`/`aria-controls`, manage focus on
open/close, and close on outside interaction without stranding focus.
Prefer native `<dialog>` and popover primitives where support allows;
they carry much of this behaviour for free.

## Announcing change

Dynamic updates (toasts, results counts, inline validation, loading
completion) go through live regions: `aria-live="polite"` for status,
`assertive` sparingly for urgent errors. Loading states expose
`aria-busy` and text, not just a spinner. Content that appears must not
steal focus unless the user caused a context change (opening a dialog).

## Motion, contrast, targets

Respect `prefers-reduced-motion`: disable non-essential animation and
parallax. Text contrast meets WCAG AA (4.5:1 body, 3:1 large); focus
indicators and meaningful graphics meet 3:1 against adjacent colours.
Touch targets are at least ~44×44 px with spacing. Layout survives 200%
zoom and text-spacing overrides without clipping.

## Workflow

1. Keyboard-walk the flow: tab order, visibility, traps, escape routes.
2. Screen-reader pass on the critical path (names, roles, states, errors).
3. Automated checks (axe/lint) as a floor, not a ceiling — they catch
   perhaps a third of real issues.
4. Fix at the component level so every usage inherits the repair; add a
   regression test (Testing Library queries by role/label enforce much of
   this naturally).

## Example

Custom dropdown rebuilt accessibly: real `button` with `aria-haspopup`,
`aria-expanded`; listbox with options, arrow-key navigation, type-ahead,
`Esc` returns focus to the button, selection announced. Or simpler: a native
`<select>` if styling permits — the most accessible dropdown is the one the
platform ships.

## Pitfalls

- ARIA roles added to divs instead of using native elements.
- Focus outline removed for aesthetics.
- Errors shown only in red, or only in a toast that vanishes.
- `aria-label` overriding visible text so voice-control users can't target it.

## Verification gate

Critical flows completable keyboard-only; screen-reader pass recorded;
automated audit clean or exceptions justified; zoom/reduced-motion checked.
"Looks fine" is not an accessibility result.

## Deep reference

Read [`references/deep-patterns.md`](references/deep-patterns.md) for the full detail: decision tables, worked examples, edge cases, pitfalls, and verification steps beyond this summary.
