---
name: next-cache-components-optimizer
description: "Use when a Next.js App Router site is slow, when adding or fixing caching in a Next.js app, or when migrating to Cache Components — optimize fetch cache, router cache, and cache components for speed: enable Cache Components, place 'use cache' at the right level with the right cacheLife and cacheTag, maximize the prerendered static shell, tune prefetching, and wire time-based and on-demand revalidation, with before/after measurements proving the gain. Do NOT use for the Pages Router, for static export, or for a one-line caching question."
---

# Next Cache Components Optimizer (Muse)

Make a Next.js App Router app fast by caching deliberately — not by caching everything, and not by guessing. Every change in this skill is grounded in the official Next.js documentation in `vercel/next.js` (read in full, 2026-11-16): the Caching guide, the Revalidating guide, and the `use cache` directive reference. There is no canonical third-party "cache-components skill" — the docs are the original, and this skill turns them into a measured, repeatable workflow.

## When to use

- A Next.js App Router site feels slow: slow first load, slow navigation, or repeated database/API hits for the same content.
- The user asks to add, fix, or review caching in a Next.js app.
- Migrating an app to Cache Components (`cacheComponents: true`) or adopting Partial Prefetching.
- A route shows the wrong data (stale content), or a build hangs or fails with a caching error.

## When NOT to use

- Pages Router apps — Cache Components is App Router only.
- `output: 'export'` (static export) — `use cache` is not supported there.
- A one-line question ("what does `cacheLife('hours')` do?") — answer directly from the reference below.
- Anything outside a Next.js app (for example the ExampleApp Android app) — this skill does not apply.

## The caching model in one page

Next.js 16 Cache Components (stabilized in `v16.0.0`; experimental in `v15.0.0`) works like this:

**Enable it** in `next.config.ts` (new `create-next-app` apps already have both):

```ts
const nextConfig: NextConfig = {
  cacheComponents: true,
  partialPrefetching: true,
}
```

Set `partialPrefetching` explicitly — leaving it unset logs a warning. Set it to `false` only while migrating an app that adopted Cache Components before Partial Prefetching. Both options will be removed in the next major release.

**`use cache`** marks an async function, component, page, or whole file as cacheable. Two levels:

- **Data-level** — cache a function that fetches or computes data (`getProducts()`, `getUser(id)`). Use when the same data is used across components, or cached independently from the UI.
- **UI-level** — cache an entire component or page. Use when the whole rendered output is reusable.

At file level (`'use cache'` at the top), every exported function is cached and must be async. Cached functions and components must be async.

**`cacheLife`** sets the lifetime. Pair every `use cache` with an explicit `cacheLife` — without one the implicit `default` profile applies and the behaviour is no longer visible at the call site.

| Profile | `stale` (client) | `revalidate` (server) | `expire` |
| ------- | ---------------- | --------------------- | -------- |
| `default` | 5m | 15m | never |
| `seconds` | 30s | 1s | 60s |
| `minutes` | 5m | 1m | 1h |
| `hours` | 5m | 1h | 1d |
| `days` | 5m | 1d | 1w |
| `weeks` | 5m | 1w | 30d |
| `max` | 5m | 30d | 1y |

Or a custom object in seconds: `cacheLife({ stale: 3600, revalidate: 7200, expire: 86400 })`. A cache is **short-lived** when it uses the `seconds` profile, `revalidate: 0`, or `expire` under 5 minutes — short-lived caches are automatically excluded from prerenders and become dynamic holes instead. Nesting a short-lived `use cache` inside one without an explicit `cacheLife` fails the build during prerendering.

**Where cached content lives.** A cached function's output is serialized into an RSC payload. `cacheLife` sets how long each copy stays fresh:

- **Prerendered output** — HTML + RSC payload on disk (self-hosted) or durable platform storage behind a CDN. This is the static shell.
- **Shared store** — by default a per-instance, in-memory LRU. On serverless it typically does **not** persist across requests; on self-hosted it does (control size with `cacheMaxMemorySize`). `use cache: remote` moves it to a durable shared cache handler (Redis/KV) — a network roundtrip that only pays off at a high hit rate, and usually incurs platform fees.
- **Browser (router cache)** — the payload from a navigation or prefetch is kept fresh for the `stale` window. The client router enforces a **minimum 30-second stale time** regardless of configuration. The `x-nextjs-stale-time` response header coordinates server and client lifetimes. `use cache: private` results live only here.

All stores are scoped to one deployment: a new deploy starts fresh, because the cache key includes the build ID (or `deploymentId` if configured). The cache key also includes a secure hash of the function (location + signature), the serialized arguments, and (dev only) an HMR refresh hash. Variables captured from outer scopes become part of the key automatically.

**Revalidation — two strategies, often paired:**

- **Time-based** — `cacheLife` refreshes automatically after the set duration.
- **On-demand** — `cacheTag('products')` inside `use cache`, then invalidate after a mutation: `revalidateTag('products', 'max')` (stale-while-revalidate, Server Actions and Route Handlers) or `updateTag('products')` (immediate expiry, Server Actions only, read-your-own-writes — the user sees their change at once; also refreshes the calling route and invalidates client cache entries). `revalidatePath('/profile')` invalidates a whole route — prefer tags, they target server data more precisely and avoid over-invalidation.

**The static shell (Partial Prerendering, PPR)** — the default with Cache Components. At build time Next.js renders the route tree: `use cache` results and predictable values (module imports, `fs.readFileSync`, pure computations) join the static shell; `<Suspense>` fallbacks join the shell while the content streams at request time. The deeper async work sits in the tree, the more of the page can be prerendered — pass `params`/`searchParams` promises down and await them inside a `<Suspense>` boundary instead of awaiting at the layout/page top. `generateStaticParams` prerenders known URLs; unknown URLs get the App Shell instantly, then upgrade in the background (ISR).

**Prefetching (Partial Prefetching)** — the router prefetches each route's App Shell by default. To also prefetch cached content that depends on a link's URL data (`searchParams`, dynamic `params`), set `prefetch={true}` on that `<Link>`. Each per-link prefetch costs a server invocation.

## Phases — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Audit | `skills/audit/SKILL.md` | Inventory the app and measure the baseline: Next.js version, config, which routes cache what, build/prerender report, debug-cache log, timings |
| 2. Design | `skills/design/SKILL.md` | Choose the caching model per route and content: data- vs UI-level, cacheLife profiles, cacheTag strategy, Suspense placement, runtime-API extraction, remote vs in-memory |
| 3. Implement | `skills/implement/SKILL.md` | Apply the changes: enable Cache Components, add directives, move awaits down the tree, set prefetching — one route at a time, build after each |
| 4. Revalidate | `skills/revalidate/SKILL.md` | Wire freshness: time-based lifetimes, tag-based invalidation in mutations, ISR for dynamic params, stale-content checks |
| 5. Verify | `skills/verify/SKILL.md` | Measure again, diff before/after, run the pitfall checklist (build hangs, serialization, stale data, draft mode, bots), report the result |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the files on disk and the build output before the next phase starts.

## Rules that never bend

- **Measure before and after.** No caching change is claimed as an improvement without a before/after number (build prerender report, response time, or navigation timing). A change with no measured gain is reported as unproven, not as a win.
- **Never cache what must be fresh.** Data that depends on the current user, request, or moment (`cookies()`, `headers()`, `searchParams`, `params`, `Math.random()`, `Date.now()`, `crypto.randomUUID()`) is never placed inside plain `use cache` — read it outside the cached scope and pass the value as an argument, wrap it in `<Suspense>` with `connection()` for per-request values, or use `use cache: private` when it cannot be refactored. Direct runtime-API access inside `use cache` fails with `next-request-in-use-cache` (and on a dynamic route it can pass `next build` and fail under `next start`).
- **Never claim what wasn't run or seen.** Build output, timings, and cache behaviour are reported only from actual runs. A `next build` that was never run is never described as passing.
- **Stale is a decision, not an accident.** Every cached entry has an explicit lifetime and an explicit invalidation path (tag or time). If a piece of content has no invalidation path, say so — do not ship it cached.
- **One route at a time.** Implement and verify per route; a failure in one route never blocks the audit of the others, and a broken route is reverted, not worked around silently.
- **Serverless honesty.** On Vercel/serverless, in-memory runtime entries do not reliably persist across requests — build-time caching still works, runtime reuse does not. Say this plainly when it applies; recommend `use cache: remote` only when the hit rate justifies the roundtrip and the platform cost.
- **No secrets, no outward action without approval.** Never paste tokens, passwords, or API keys into chat or skill files. Never deploy, push, email, or message anyone as part of this skill without the user's explicit approval for that action.

## User context (the user)

- **ShopExample** (his startup, Next.js on Vercel) is the natural home for this skill: product listings, shop pages, and category pages are the cacheable content; cart, checkout, and per-user data stream behind `<Suspense>`. Vercel is serverless — in-memory runtime caching will not persist across requests, so build-time prerendering and prefetching carry the win.
- **ExampleApp** is an Android app — this skill does not apply to it.
- **HSC Chemistry** study work is in Bengali; this skill's technical output stays in code and English identifiers, with explanations in the user's language when asked.
- Deployments go through Vercel (his preferred host). Never deploy or change production config without his explicit approval.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase, briefed with the sub-skill file.
- `muse.read` / `muse.exec` — read `next.config.*`, `package.json`, route files; run `next build`, `NEXT_PRIVATE_DEBUG_CACHE=1 npm run dev`, timing checks.
- `browser.search` / `browser.open` — check the current Next.js docs when a behaviour is version-dependent; copy doc URLs verbatim, never guess them.
- `muse.memory_search` — check what is already known about the app (ShopExample's routes, earlier caching decisions) before auditing from scratch.
- Artifact tools — write the before/after report as a document when the user asked for a file.

## Worked example

**ShopExample shop listing is slow.** Audit finds Next.js 16, `cacheComponents` off, the listing page awaiting a database query at the page top, no tags, no prefetch. Design: `use cache` + `cacheLife('hours')` + `cacheTag('products')` on the listing query (data-level, shared across the listing and search pages), the per-shop page cached at UI level with `cacheLife('days')`, cart and user-specific blocks moved under `<Suspense>`, `prefetch={true}` on search-result links. Implement enables `cacheComponents: true` and `partialPrefetching: true`, applies the changes one route at a time, builds after each. Revalidate wires `updateTag('products')` into the product-edit Server Action and `revalidateTag('products', 'max')` into the stock-sync Route Handler. Verify measures: listing first load and navigation time before vs after, confirms the edit action shows fresh data immediately, and reports the numbers — no gain is claimed that was not measured.

**Example 2 — stale content after an edit.** A user edits a product price, reloads, and still sees the old price. Audit finds the product page cached with `cacheLife('days')` and no `cacheTag`, and the edit Server Action calls nothing to invalidate. Design assigns `cacheTag('product-42')` plus the shared `'products'` tag and picks `updateTag` for the edit action (read-your-own-writes: the editor must see the change at once). Revalidate wires `updateTag('products')` and `updateTag('product-42')` into the action and proves it: edit the price, reload, confirm the new price appears immediately, and confirm a client-side navigation shows it too. Verify records the freshness test as passed and notes the listing's `revalidateTag('products', 'max')` path for the stock-sync webhook separately.

**Example 3 — build hangs after enabling caching.** After adding `use cache`, `next build` hangs for 50 seconds and fails with "Filling a cache during prerender timed out". Audit captures the exact error and finds the page passes an unawaited `cookies()` promise as a prop into the cached component. Implement reverts that route, awaits the cookie value outside the cached scope, and passes the plain string as an argument instead. The build passes, and verify records the route as fixed with the error and the fix in the report.
