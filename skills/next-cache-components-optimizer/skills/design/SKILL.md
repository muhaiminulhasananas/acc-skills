---
name: design
description: "Use after the cache audit, before any code changes: choose the caching model per route and content — data- vs UI-level 'use cache', cacheLife profiles, cacheTag strategy, Suspense placement, runtime-API extraction, and in-memory vs remote store — as a written plan the implement phase follows exactly."
---

# Design (Next Cache Components Optimizer, Phase 2)

Your job: turn the audit into a written caching plan. You write no code and change no files. The implement phase follows your plan exactly — so every decision must name the route, the mechanism, and the reason.

## What you receive

The audit return: setup, route table, baseline timings, findings. Plus the user's goal (which routes matter most) and constraints (for example, "product prices must never be stale for more than an hour").

## Steps

### 1. Decide per route: cache, stream, or leave dynamic

For each route in the audit table, pick exactly one primary strategy and justify it in one line:

- **Cache** — content is the same for many users and tolerates a lifetime (listings, product pages, blog posts, category pages). State the level: data-level (shared query) or UI-level (whole component/page).
- **Stream** — content is per-user or per-request (cart, greeting, preferences, search results for a unique query). It goes behind `<Suspense>` with a fallback in the static shell; it is never placed inside plain `use cache`.
- **Leave dynamic** — content that must be fresh on every request with no acceptable staleness. Say why no lifetime is acceptable; caution alone is not a reason.

A route with mixed content gets a split: cached shell + streamed dynamic islands, with the boundary named.

### 2. Assign a cacheLife to every cached entry

Use the verified profile table — never invent a profile name:

| Profile | `stale` | `revalidate` | `expire` | Use for |
| ------- | ------- | ------------ | -------- | ------- |
| `seconds` | 30s | 1s | 60s | Near-real-time data (note: short-lived — excluded from prerenders, becomes a dynamic hole) |
| `minutes` | 5m | 1m | 1h | Frequently changing lists |
| `hours` | 5m | 1h | 1d | Product listings, catalogs |
| `days` | 5m | 1d | 1w | Product detail, articles |
| `weeks` | 5m | 1w | 30d | Rarely changing content |
| `max` | 5m | 30d | 1y | CMS content with tag-based invalidation |
| `default` | 5m | 15m | never | Only when no better profile fits — and say why |

Rules:

- Every `use cache` gets an explicit `cacheLife`. The implicit `default` profile is a decision, not a default — record it when you choose it.
- Match the lifetime to the content's real change rate and the user's staleness tolerance. A lifetime longer than the tolerance is a bug, not an optimization.
- Short-lived profiles (`seconds`, `revalidate: 0`, `expire` under 5 minutes) never go in a prerendered shell — plan them as dynamic holes with a `<Suspense>` fallback.
- Never nest a short-lived `use cache` inside one without an explicit `cacheLife` — the build fails. If nesting is needed, give the outer scope an explicit lifetime first.
- Custom objects (`cacheLife({ stale, revalidate, expire })`, seconds) only when no profile fits; justify the numbers.

### 3. Design the tag strategy

- Give every mutable cached entry a `cacheTag` (for example, `'products'`, `'product-42'`, `'posts'`). Tags are the invalidation path — an entry with no tag and a long lifetime has no way to be refreshed early, and the plan must say so.
- One tag per entity type, plus per-item tags where single-item invalidation matters (`'product-42'` for a product edit, `'products'` for the listing). Reuse the same tag across functions that must invalidate together.
- Record, for each tag, which mutation invalidates it and by which call (`updateTag` vs `revalidateTag(tag, 'max')` vs `revalidatePath`). Prefer tags over paths — paths over-invalidate.

### 4. Design the static shell (Suspense placement)

For each route, draw the shell: what is static, what is cached, what streams.

- Push every await as deep into the tree as possible. A layout that awaits `params` at the top cannot be prerendered — pass the `params` promise down and await it inside a `<Suspense>` boundary instead. The same applies to `cookies()`, `headers()`, `searchParams`, and data fetches.
- Every runtime-API read and every uncached fetch gets a `<Suspense>` boundary with a real fallback (not an empty div) that ships in the shell.
- Random values and timestamps (`Math.random()`, `Date.now()`, `crypto.randomUUID()`) get an explicit decision per occurrence: `connection()` + `<Suspense>` for a unique value per request, or `use cache` to share one value until revalidation. (`performance.now()` is exempt — it is for telemetry.)
- Predictable values (module imports, `fs.readFileSync`, pure computations, synchronous embedded databases like `better-sqlite3` / `node:sqlite`) need no handling — they complete during prerender. If they must be per-request, call `connection()` before the query.
- `generateStaticParams` for known param values; App Shell + background ISR upgrade for unknown ones.

### 5. Choose the store: in-memory vs remote vs private

- **Default in-memory** — fine for build-time prerendering everywhere. For runtime reuse: self-hosted persists across requests; serverless (Vercel) typically does not. Record which applies.
- **`use cache: remote`** — only when runtime entries must be shared across instances AND the hit rate justifies a network roundtrip plus platform fees. Name the cache handler and the expected hit rate; if neither is known, the decision is "not yet — measure first".
- **`use cache: private`** — only when runtime data cannot be refactored out of the cached scope (compliance, or a refactor the user has refused). It lives only in the browser, never in the shared server cache. Prefer the refactor: read runtime values outside the cached scope and pass them as arguments (the argument becomes part of the cache key).
- **Never** put user-specific data in a shared cache entry. A `sessionId` passed as an argument creates a per-session entry — that is correct only when intended; record the intent.

### 6. Design prefetching

- Default: the router prefetches each route's App Shell. Leave it there unless a route proves otherwise.
- `prefetch={true}` on `<Link>`s where cached content depends on the link's URL data (`searchParams`, dynamic `params`) and the navigation must be instant. Each per-link prefetch costs a server invocation — list the links and the expected cost.
- `prefetch={false}` only where prefetching would waste server work (rarely-visited heavy routes); justify each one.

### 7. Write the plan

One section per route, in audit-table order, plus a global section for config changes (`cacheComponents`, `partialPrefetching`, `cacheMaxMemorySize` if self-hosted). Each route section states: strategy, level, `cacheLife`, tags, Suspense boundaries, prefetch, invalidation calls, and the expected effect on the baseline number (faster first load, faster navigation, fewer DB hits — with the baseline figure it should move).

## Return contract

Return exactly this, nothing else:

- **plan:** one section per route (strategy | level | `cacheLife` | tags | Suspense boundaries | prefetch | invalidation | expected effect on baseline).
- **config_changes:** exact config keys and values to set, with the reason for each.
- **store_decisions:** in-memory vs remote vs private per cached area, with the justification.
- **rejected_options:** decisions considered and rejected, with one line each (for example, "remote cache for listings — hit rate unknown, measure first").
- **open_questions:** anything the plan could not decide (needs the user's staleness tolerance, a hit-rate measurement, or a refactor decision).

## Rules

- No code, no file edits — a plan only. The implement phase writes the code.
- Every cached entry has an explicit lifetime and an explicit invalidation path, or the plan says plainly that it has none.
- Never invent a `cacheLife` profile, a config key, or an API. If the current Next.js version changed a name, check the docs with `browser.open` first and cite the version.
- Never cache per-user data in a shared entry. If the design would do that, the design is wrong — redesign it as streaming or `use cache: private`.
- A plan that ignores the baseline (no expected effect tied to a measured number) is incomplete — fix it before returning.
