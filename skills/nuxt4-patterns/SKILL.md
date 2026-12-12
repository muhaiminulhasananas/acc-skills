---
name: nuxt4-patterns
description: Build and debug Nuxt 4 apps — hydration-safe first renders, SSR-correct data fetching with useFetch/useAsyncData versus $fetch, per-route rendering and caching via routeRules, lazy loading and lazy hydration, and payload trimming. Use when a Nuxt app has hydration mismatches, double-fetching, wrong rendering mode per route, or heavy payloads.
---

# Nuxt 4: render deterministically, fetch once, cache per route

Most Nuxt bugs are really SSR-boundary bugs: something differed between the
server render and the client's first render, or data was fetched in a way
that bypassed the payload and fetched twice. Keep those two boundaries clean
and the rest is tuning.

## Hydration: the first client render must match the server's

Anything non-deterministic or browser-only in SSR-rendered markup breaks this:
`Date.now()`, `Math.random()`, `window`/`localStorage` reads, locale-dependent
formatting that differs server vs client, and markup driven by the URL
fragment (`route.fullPath` — fragments never reach the server). Fixes, in
order of preference:

1. Make it deterministic (compute on the server, pass via payload/state).
2. Defer it to `onMounted()` and render a stable placeholder first.
3. Isolate it in `<ClientOnly>` or a `.client.vue` component.
4. `ssr: false` for a route only when the whole route is genuinely
   browser-only (dashboards behind auth are the usual case) — never as a
   blanket cure for a mismatch you have not located, since it trades away
   SEO and first paint.

Use Nuxt's `useRoute()` composable, not vue-router's, so server and client
agree on route state.

## Data fetching: pick by who triggers it

- **Page/component data needed for first paint:** `await useFetch(url)` —
  runs on the server, serializes into the payload, and hydrates without a
  second request. Use `pick` to trim fields you do not render; payload size
  is page weight.
- **Composed or non-`$fetch` sources:** `useAsyncData(key, handler)` with a
  stable, meaningful key (derived from route params) so caching and refresh
  behave predictably. Handlers must be side-effect free — they may run on
  server and again on client.
- **User-triggered actions and writes:** `$fetch` in the event handler. Using
  top-level `$fetch` for page data is the classic double-fetch / empty-first-
  paint bug.
- **Non-critical data:** `lazy: true` / `useLazyFetch`, with real pending UI
  (`status === 'pending'`), so navigation is not blocked. `server: false`
  only for data irrelevant to SEO and first paint.

```ts
const route = useRoute()
const { data: article, status, error } = await useAsyncData(
  () => `article:${route.params.slug}`,
  () => $fetch(`/api/articles/${route.params.slug}`),
)
const { data: comments } = await useFetch(
  () => `/api/articles/${route.params.slug}/comments`,
  { lazy: true, server: false },
)
```

Always render the `error` state deliberately; an unhandled fetch error that
leaves a blank section is worse than an honest message with a retry
(`refresh()`).

## Route rules: strategy per route group

Rendering/caching is not one global choice. In `nuxt.config.ts`:

```ts
export default defineNuxtConfig({
  routeRules: {
    '/': { prerender: true },          // marketing: static at build
    '/products/**': { swr: 3600 },     // catalog: cached, revalidate behind
    '/blog/**': { isr: true },         // content: regenerate incrementally
    '/admin/**': { ssr: false },       // app shell: client-rendered
    '/api/**': { cache: { maxAge: 3600 } },
  },
})
```

Match the rule to freshness and personalization: anything per-user must not
sit behind a shared cache rule, and SWR/ISR semantics depend on the hosting
platform — verify behavior on the actual deployment target, not just locally.

## Performance: split at route boundaries first

Nuxt already code-splits by route; keep routes meaningful before micro-
splitting components. Then: `Lazy`-prefixed components for heavy below-the-
fold UI, gated with `v-if` so the chunk loads only when needed; lazy
hydration (`hydrate-on-visible` / idle strategies) for interactive islands
that are not immediately used — noting that passing new props to a lazily
hydrated component triggers hydration immediately, and lazy hydration applies
to single-file components. Use `NuxtLink` for internal navigation so prefetch
of route chunks and payloads works.

## Debugging a hydration mismatch

Reproduce with the exact route and data, read the console warning's component
path, and diff server HTML against first client render around that node.
Usual culprits: dates/times, random ids, browser APIs, fragment-driven state,
invalid HTML nesting that the browser "repairs" differently than the server
emitted (e.g. `<div>` inside `<p>`). Fix the cause at that node; do not paper
over with `ssr: false` on the page.

## Verification gate

Hard-refresh the route: no hydration warnings, one network fetch for page
data (not two), payload contains only rendered fields, route rule behavior
confirmed (cache headers / prerendered output) on the target platform, and
lazy sections show pending UI rather than layout collapse.

## Pitfalls

- Top-level `$fetch` for SSR data.
- Unstable `useAsyncData` keys causing refetch storms or stale cross-page data.
- Shared-cache route rules over personalized content.
- `ClientOnly` wrapped around half the page to silence one mismatch.
- Formatting dates with the runtime's locale on both sides and expecting
  identical strings.
