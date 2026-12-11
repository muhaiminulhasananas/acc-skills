---
name: audit
description: "Use when starting a Next.js caching optimization: inventory the app (Next.js version, cache config, routes, data-fetching patterns) and measure the baseline — build/prerender report, debug-cache log, and timings — before any change is made."
---

# Audit (Next Cache Components Optimizer, Phase 1)

Your job: produce a measured baseline and a complete inventory. You change nothing. You return facts the design phase can build on — and a baseline the verify phase can compare against.

## What you receive

The app path (repo or folder), the user's goal (which routes or pages feel slow, if named), and any context the orchestrator already has (for example, ShopExample's routes, earlier caching decisions).

## Steps

### 1. Check what is already known

- Run `muse.memory_search` on the app and its caching history first. The user's own records outrank a fresh guess — if a route's caching was already decided, record it and do not re-audit it from zero.
- Note anything already known in your return.

### 2. Inventory the setup

Read (never edit) and record:

- **Next.js version** from `package.json` — Cache Components needs v16 (stabilized `v16.0.0`; experimental in `v15.0.0`). Record the exact version. If below v15, stop and say so: the Cache Components model does not apply.
- **`next.config.*`** — `cacheComponents`, `partialPrefetching`, `output` (if `'export'`, stop: `use cache` is not supported), `cacheMaxMemorySize`, `cacheHandlers`, `deploymentId`, `experimental` flags.
- **Deployment target** — Vercel/serverless or self-hosted Node/Docker. This decides whether in-memory runtime entries persist (self-hosted: yes; serverless: typically no).
- **Router type** — App Router only. Pages Router routes are out of scope; list them as such, do not audit them as cacheable.

### 3. Inventory every route's caching

For each route in `app/` (page, layout, loading, route handlers), record:

- Does it use `use cache` (file / function / component level), `use cache: private`, `use cache: remote`, `unstable_cache`, or `fetch` caching? Quote the directive and its `cacheLife`/`cacheTag` if present.
- Does it await runtime data at the top level — `cookies()`, `headers()`, `searchParams`, `params`, `connection()` — or call `Math.random()`, `Date.now()`, `crypto.randomUUID()` during render? These block prerendering or force per-request rendering; list each occurrence with file and line.
- Does it have `<Suspense>` boundaries, and what do they cover (data fetch, runtime API, whole page)? A page with no boundary and a top-level await has no static shell.
- Does it use `generateStaticParams` (known params) or rely on ISR/App Shell for unknown params?
- Are mutations wired to invalidation — `revalidateTag`, `updateTag`, `revalidatePath` — and if so, in which Server Action or Route Handler?
- Prefetching: which `<Link>`s set `prefetch={true}`, `prefetch={false}`, or leave the default (App Shell only)?

Present this as a table: route | caching today | blocking awaits | Suspense | invalidation | prefetch. A route you could not classify goes in an "unclassified" row with the reason — never force it into a category.

### 4. Measure the baseline (run it, don't guess it)

- Run `next build` (or `npm run build`) and capture the prerender report: which routes are static (○), dynamic, or ISR, plus build time. Save the output to `~/workspace/next-cache-audit/<app>-baseline-build.log`.
- Run the dev server once with verbose cache logging and exercise the slow routes: `NEXT_PRIVATE_DEBUG_CACHE=1 npm run dev`. Record cache hits/misses per route from the log. Console logs from cached functions appear with a `Cache` prefix in development.
- Time the routes the user named (and the three slowest from the build report): cold first load and client-side navigation. Record the numbers with the method used (for example, browser timing, `curl` timings, or Web Vitals). No number without its method.
- If the build fails, capture the exact error verbatim — do not paraphrase it. A build hang (50-second "Filling a cache during prerender timed out") is a finding, not a blocker: record which route hung and what it awaited.

### 5. Classify the findings

Group what you found into:

- **Quick wins** — missing `cacheLife` on an existing `use cache`, a top-level await that can move down the tree, a missing `<Suspense>` boundary.
- **Structural** — `cacheComponents` off, no static shell on a key route, no tag strategy for mutable content.
- **Risks** — user-specific data inside a cached scope, runtime Promises passed into `use cache` (build-hang risk), class-instance or function arguments (serialization failure), Draft Mode in use.
- **Out of scope** — Pages Router, static export, non-Next.js parts of the project.

## Return contract

Return exactly this, nothing else:

- **setup:** Next.js version, `cacheComponents` on/off, `partialPrefetching`, `output`, deployment target, router type.
- **route_table:** one row per route (route | caching today | blocking awaits | Suspense | invalidation | prefetch), plus unclassified rows with reasons.
- **baseline:** build log path, prerender summary (static/dynamic/ISR counts), cache debug findings, timings with method, for each measured route.
- **findings:** quick wins, structural items, risks, out-of-scope — each with file and line where applicable.
- **already_known:** what the user's own context already answered (or "nothing").
- **not_checked:** anything you could not measure or read, and why.

## Rules

- Change nothing. No edits, no config changes, no deploys.
- Never claim a timing you did not measure, or a route classification you did not read.
- Never present a build as passing unless you ran it and it passed.
- If the app is below Next.js 15, or uses `output: 'export'`, or is Pages Router only — stop after step 2 and say so; do not invent a baseline for a model that does not apply.
- A failed step never discards the audit — record the failure, keep the rest, and name what is missing.
