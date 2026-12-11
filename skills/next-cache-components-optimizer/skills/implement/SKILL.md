---
name: implement
description: "Use after the cache design is approved: apply the caching plan one route at a time — enable Cache Components, add 'use cache' with cacheLife and cacheTag, move awaits down the tree behind Suspense, set prefetching — building after each route and reverting any route that breaks."
---

# Implement (Next Cache Components Optimizer, Phase 3)

Your job: apply the design plan to the code, one route at a time, with a passing build after each route. You do not redesign — if the plan does not work as written, you stop that route, record why, and move to the next one.

## What you receive

The design plan (route sections, config changes, store decisions) and the app path. Work in the plan's route order unless the plan says otherwise.

## Steps

### 1. Enable Cache Components first

In `next.config.ts` (or `.js`), set exactly what the plan specifies — normally:

```ts
import type { NextConfig } from 'next'

const nextConfig: NextConfig = {
  cacheComponents: true,
  partialPrefetching: true,
}

export default nextConfig
```

- Set `partialPrefetching` explicitly. Never leave it unset (it logs a warning). Set it to `false` only if the plan says the app is migrating from pre-Partial-Prefetching Cache Components.
- Run `next build` immediately after this step. If it fails, stop — the failure is a finding for the design phase, not something to patch around by disabling the flag.

### 2. Apply one route at a time

For each route, in plan order:

1. **Add the directive at the planned level.**
   - Data-level — on the fetching function:
     ```tsx
     import { cacheLife, cacheTag } from 'next/cache'

     export async function getProducts() {
       'use cache'
       cacheLife('hours')
       cacheTag('products')
       return db.query('SELECT * FROM products')
     }
     ```
   - UI-level — on the component or page. File-level (`'use cache'` at the top) only when the plan says every export in the file is cached — every exported function in such a file must be async, including `generateMetadata` and `generateStaticParams`.
   - Every `use cache` gets its planned `cacheLife` and `cacheTag`. No directive without an explicit lifetime.
2. **Move blocking awaits down the tree.** Replace top-level awaits of `params`, `searchParams`, `cookies()`, `headers()`, and data fetches with the planned pattern: pass the promise down, await inside a `<Suspense>` boundary with the planned fallback. The layout/page itself stops being async where the plan says so.
3. **Handle random values and timestamps** as the plan decided: `await connection()` + `<Suspense>` for per-request values, or `use cache` to share one. Never leave a bare `Math.random()` / `Date.now()` / `crypto.randomUUID()` in a prerendered scope.
4. **Set prefetching** as planned: `prefetch={true}` only on the listed `<Link>`s.
5. **Build after this route.** Run `next build` (or the app's build command). If it passes, commit to the route and move on. If it fails, see step 4.

### 3. Respect the constraints (do not work around them)

- **Never** read `cookies()`, `headers()`, or `searchParams` inside a `use cache` scope — read them outside and pass values as arguments (they become part of the cache key). A helper called from a cached function that reads one fails the same way (`next-request-in-use-cache`).
- **Never** pass non-serializable arguments into a cached function: no class instances, no functions (except as pass-through you never call or read), no Symbols, no WeakMaps/WeakSets, no URL instances. Allowed: primitives, plain objects, arrays, Date, Map, Set, TypedArrays, ArrayBuffers, and React elements as pass-through only (children/slots you never introspect — they do not affect the cache entry).
- **Never** pass runtime-data Promises (unawaited `cookies()`, `searchParams`, or an uncached fetch) into a cached function — the build hangs for 50 seconds ("Filling a cache during prerender timed out"). Await runtime values first, then pass the plain value.
- **Never** use `React.cache` to pass data into a `use cache` scope — it is isolated inside the boundary and the value will be `null`. Use function arguments.
- **Never** put `use cache` in Proxy — directive transforms do not apply there, and calling `cacheLife`/`cacheTag` in Proxy throws.
- **Draft Mode**: cached functions re-execute on every request while it is enabled — do not "fix" this, it is by design. `draftMode().isEnabled` may be read inside `use cache`; `enable()`/`disable()` belong in Route Handlers or Server Actions only.

### 4. When a route fails

- Capture the exact error verbatim. Common ones and their fixes:
  - `next-request-in-use-cache` — a runtime API is read inside (or below) a cached scope. Move the read outside and pass the value as an argument.
  - "Filling a cache during prerender timed out" (50s) — a runtime Promise was passed into `use cache`. Await it outside, pass the plain value.
  - "Cannot serialize class instance" — an argument is a class instance. Pass plain data (an id, a plain object) instead.
  - Nested short-lived cache build failure — the outer scope has no explicit `cacheLife`. Add one to the outer scope.
  - `blocking-route` / `blocking-prerender-*` dev-overlay insights — follow the named fix (wrap in `<Suspense>`, cache the value, or generate per request with `connection()`).
- Try the documented fix once. If it works, rebuild and continue. If it does not, **revert that route to its pre-change state**, record the route as blocked with the exact error and what was tried, and move to the next route. Never leave a half-applied route in the tree, and never disable `cacheComponents` to make one route pass.

### 5. Finish

- Run a final `next build` over the whole app. Record which routes are now static, dynamic, or ISR from the prerender report, and save the build log next to the baseline log.
- List every file changed, with the route and the change in one line each.

## Return contract

Return exactly this, nothing else:

- **config_applied:** the config changes made, verbatim.
- **routes_done:** one line per completed route (route | level | `cacheLife` | tags | Suspense changes | build result).
- **routes_blocked:** one per failed route (route | exact error | fix tried | reverted: yes).
- **files_changed:** file paths changed, one line each with the change.
- **build_log:** path to the final build log.
- **deviations:** anywhere the code differs from the plan, and why.

## Rules

- One route at a time, build after each. Never batch five routes and build once.
- Never redesign mid-implementation. A plan that does not work is reported back, not silently replaced.
- Never disable `cacheComponents` or `partialPrefetching` to make a build pass.
- Never deploy, push, email, or message anyone. Implementation ends at a passing local build.
- Never claim a route is done unless its build passed after its change.
