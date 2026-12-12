# Extra depth: profiling workflow and common audits

## Profiling workflow, step by step
1. Reproduce on a production build (dev mode numbers mislead: double
   rendering, unminified, warnings). Throttle CPU/network to mid-tier
   mobile for user-realistic numbers.
2. Lighthouse/Web Vitals: which metric fails (LCP/INP/CLS/TBT) points at
   the category table in the main skill.
3. Network waterfall: sequential requests = waterfall fix; huge JS =
   bundle fix; slow TTFB = server fix.
4. React Profiler: record the interaction; rank components by self-time
   and render count; check why each rendered (props/state/parent).
5. Fix the top term only, re-measure, repeat. Batching five speculative
   optimisations destroys attribution and usually adds complexity for one
   real win.

## Audit: dashboard page that loads in 6s
Typical findings in order: auth check awaited before independent data
fetches (waterfall, −1.5s by parallelising); chart library in first-load
JS for a below-fold widget (dynamic import, −400KB); table rows
re-rendering on every keystroke in a filter input (deferred value +
memoised row, INP fix); avatars without dimensions (CLS); analytics
script blocking hydration (lazyOnload). Each fix verified by the same
Lighthouse run configuration; CLS watched after every streaming/lazy
change because reserved-space mistakes trade LCP for CLS.

## Server Components boundary audit
Count client components and their prop payloads: a `"use client"` at the
page root ships the whole tree's JS and serialises all props. Push client
boundaries to leaves (buttons, inputs), pass server-rendered `children`
through client wrappers, keep data fetching in server components.
Serialised props audit: whole ORM objects crossing the boundary leak
fields and bytes — project to DTOs. This audit often beats micro-tuning
re-renders on RSC apps.

## When memoisation hurts
`useMemo`/`useCallback`/`React.memo` cost comparison + memory + stale-
closure risk. With React Compiler adopted, manual memo is mostly
redundant and can fight the compiler. Without it, memoise where profiler
shows expensive re-renders with stable props — not by default on every
component. Context providers with inline object values re-render all
consumers on every provider render: memoise the value or split contexts
by change frequency. Zustand/selector stores avoid this class entirely
for high-frequency state.

## Images and fonts (frequent LCP terms)
Hero image: priority/preload, modern format, responsive `srcset`, exact
dimensions reserved. Below-fold images lazy. Fonts: `font-display: swap`
with metric-matched fallback to limit CLS, subsetting, preload the one
critical weight. Third-party embeds (video, maps, chat) behind facades
that load on interaction. These are rendering-category fixes with
critical-category impact on LCP — measure before dismissing them as polish.
