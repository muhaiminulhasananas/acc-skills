---
name: react-best-practices-rendering
description: Phase 6 of react-best-practices — rendering performance: hoisted static JSX, content-visibility, SVG cost, hydration without flicker, Activity for show/hide, resource hints, and script loading. Use on pages with long lists, heavy SVG, theme or client-only content, or hydration warnings.
---

# Rendering (React Best Practices, Phase 6)

Rendering is the browser's work: what the DOM does with the JSX it gets. Check pages and components in the file list for the eleven checks below.

## Checks

### 1. `rendering-hoist-jsx` — P2

- **Check:** static JSX (unchanging markup, icons, labels) created inside a component body on every render.
- **Fix:** hoist it to module level.

### 2. `rendering-content-visibility` — P2

- **Check:** a long list or long page where every off-screen section is laid out and painted on first load.
- **Fix:** `content-visibility: auto` on off-screen sections so the browser skips their layout and paint until they approach the viewport. Pair with `contain-intrinsic-size` to avoid scrollbar jumps.

### 3. `rendering-svg-precision` — P2

- **Check:** SVG paths with high coordinate precision (many decimal places) in icons or illustrations.
- **Fix:** round coordinates to 1–2 decimals. Only worth flagging when the SVG is large or repeated many times — a single small icon is not a finding.

### 4. `rendering-animate-svg-wrapper` — P2

- **Check:** an animation applied directly to an SVG element (transform/opacity on `<svg>` or `<path>`).
- **Fix:** animate a wrapping `<div>` instead — the browser composites the wrapper cheaply; animating SVG internals is expensive.

### 5. `rendering-hydration-no-flicker` — P1

- **Check:** content depending on client-only data (theme from `localStorage`, cookies) read during render — which either throws on the server or flashes after hydration.
- **Fix:** inject a tiny synchronous inline script before hydration that applies the client value to the DOM (the standard theme-script pattern), so the server render matches and nothing flashes.
- **Do not flag** content that is genuinely client-only and rendered behind a mount check — that pattern is correct, though slower; say so if you see it.

### 6. `rendering-hydration-suppress-warning` — P2

- **Check:** a hydration mismatch warning for a value that is expected to differ between server and client (a timestamp, a random id, a locale string).
- **Fix:** `suppressHydrationWarning` on that element — but only after confirming the difference is expected and harmless. Never use it to hide a real mismatch.

### 7. `rendering-activity` — P2

- **Check:** an expensive component toggled with conditional rendering (`{isOpen && <ExpensiveMenu/>}`) that remounts and loses state on every toggle.
- **Fix:** `<Activity mode={isOpen ? 'visible' : 'hidden'}>` from `'react'` to preserve state and DOM.
- **Gate:** `<Activity>` needs React 19. On older React, suggest keeping the component mounted with CSS visibility instead, and say so.

### 8. `rendering-conditional-render` — P2

- **Check:** `&&` used for conditional rendering where the left side can be `0` or `''` (renders a stray `0` on screen).
- **Fix:** a ternary (`{count ? <List/> : null}`) or an explicit boolean (`{count > 0 && <List/>}`).

### 9. `rendering-usetransition-loading` — P2

- **Check:** a loading state driven by a separate boolean (`isLoading`) toggled around an async action, when the transition already provides one.
- **Fix:** prefer `useTransition`'s `isPending` for the loading state so the UI stays consistent with the transition.

### 10. `rendering-resource-hints` — P2

- **Check:** a font, image, or stylesheet the page will definitely need, fetched only when the browser discovers it late.
- **Fix:** React DOM resource hints — `preload()` / `preconnect()` / `prefetchDNS()` from `'react-dom'` — in the component that knows the resource is needed.

### 11. `rendering-script-defer-async` — P1

- **Check:** a `<script>` tag without `defer` or `async`, blocking parsing and first paint.
- **Fix:** `defer` for scripts that need the DOM in order, `async` for independent scripts. In Next.js, prefer `next/script` with the matching strategy.

## Version gates

- `<Activity>` (rule 7) needs React 19.
- `suppressHydrationWarning` and resource hints are available in React 18+ / Next.js 13+; on older stacks, skip rules 6 and 10 and say so.

## Return contract

Return a findings list. Each finding: `file:line`, rule id, severity (P1/P2), one line on what's wrong, incorrect → correct code. A single small icon is not an SVG finding (rule 3) and a correct mount-check is not a hydration finding (rule 5) — when you check and clear something, say so in one line. If a file has no rendering issue, say so in one line.
