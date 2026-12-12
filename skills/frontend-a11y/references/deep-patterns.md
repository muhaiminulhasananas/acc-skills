# Frontend accessibility — deep reference

Companion to SKILL.md. React/Next.js patterns for forms, semantics, ARIA,
keyboard interaction, focus, media, and motion — the issues code review and
audits actually flag, with verification steps. Target WCAG 2.2 AA unless a
project states otherwise.

## First rule

Use the element that matches the intent. Native semantics give keyboard
behaviour, roles, and screen-reader announcements for free. ARIA only fills
gaps native HTML cannot express; wrong ARIA is worse than none, because it
overrides correct native meaning with a lie. Every interactive element must
be reachable and operable by keyboard alone, with visible focus.

## Forms (most-flagged area)

Missing `htmlFor`/`id` pairing and disconnected error messages are the most
common review findings.

- Every `input`/`select`/`textarea` has a connected `<label htmlFor>` +
  matching `id`. Placeholder is not a label (it vanishes, low contrast, not
  reliably announced). Wrapping the input inside the label also associates,
  but explicit pairing is clearer and styleable.
- Required: `required` attribute (native validation + announcement) plus a
  visible indicator explained in text ("* required"), not colour alone.
  `aria-required` only when native `required` cannot be used.
- Errors: text message linked by `aria-describedby`, input gets
  `aria-invalid="true"`, message container `role="alert"` (or an assertive
  live region) so it is announced when it appears. Describe the fix
  ("Enter a date as YYYY-MM-DD"), not just "invalid".
- Hints (format, password rules) also via `aria-describedby` — combine ids
  space-separated: `aria-describedby="hint-id error-id"`.
- Group related controls (radio sets, address parts) in
  `<fieldset>` + `<legend>`.
- Autocomplete attributes (`autoComplete="email"`, `name`, `street-address`)
  help everyone and are a WCAG criterion (identify input purpose).
- On submit failure: move focus to an error summary (list of links to
  fields) or the first invalid field; preserve entered values.
- Do not disable submit as the only validation feedback; users need to learn
  what is wrong. If disabled while pending, keep it focusable-discoverable
  patterns in mind and re-enable on completion.

```tsx
<label htmlFor="email">Email *</label>
<input id="email" name="email" type="email" required autoComplete="email"
  aria-invalid={!!error} aria-describedby={error ? "email-err" : "email-hint"} />
{error
  ? <p id="email-err" role="alert">{error}</p>
  : <p id="email-hint">We only email about your orders.</p>}
```

## Semantic structure

One `h1`, headings in order without skipping for visual size (style with
CSS). Landmarks: `header`, `nav` (label multiple navs with `aria-label`),
`main` (one), `footer`, `aside` where apt. Lists are `ul/ol/li`; tables for
tabular data with `th scope`; buttons do actions, links navigate — never
swap. `div`/`span` with `onClick` is a defect: if truly unavoidable it needs
`role`, `tabIndex={0}`, and Enter/Space key handling, and still loses native
behaviour (disabled state, form submission) — just use `button`.

Skip link ("Skip to content") as first focusable element on pages with
repeated navigation. Language: `<html lang>` set correctly; mark passages in
another language with `lang` on the element.

## ARIA, precisely

- `aria-label`: names an element with no visible text (icon-only button).
  The name should start with any visible text (voice-control users speak
  what they see).
- `aria-labelledby`: name from existing visible text (dialog titled by its
  heading: `aria-labelledby="dialog-title"`). Preferred over duplicating
  text into `aria-label`.
- `aria-describedby`: supplementary description (hints, errors).
- `aria-expanded` + `aria-controls` on disclosure/menu buttons; value
  reflects state, updated on toggle. `aria-haspopup` where a menu/dialog
  opens.
- Tabs: `role="tablist/tab/tabpanel"`, `aria-selected`, arrow-key movement,
  only the active tab in tab order (roving tabindex). If you cannot
  implement the full pattern, use plain buttons/links instead of half-tabs.
- `aria-hidden="true"` removes from accessibility tree — never on focusable
  elements or their ancestors (focusable-but-hidden is a trap). Decorative
  duplicates get it; meaningful content never.
- Live regions: `aria-live="polite"` for status (saved, results count),
  `role="alert"`/`assertive` sparingly for errors. Region must exist in DOM
  before content changes; `aria-atomic="true"` when the whole message should
  be read. Toasts that vanish before being read fail — pair with persistent
  status where the information matters.
- Do not put `role` that contradicts the element (`<button role="link">`),
  and do not add redundant roles (`<nav role="navigation">`).

## Keyboard patterns

- Tab order follows DOM/visual order; positive `tabIndex` values are banned
  (they scramble order). `tabIndex={-1}` for programmatic focus targets
  (headings, dialog container); `0` only for custom widgets in the tab order.
- Custom dropdown/listbox: button opens, ArrowUp/Down move, Enter/Space
  select, Escape closes and returns focus to button, type-ahead optional,
  `aria-expanded`, options `role="option"` + `aria-selected`, active option
  via `aria-activedescendant` or roving focus — pick one model. Strongly
  consider native `<select>` or a proven headless library (Radix, React
  Aria) before hand-rolling.
- Menus vs navigation: site nav is links, not `role="menu"` (menu pattern is
  for application command menus with arrow-key semantics).
- Escape closes overlays; focus never gets lost to `body` after close —
  return it to the trigger.
- Visible focus indicator with sufficient contrast; `:focus-visible` styling
  is fine, `outline: none` without replacement is not.
- Target size: WCAG 2.2 AA minimum 24×24 CSS px (44×44 is the comfortable
  platform guidance); spacing counts toward the target area.

## Focus management

Modals: on open, focus first focusable element (or dialog itself if content
is primarily text); trap Tab/Shift+Tab cycling inside; Escape closes;
`role="dialog"` + `aria-modal="true"` + labelledby heading; background
inert. On close, restore focus to the element that opened it. Full trapping
with dynamic content/nested dialogs is fiddly — use `focus-trap-react`,
Radix Dialog, or native `<dialog>` with `showModal()` (built-in trap +
Escape + backdrop) and style it.

Route changes (SPA): move focus to the new page's `h1`/`main`
(`tabIndex={-1}`) and/or announce via live region; otherwise screen-reader
and keyboard users are stranded at the old position. Same for major view
swaps, wizard steps, and content replaced in place. After deletion of a list
item, focus a sensible neighbour or the list heading — never `body`.

## Images, icons, media

Informative image: concise `alt` conveying function/content ("Revenue rose
12% in Q3" for a chart, plus data table/long description for complex
figures). Decorative: `alt=""` (and `aria-hidden` for inline SVG). Icon-only
buttons: `aria-label` on the button, icon `aria-hidden`. Icon + text: icon
hidden, text names it. Images of text: avoid; if unavoidable, alt contains
the text. Video: captions, transcript, no autoplay with sound; audio
descriptions where visuals carry meaning. Contrast: text 4.5:1 (3:1 large
text ≥24px/18.66px bold), UI components/graphics 3:1; check placeholder,
disabled, focus, and hover states too. Never colour alone for status —
add icon/text/pattern.

## Motion

Respect `prefers-reduced-motion`: in CSS media query and in JS via
`window.matchMedia('(prefers-reduced-motion: reduce)')` (or the motion
library's reduced-motion hook). Reduced means remove/replace large movement,
parallax, auto-playing animation — instant or gentle opacity changes remain.
No content flashing >3 times/second. Pause/stop controls for moving content
lasting >5s alongside other content. Scroll-triggered reveals must not hide
content from users who never trigger them (including no-JS/reduced-motion).

## Anti-patterns

| Anti-pattern | Fix |
|---|---|
| Clickable div | `button`/`a` |
| Placeholder as label | real `<label>` |
| `aria-label` duplicating visible text | let text name it / labelledby |
| Error shown only in red | text + describedby + alert |
| Focus outline removed | designed `:focus-visible` |
| Modal without trap/restore | dialog pattern / library |
| `aria-hidden` on focusable | remove one of the two |
| Positive tabIndex | fix DOM order |
| Half-implemented tabs/menu roles | full pattern or plain controls |
| Toast as only confirmation | persistent status / live region |

## Verification workflow

1. Automated: axe (component tests + page scans), ESLint jsx-a11y in CI.
   Automation catches ~a third of issues — necessary, not sufficient.
2. Keyboard-only pass: complete the core task; check order, visibility,
   traps, Escape paths.
3. Screen reader smoke test (NVDA/JAWS, VoiceOver): headings/landmark
   navigation, form completion with an induced error, modal open/close,
   dynamic update announcement.
4. Zoom 200% / 320px width reflow: no horizontal scroll, no clipped actions.
5. Reduced-motion + forced-colors (Windows High Contrast) check.

## Pre-submit checklist

- [ ] Labels paired; errors linked + announced; required explained in text
- [ ] No clickable div/span; buttons vs links correct
- [ ] Icon-only controls named; decorative media hidden with empty alt
- [ ] Dialogs trap + restore focus; Escape works; route change moves focus
- [ ] Dynamic updates announced via live regions that pre-exist
- [ ] Contrast AA incl. focus/hover/disabled; targets ≥24px
- [ ] Reduced motion honoured; no flashing; pause for long motion
- [ ] axe clean + keyboard pass done (record what was tested)
