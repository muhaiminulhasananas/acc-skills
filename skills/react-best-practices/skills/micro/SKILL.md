---
name: react-best-practices-micro
description: Phase 7 of react-best-practices — the final sweep, lowest priority: JavaScript micro-optimizations for hot paths only (loops, lookups, caching, idle work) plus advanced hook patterns (useEffectEvent, stable handler refs, init-once). Use last, only on code the earlier phases already flagged as hot or that runs in a loop, a list, or an animation frame. Never the first phase.
---

# Hot Paths (React Best Practices, Phase 7)

This is the last phase for a reason: micro-optimizations pay off only in hot paths — code that runs in a loop, over a list, or every animation frame. Applied to cold code they add complexity for nothing. Every finding in this phase must name the hot path it applies to; a micro-optimization with no hot path is not a finding.

## Checks — JavaScript micro-optimizations (P2, hot paths only)

### 1. `js-combine-iterations` — P2

- **Check:** chained `.filter().map()` / `.map().filter()` over the same array in a hot path.
- **Fix:** one loop (or `flatMap`) doing both in a single pass.

### 2. `js-flatmap-filter` — P2

- **Check:** `.map()` then `.filter()` where the map produces values the filter drops.
- **Fix:** `flatMap` returning `[]` for dropped items.

### 3. `js-index-maps` — P2

- **Check:** repeated `.find()` / linear search over the same array inside a loop.
- **Fix:** build a `Map` once, look up by key.

### 4. `js-set-map-lookups` — P2

- **Check:** `array.includes()` / `indexOf()` used as a membership test in a loop.
- **Fix:** a `Set` for O(1) lookups.

### 5. `js-cache-property-access` — P2

- **Check:** the same deep property (`obj.a.b.c`) read repeatedly inside a loop.
- **Fix:** cache it in a local variable before the loop.

### 6. `js-cache-function-results` — P2

- **Check:** a pure function called repeatedly with the same arguments in a hot path.
- **Fix:** a module-level `Map` cache keyed by the arguments. Say the cache's bound in the finding — unbounded is a leak.

### 7. `js-cache-storage` — P2

- **Check:** `localStorage`/`sessionStorage` read on every render or every call.
- **Fix:** read once, cache the value in module scope or state.

### 8. `js-length-check-first` — P2

- **Check:** an expensive comparison (`JSON.stringify(a) === JSON.stringify(b)`, deep-equal) run before a cheap length check that would already prove inequality.
- **Fix:** compare lengths first, then the expensive check.

### 9. `js-early-exit` — P2

- **Check:** a function that does setup work before checking the condition that makes it return.
- **Fix:** return early — guard clause first, work after.

### 10. `js-hoist-regexp` — P2

- **Check:** a `RegExp` literal or `new RegExp()` created inside a loop.
- **Fix:** hoist it to module level.

### 11. `js-min-max-loop` — P2

- **Check:** `.sort()` used only to take a min or max.
- **Fix:** a single loop tracking the min/max.

### 12. `js-tosorted-immutable` — P2

- **Check:** `.sort()` mutating an array that came from props or state.
- **Fix:** `.toSorted()` — same result, no mutation.

### 13. `js-batch-dom-css` — P2

- **Check:** several individual style assignments in a row (`el.style.x = ...; el.style.y = ...`), forcing a layout per assignment.
- **Fix:** one class change or a single `cssText` assignment.

### 14. `js-request-idle-callback` — P2

- **Check:** non-critical work (analytics, saving recent searches, prefetching) running synchronously on the main thread during a user interaction.
- **Fix:** `requestIdleCallback()` for the non-critical part, with a `setTimeout` fallback for browsers without it (Safari).

## Checks — advanced hook patterns (P2)

### 15. `advanced-use-latest` — P2

- **Check:** a callback prop in an effect's dependency array, re-running the effect every time the parent re-creates the callback.
- **Fix:** `useEffectEvent` (React 19) to read the latest callback without subscribing to it.
```tsx
const onSearchEvent = useEffectEvent(onSearch)
useEffect(() => {
  const t = setTimeout(() => onSearchEvent(query), 300)
  return () => clearTimeout(t)
}, [query])
```

### 16. `advanced-effect-event-deps` — P2

- **Check:** a value returned by `useEffectEvent` listed in a `useEffect` dependency array.
- **Fix:** remove it — Effect Event identity changes every render, so the effect re-runs every render. Depend on the reactive values only.

### 17. `advanced-event-handler-refs` — P2

- **Check:** an event handler stored in a way that goes stale (a closure over old state) or re-created on every render and passed down as a prop.
- **Fix:** store the handler in a ref (or `useEffectEvent` on React 19) so subscribers always call the latest version without re-subscribing.

### 18. `advanced-init-once` — P2

- **Check:** app-level initialization (auth check, SDK init, store setup) running on every render or every route change instead of once per app load.
- **Fix:** guard it to run once (module-level flag or a once-guard in the root layout).

## Version gates

- `useEffectEvent` (rules 15–16) needs React 19. On React 18, suggest the ref pattern (rule 17) instead and say so.
- `requestIdleCallback` (rule 14) needs a `setTimeout` fallback — Safari has no `requestIdleCallback`.

## Return contract

Return a findings list. Each finding: `file:line`, rule id, severity P2, one line on what's wrong, incorrect → correct code, **and the hot path it applies to** (the loop, list, or frame where this code runs). A micro-optimization without a named hot path is not returned. If nothing is hot, return one line: "no hot-path findings — micro phase skipped."
