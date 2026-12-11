---
name: web-design-guidelines-rules
description: Phase 2 of web-design-guidelines — produce the rulebook for the run from Vercel's Web Interface Guidelines plus build scales, Bengali text rules, Vercel deploy rules, and Muse artifact rules.
---

# Rules (Web Design Guidelines, Phase 2)

Produce the rulebook this run will be judged against. The rulebook is written out in full in the return — no run-time fetch, no link that can go stale.

## Source

Vercel's Web Interface Guidelines (`vercel-labs/web-interface-guidelines`, `command.md`, SHA `3eb3a212b7b89493922ea418489d4c6f67ae8bd5`, read in full 2026-11-16). The `iizcm/web-design-guidelines-skill` wrapper (4 stars) points at the same source and adds nothing. Safety scan of both files, 2026-11-16: pure Markdown rules, no credentials, no tokens, no network calls beyond the guidelines URL, no deletion, no exfiltration, no obfuscation — clean. The rules below restate the Vercel rules in Muse-native form and add the build, Bengali, Vercel-deploy, and artifact sections the original lacks.

## Steps

1. **Take the scope from phase 1.** The rulebook covers the pinned mode, language, and viewports. Rules for a deactivated section are omitted, not listed as "not applicable".
2. **Write the rulebook** with every section below that applies. Each rule is one imperative line with a concrete check (a selector, an attribute, a value, a ratio). A rule with no checkable form is rewritten until it has one.
3. **Set the build scales** (build mode only): type scale, spacing scale, radius scale, breakpoint list. One scale each — a second scale is a violation, not a variation.
4. **Return the rulebook** per the return contract. Phase 3 checks against exactly this text.

## The rulebook

### A. Layout

- One primary column, max-width 1200 px for article/revision pages, 1280 px for dashboards; centre it with auto margins.
- Flex or grid for layout; never JS measurement (`getBoundingClientRect`, `offsetHeight`) to place elements.
- Full-bleed sections use `env(safe-area-inset-*)` for notches.
- No horizontal scrollbar at any pinned viewport: `overflow-x-hidden` on containers, fix the overflowing content instead of hiding it. Viewport overflow is measured with the render-check script at the pinned widths, never assumed from the CSS alone.
- Sticky headers, footers, and overlays must not cover the focused element.
- Two boxes deep at most: a card inside a section, never a card inside a card inside a card.

### B. Typography

- One font family for Latin text, one for Bengali text; never a third family for decoration.
- Type scale (build mode): 12 / 14 / 16 / 20 / 24 / 32 / 40 px, line-height 1.5 for Latin body, 1.25 for headings.
- `…` not `...`; curly quotes `“` `”` not straight `"`; non-breaking spaces in `10&nbsp;MB`, `⌘&nbsp;K`, brand names.
- Loading states end with `…`: `Loading…`, `Saving…`.
- `font-variant-numeric: tabular-nums` for number columns and comparisons.
- Headings use `text-wrap: balance` or `text-pretty`; heading hierarchy is strict `<h1>`–`<h6>` with one `<h1>` per page.
- A skip link to main content is present on every page.

### C. Colour

- One semantic token set: background, surface, text, muted text, primary, danger, border. Raw hex appears only in the token definition, never in a component.
- Contrast: body text 4.5:1 or higher against its background (WCAG AA); large text and UI components 3:1 or higher. Verify with a measured ratio, never by eye.
- Dark mode: `color-scheme: dark` on `<html>`; `<meta name="theme-color">` matches the page background; native `<select>` gets explicit `background-color` and `color` (Windows dark mode).
- Interactive states increase contrast: hover, active, and focus are more prominent than the resting state. Every button and link has a `hover:` state.

### D. Spacing

- Spacing scale (build mode): 4 / 8 / 16 / 24 / 32 / 48 / 64 px. Every margin, padding, and gap is a value from this scale.
- Section vertical rhythm: 48 px on desktop, 32 px on a 360 px viewport.
- Tap targets are 44 × 44 px or larger. Checkboxes and radios share one hit target with their label — no dead zones.

### E. Accessibility

- Icon-only buttons need `aria-label`; decorative icons need `aria-hidden="true"`.
- Form controls need `<label>` or `aria-label`; labels are clickable (`htmlFor` or wrapping control).
- `<button>` for actions, `<a>`/`<Link>` for navigation — never `<div onClick>`.
- Interactive elements need keyboard handlers (`onKeyDown`/`onKeyUp`) and a visible focus style (`focus-visible:ring-*` or equivalent). Never `outline: none` without a focus replacement. Prefer `:focus-visible` over `:focus`.
- Images need `alt` (or `alt=""` when decorative); meaningful media needs captions, transcripts, or descriptions; media controls need keyboard support.
- Async updates (toasts, validation) need `aria-live="polite"`. Semantic HTML (`<button>`, `<a>`, `<label>`, `<table>`) comes before ARIA.
- `scroll-margin-top` on heading anchors.

### F. Forms

- Inputs need `autocomplete` and a meaningful `name`; correct `type` (`email`, `tel`, `url`, `number`) and `inputmode`.
- Never block paste (`onPaste` + `preventDefault`). Disable spellcheck on emails, codes, and usernames (`spellCheck={false}`).
- The submit button stays enabled until the request starts, with a spinner during the request. Errors sit inline next to their fields; the first error receives focus on submit.
- Placeholders end with `…` and show an example pattern. `autocomplete="off"` on non-auth fields to avoid password-manager triggers.
- Warn before navigation with unsaved changes (`beforeunload` or a router guard).

### G. Animation & motion

- Honour `prefers-reduced-motion`: provide a reduced variant or disable the motion. Muted decorative loops stop under it.
- Animate `transform`/`opacity` only. Never `transition: all` — list properties explicitly. Set a correct `transform-origin`.
- SVG transforms go on a `<g>` wrapper with `transform-box: fill-box; transform-origin: center`.
- Animations are interruptible: they respond to user input mid-animation. Autoplay motion longer than 5 seconds alongside other content needs pause, stop, or hide controls.

### H. Content handling

- Text containers handle long content: `truncate`, `line-clamp-*`, or `break-words`; flex children need `min-w-0` to allow truncation.
- Empty states render a designed empty state — never a broken UI for empty strings or arrays. User-generated content is tested with short, average, and very long inputs.
- Copy: active voice (`Install the CLI`, not `The CLI will be installed`); Title Case for headings and buttons (Chicago style); numerals for counts (`8 deployments`, not `eight`); specific button labels (`Save API Key`, not `Continue`); error messages include the fix or next step, not the problem alone; second person, no first person.

### I. Images & performance

- `<img>` needs explicit `width` and `height` (prevents layout shift). Below-fold images use `loading="lazy"`; above-fold critical images use `priority` or `fetchpriority="high"`.
- Large lists (over 50 items) are virtualized (`virtua`, `content-visibility: auto`). No layout reads in render; batch DOM reads and writes.
- Prefer uncontrolled inputs; a controlled input must stay cheap per keystroke.
- `<link rel="preconnect">` for CDN and asset domains. Critical fonts use `<link rel="preload" as="font">` with `font-display: swap`.
- Prefer `<video autoplay muted loop playsinline>` over an animated GIF, with a still alternative. Short non-essential loops: Safari H.264 MP4 `<picture>` source, a `prefers-reduced-motion` media condition, and a still fallback.

### J. Navigation & state

- The URL reflects state: filters, tabs, pagination, and expanded panels live in query params. Deep-link all stateful UI.
- Links use `<a>`/`<Link>` so Cmd/Ctrl+click and middle-click work.
- Destructive actions need a confirmation modal or an undo window — never an immediate destructive action.

### K. Touch & interaction

- `touch-action: manipulation` (prevents the double-tap zoom delay); `-webkit-tap-highlight-color` set intentionally.
- `overscroll-behavior: contain` in modals, drawers, and sheets. `autoFocus` sparingly — desktop only, one primary input, never on mobile.
- During drag: disable text selection, `inert` on dragged elements. Drag, swipe, pinch, and path gestures need a tap/click and keyboard alternative unless the gesture is essential.

### L. Locale & i18n

- Dates and times use `Intl.DateTimeFormat`, numbers and currency use `Intl.NumberFormat` — never hardcoded formats.
- Detect language via `Accept-Language` / `navigator.languages`, never via IP.
- Brand names, code tokens, and identifiers are wrapped with `translate="no"`.

### M. Hydration safety

- Inputs with `value` need `onChange` (or use `defaultValue` for uncontrolled inputs).
- Date and time rendering guards against hydration mismatch (server vs client). `suppressHydrationWarning` only where truly needed.

### N. Bengali text (active when the scope language is `bn` or `mixed`)

- Font: Noto Sans Bengali or Hind Siliguri, loaded with `font-display: swap` and preloaded when it is the primary font. `lang="bn"` on Bengali sections.
- Line-height 1.7–1.8 for Bengali body text (Bengali glyphs are taller than Latin glyphs at the same size). Minimum Bengali body size 16 px.
- Never truncate Bengali text with `line-clamp` or `truncate` mid-word: Bengali conjuncts split into broken glyphs. Truncate at a word boundary or do not truncate.
- Numbers and marks use `Intl.NumberFormat("bn-BD")` for Bengali display; currency uses ৳ with the same locale. Never mix Bengali digits and Latin digits in one figure.
- Bengali headings keep `text-wrap: balance`; test headings with the longest real Bengali heading, not a short sample.

### O. Vercel deploy (active when the target is a Vercel project or preview URL)

- Audit the deployed preview URL after deploy, never the local build alone. Record the preview URL and the time it was checked.
- The deployed page must pass the same rulebook as the local build. A rule that passes locally and fails on the preview is a P1 finding against the deploy, not a pass.
- Fonts and assets load from the deployed origin; a font that loads locally but 404s on the preview is a P0 finding.

### P. Muse artifacts (active when the output is an artifact)

- Audit the rendered artifact at every pinned viewport, not the source alone. A rule that passes in source and fails in the render is a finding against the render.
- Render checks use `scripts/render-check.mjs` (headless Chrome over CDP, zero npm dependencies) at every pinned viewport; screenshots are saved per viewport and read back before any verdict is written.
- The artifact must remain usable without network access to the user's accounts; no external service that needs the user's login is embedded in the page.

### Anti-patterns (flag on sight, any mode)

- `user-scalable=no` or `maximum-scale=1` disabling zoom.
- `onPaste` with `preventDefault`; `transition: all`; `outline-none` without a focus-visible replacement.
- Inline `onClick` navigation without `<a>`; `<div>` or `<span>` with click handlers (use `<button>`).
- Images without dimensions; large arrays `.map()` without virtualization; form inputs without labels; icon buttons without `aria-label`.
- Hardcoded date or number formats; `autoFocus` without a stated justification; animated GIF where compressed video fits; a gesture-only action without a tap/click and keyboard alternative.

## Return contract

Return to the coordinator:

- `rulebook:` the full text of the sections that apply (A–P as pinned by the scope), with the build scales from step 3 when in build mode.
- `sections_active:` the list of active section letters.
- `source:` `vercel-labs/web-interface-guidelines command.md` + the additions named in the Source section above.
- `rules_count:` the number of individual rules in the returned rulebook.

## Rules

- Never fetch the rules from a URL at run time. The rulebook above is the source of truth for this run.
- Never soften a rule to make a page pass. A rule that cannot be checked is reported as `not checked`, never as a pass.
- Never add a rule that has no checkable form. If a rule cannot be checked by reading code or seeing the render, it does not enter the rulebook.
