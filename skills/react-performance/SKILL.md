---
name: react-performance
description: Diagnose and fix React / Next.js performance in priority order — request waterfalls, bundle size, server work, client fetching, re-renders, and rendering cost — measuring before and after instead of applying folklore optimizations. Use when a React or Next.js page is slow, a bundle is bloated, or reviewing code for performance.
---

# React Performance

Measure, then fix the biggest term, in priority order: waterfalls and
bundle first (they gate everything), server work, client fetching,
re-renders, rendering, micro-costs last. Folklore memoisation before
profiling is waste. Detail: [references/waterfalls-bundle-server.md](references/waterfalls-bundle-server.md),
[references/client-rendering.md](references/client-rendering.md).

## Rule zero: measure
Profile before/after with the same scenario: React DevTools Profiler
(render counts/durations), browser Performance panel (long tasks, layout),
Lighthouse/Web Vitals (LCP, INP, CLS), bundle analyzer (first-load JS).
A change without a measured delta is a guess; keep or revert by numbers.
Note React Compiler (auto-memoisation, where adopted) changes the manual
memo calculus — know whether it is on before sprinkling `useMemo`.

## Priority index
| # | Category | Prefix | Matters when |
|---|---|---|---|
| 1 CRITICAL | Eliminating waterfalls | `async-` | sequential independent `await`s |
| 2 CRITICAL | Bundle size | `bundle-` | first-load JS, route imports, heavy libs |
| 3 HIGH | Server-side | `server-` | RSC, Server Actions, API routes, SSR |
| 4 MEDIUM-HIGH | Client data fetching | `client-` | SWR/TanStack/raw fetch in hooks |
| 5 MEDIUM | Re-render optimisation | `rerender-` | high-frequency state, fan-out |
| 6 MEDIUM | Rendering | `rendering-` | long lists, animation, hydration |
| 7 LOW-MEDIUM | JavaScript | `js-` | hot loops, allocations |
| 8 LOW | Advanced | `advanced-` | effect events, stable refs |

## 1. Waterfalls (usually the largest win)
Sequential `await`s add full network latency each. Cheap synchronous
conditions (props, flags, env) checked **before** awaiting remote data;
awaits deferred into the branch that uses them; independent work in
`Promise.all`; partial dependencies started early and awaited late
(start the fetch, do other work, await at use). `<Suspense>` boundaries
pushed close to the data so the page paints what it can while slow
sub-trees stream — reserve space (skeleton/`min-height`) against layout
shift. Server Components: parallelise through composition (sibling async
components under one Suspense boundary fetch concurrently; a parent
awaiting then rendering children serialises them).

## 2. Bundle size
Direct imports over barrel `index.ts` files (bundlers walk the whole graph;
direct imports commonly save 200–800ms first-load JS); Next.js 13.5+
`optimizePackageImports` automates this for listed packages, manual direct
imports still needed elsewhere. Statically analysable import paths (no
dynamic template paths defeating tree-shaking). `next/dynamic` / `React.lazy`
for heavy components (editors, charts, maps) below the fold or behind
interaction. Third-party scripts deferred (`next/script`
`afterInteractive`/`lazyOnload` for analytics/widgets). Conditional module
loading (load the PDF lib only when export is clicked). Preload on
hover/focus (`import()` warm-up) so click feels instant. Audit with
`@next/bundle-analyzer`; Turbopack improves build/tree-shaking speed.

## 3. Server work
Server Actions are public endpoints: authenticate **and** authorise inside
every `"use server"` function, never rely on client gating. `React.cache()`
dedupes per request (three components calling `getUser(id)` = one query);
LRU/`unstable_cache` for cross-request data that does not vary per user
(config, lookup tables) with explicit invalidation. Avoid duplicate
serialisation: same data into multiple Client Components serialises per
consumer — lift the client boundary, pass `children`. Hoist static I/O
(file/config reads) to module scope; **no mutable module-level state** in
RSC/SSR (shared across requests = cross-user race; use `headers()`/
`cookies()`/async context). Minimise RSC→client props (project fields,
paginate at the DB). Parallelise nested fetches (`Promise.all` per item,
bounded concurrency). Next.js 15 `after()` for non-blocking logging/
analytics/cache-warming after the response.

## 4. Client fetching
SWR/TanStack Query for shared server state: deduplication, caching,
revalidation — never hand-rolled `useEffect`+`fetch` per component for
shared data. Deduplicate global event listeners (one subscription manager,
not one per component instance). Passive scroll/touch listeners
(`{passive: true}`) so scrolling is not blocked awaiting `preventDefault`
that never comes. `localStorage`: version field with migration/discard on
schema change, minimal payload (synchronous, blocks main thread), cache
reads instead of reading per render.

## 5. Re-renders
Don't subscribe to state used only in callbacks (read via ref/getter at
event time). Extract expensive subtrees into memoised components with
stable props. Hoist default non-primitive props (`const EMPTY = []` module
scope) so identity is stable. Primitive effect dependencies over object
identity. Subscribe to derived booleans (`isOpen`) not raw values
(`scrollY`). Derive during render, never sync derived state via
`useEffect`. Functional `setState` for stable callbacks. Lazy state
initialisers for expensive initial values. Avoid memo for simple
primitives (`useMemo(() => x + 1)` is pure overhead; memo earns its keep
on identity and expensive computation). Split hooks with independent deps.
Interaction logic in event handlers, not effects. `startTransition` for
non-urgent updates, `useDeferredValue` for expensive renders fed by fast
input, `useRef` for transient frequent values that must not render.
Never define components inside components (new type each render defeats
reconciliation, unmounts children, loses state).

## 6. Rendering
Animate a wrapper `div` (GPU transform), not the SVG itself (paint).
`content-visibility: auto` (+ `contain-intrinsic-size`) for long lists —
browser skips offscreen rendering. Hoist static JSX out of components.
SVG coordinate precision trimmed (`10.123456` → `10.12`: bytes, sub-pixel
difference). Hydration no-flicker: inline script sets theme/locale on
`document.documentElement` before React mounts. Suppress hydration
mismatches narrowly on known-divergent leaves only, never whole trees.
React 19 `<Activity mode="visible|hidden">` for tab/accordion show-hide
preserving state vs unmount/remount. Ternary over `&&` for conditional
render (avoids rendering `0`/`""`). `useTransition` pending states.
Resource hints (`preload`/`preconnect`/`prefetch` via React DOM APIs).
`defer` (ordered, after parse) vs `async` (fire-and-forget) on scripts.

## 7. JavaScript micro-costs (hot paths only)
Batch DOM/CSS changes (class swap/`cssText`); `Map`/`Set` for repeated
lookups/membership (O(1) vs `includes` scan); cache property access/length
in loops; memoise pure functions with a module `Map`; combine
`filter().map()` into one pass/`flatMap`; length checks before expensive
comparisons; early returns; hoist RegExp out of loops; loop min/max over
`sort()` (O(n) vs O(n log n)); `toSorted()` where immutability matters;
`requestIdleCallback` for non-critical work.

## 8. Advanced
`useEffectEvent` values are stable — exclude from effect deps. Event-handler
refs for stable callbacks into memoised children. Init-once-per-app-load
guarded at module scope, not in effects (telemetry/loggers). `useLatest`
pattern for stable callback refs reading fresh values.

## Tools and vitals mapping
Bundle Analyzer (first-load JS), React Compiler (auto-memo), Turbopack
(builds), `optimizePackageImports`. LCP ← waterfalls, bundle, resource
hints. INP ← re-render, rendering, JS. CLS ← Suspense placement, image
dimensions. TBT ← bundle, JS, deferred third-party. FID (legacy) ← bundle,
hydration.

## Pitfalls
Memoising everything (comparison cost, stale-closure bugs); optimising
micro-costs while a waterfall costs seconds; `useEffect` data fetching
duplicated per component; layout shift from unreserved Suspense/image
space; server secrets or per-user data in cross-request caches.

## Verification gate
- [ ] Before/after measured on the same scenario (vitals + profiler)
- [ ] Waterfalls and bundle checked before re-render tuning
- [ ] No CLS regression from streaming/lazy changes
- [ ] Server Actions authenticated; no mutable module state

Additional worked material: [references/extra-depth.md](references/extra-depth.md).
