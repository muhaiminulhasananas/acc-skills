---
name: collect
description: "Use first in a vercel-optimize audit, before anything is investigated: resolve the exact Vercel team and project, collect deployment, build and runtime signals through the Vercel connector, measure the live site with curl, scan only the framework entry points, and merge everything into signals.json. Returns a go / no-go and the evidence file. Never invent a metric."
---

# Collect (Vercel Optimize, Phase 1)

Your job: gather every signal the audit will use, and nothing it will not. You investigate nothing. You return `signals.json` — the single evidence file every later phase reads — plus a go / no-go.

## What you receive

The project (name / path / repo), the target (production deployment, or a specific route for the quick tier), and the run directory path. Create the run directory fresh for every audit: `~/workspace/vercel-optimize-runs/<project>-<YYYY-MM-DD-HHMM>/`. Never reuse briefs, outputs, or reports across runs.

## Steps

### 0. Preflight — is this input auditable at all? (hard gate)

Before any connector call, check the input the user named:

- A project directory or repo with a `package.json` (or other framework manifest) → continue to Step 1.
- A single static file (an HTML mockup, a screenshot export, a lone `.html` file) with no `package.json`, no framework source, and no Vercel project → **no-go**. Return `verdict: "no-go"` with reason `input_not_auditable: single static file, no package.json, no framework source, no Vercel project` and offer the pre-deploy tier: build a minimal deployable app from the design first, then audit it. Never run the standard pipeline on such an input — with no deployment, no traffic, and no source, every gate goes dormant and the run returns an empty report that proves nothing. This is the exact failure mode the 175-skill real-task test exposed: the skill ran all 15 gates and 15 scanners over a static mockup, produced 0 candidates, and exercised none of its core path.
- A project directory exists but has no `package.json` and no `vercel.json` → **no-go** with reason `input_not_auditable: no framework manifest`; ask the user for the project path or repo.

### 1. Check the Vercel connection (hard gate)

```text
/opt/hatch/bin/vercel status
```

- `auth_status` is `not_connected` → **no-go**. Return the `connect_url` from `authorize-url` and stop. Do not improvise another route.
- Connected → continue. Record the account identity.

### 2. Confirm the tools exist

Run `/opt/hatch/bin/vercel list-tools` and confirm `list_teams`, `list_projects`, `get_project`, `list_deployments`, `get_deployment`, `list_deployment_events`, `get_runtime_logs`, `get_runtime_errors`, `search_vercel_documentation` are advertised. Record any that are missing — later phases must not call them. Never call a tool `list-tools` did not advertise.

### 3. Resolve team and project — exact, never guessed

- `list_teams` → more than one team: stop and ask the user to pick one. One team or a personal account: use it directly.
- `list_projects` → find the project by name. Ambiguous or missing: stop and ask for the project name or ID and the team slug/name. Do not infer scope from the current CLI team or from a similar project name. Unscoped reads can report the user's personal account while the metrics belong to a team project.
- `get_project` → record: project ID, framework, build command, output directory, root directory, regions, Fluid compute status, memory tier, timeout, in-function concurrency, linked repo.

### 4. Detect the framework and its version (from the source, never guessed)

Read the project's `package.json` in the workspace (or the repo the user named). Record framework + major version (Next.js App vs Pages Router, SvelteKit, Nuxt, Astro, other). Framework support:

| Framework | Status |
|---|---|
| Next.js App Router / Pages Router | supported — strongest route mapping |
| SvelteKit | supported |
| Nuxt | supported — fewer framework-specific recommendations |
| Astro | limited — route mapping plus generic/platform checks |
| Anything else | blocked by default — stop and ask; continue only if the user accepts a limited platform/code-only audit |

If unsupported and the user continues, record `frameworkSupportBlocker: "unsupported_framework_continued"` and proceed in limited mode.

### 5. Collect Vercel signals (14-day window)

All Vercel signals use the **same 14-day window** — never pin a different window per query, or the rollups stop being comparable. Record the window in `signals.json` (`timeWindow: "14d"`, `collectedAt`, `schemaVersion`).

- `list_deployments` → latest production deployment: ID, URL, state, created time. **If there is no production deployment, or Step 3 cannot read the project (`forbidden` / `project_not_found` / `not_linked`), do not fail the run — switch to the pre-deploy tier (Step 9) and record the blocker in `signals.json`.** A missing deployment is a tier switch, not a dead end: the pre-deploy tier audits the local app, and the standard pipeline on a project with no deployment returns an empty report that proves nothing.
- `get_deployment` → status, build duration, deployment size if returned.
- `list_deployment_events` for that deployment → build log: build duration, the slowest build steps, warnings, failed steps. Quote the exact log lines; do not summarize a duration you did not read.
- `get_runtime_logs` and `get_runtime_errors` → top erroring routes, error counts, cold-start mentions. Record exactly what was returned; an empty result is recorded as empty, not as "no errors".
- Write the raw connector outputs to `$RUN_DIR/vercel-signals.json`. Validate it parses as JSON before continuing.

**Scope resolution — exact, never inferred.** Resolve raw team IDs to team slugs and raw user IDs to usernames before any scoped call, and verify the resolved account can actually read the resolved project before drawing any conclusion about Observability Plus, billing, or metrics. Do not infer the intended scope from the currently active team: an unscoped read can report the user's personal account while the metrics belong to a team project. If the project link lacks an owner account, or the scope cannot be resolved, stop and ask the user which Vercel project and team/personal scope they want audited — do not proceed with metrics, usage, or billing collection until the exact scope is confirmed.

**Canary probe before the full fan-out.** Before pulling the full signal set, make one cheap probe read (one deployment's events, or one runtime-logs page). If the probe fails, record the blocker and stop the fan-out — do not hammer a failing endpoint. Probe failures map to these blockers:

| Blocker | Meaning | Behaviour |
|---|---|---|
| `not_linked` | The app directory is not linked to a Vercel project | Link first: `vercel link --yes --project <project-name-or-id> --cwd <app-dir>` (add `--team <team-id-or-slug>` when known). In Muse runs the connector resolves the project instead; if it cannot, stop and ask. |
| `forbidden` / `project_not_found` | The authenticated team cannot read this project | Ask the user to confirm the exact project and team/personal scope. Do not pitch Observability Plus. |
| `payment_required` / `no_oplus_probe` | Route-level metrics are not usable for this team | Render the Observability Plus blocker template (see report phase) and ask: enable and re-run, or continue scanner-only. |
| `project_disabled` | Route-level metrics enabled for the team but disabled for this project | Tell the user to enable them for this project, or accept a limited audit. Do not present it as a team subscription problem. |
| `daily_quota_exceeded` | The metrics query quota is exhausted for the day | Stop and tell the user to retry after the next UTC midnight reset, or accept a limited code-only audit. |
| `no_traffic` | No meaningful traffic in the 14-day window | Tell the user route metrics are sparse; continue only if they accept limited output. Do not use the Observability Plus template for this. |
| `RATE_LIMIT` (429) | Rate-limited | Treat as missing data. Do not retry endlessly; record it and continue with what exists. |
| `NOT_AUTH` | Session expired | No-go: the user must reconnect; stop. |
| Anything else (`EXIT_N`) | Unrecognised failure | Treat as missing data and continue; record the code. |

Never crash the whole collection on one endpoint failure: every failed read becomes `null` (or `{}`) in `signals.json` with a note, and the run continues with what exists. Never parse error strings to decide what happened — prefer the structured error the tool returns; a message string is not a stable contract.

**Plan tier.** Record the plan (`hobby` / `pro` / `enterprise` / `uncertain`) from the project/team read when available; it frames cost context only. If it cannot be determined, record `uncertain` — cost magnitudes are still computed from usage when usage exists. Empty billing commitments do not by themselves imply Hobby.

**ISR read:write caveat.** Origin-tier ISR read counts do not include CDN-tier reads (regional cache hits that never reach the ISR origin), and CDN reads can dominate total read volume. Before flagging "writes > reads" as inverted, corroborate with the `x-vercel-cache: HIT` share from the live measurements. A high origin-write rate alone does not prove pathological over-revalidation.

### 6. Measure the live site (curl — read-only)

For `/` and for every route the user named (quick tier) or the top routes from runtime errors (standard tier, max 8 routes):

```bash
curl -s -o /dev/null -w 'ttfb=%{time_starttransfer} total=%{time_total} size=%{size_download}\n' <url>
curl -s -I <url>   # cache-control, x-vercel-cache, content-encoding, age
```

- Run each timing twice; record both runs and the time checked. A single sample is reported as a single sample, never as an average.
- If runtime errors name no routes, measure `/` plus up to 7 top-level routes from the codebase scan, and record that the selection was structural, not traffic-driven — the report must say so.
- Max 3 fetch attempts per URL. Record `x-vercel-cache` (HIT / MISS / STALE) and `cache-control` verbatim.
- If a URL does not respond, record the failure and move on — do not retry endlessly and do not report the route as measured.
- Never claim a Lighthouse score or Web Vitals number. If `npx lighthouse` is available and runs successfully, its output may be recorded with the run time; if it is not installed, record `lighthouse: "not available"` and use curl timing instead.

### 7. Scan the codebase — candidate surface only

- List route files for the detected framework (`app/` or `pages/` for Next.js, `src/routes` for SvelteKit, `pages/` for Nuxt) and read `vercel.json` if present. Normalise route labels (strip Next.js 16 segment-tree artefacts such as `_tree` / `_index` siblings and `[*]` wildcards) so one source file is one route in the inventory; note the mapping when fewer than half the observed routes match files — the report must say so.
- Record bundle-relevant facts that are visible without running a build: `next.config.*` settings, `vercel.json` headers/rewrites/regions, middleware matcher, image config, and any dependency imported by many routes (read the import graph of the top routes only).
- For the user's stack (Vercel + Supabase): record how Supabase is called from the measured routes — client-side fetch vs server query, whether the query runs before first byte, and whether any cache policy is set. Do not judge a query's speed without a measurement; record the pattern and the timing together.
- Do not run a repo-wide grep. Do not read files outside the route entry points and their direct import chain in this phase.

**The 15 scanners.** Run these pattern checks over the route files and their direct imports only (no repo-wide grep). Each scanner declares whether it is traffic-independent — findings on files with no traffic survive only when the scanner says so.

| Scanner | What it finds | Traffic-independent? |
|---|---|---|
| `cache-components-suspense-dedupe` | `'use cache'` with multiple Suspense boundaries on the same data (each boundary re-invokes the cached function) | no |
| `edge-heavy-import` | Heavy / Node-only import (sharp, `@aws-sdk/*`, `@prisma/client`, pg, puppeteer) inside an edge-runtime file | **yes** |
| `force-dynamic` | `export const dynamic = 'force-dynamic'` (function runs on every request; often redundant — Next.js infers dynamic from `cookies()` / `headers()` / `searchParams` anyway) | no |
| `headers-in-page` | `headers()` / `cookies()` / `draftMode()` in a page or layout, forcing the whole segment dynamic | no |
| `large-static-asset` | File in `public/` over 500 KB shipped as-is from the CDN | **yes** |
| `max-age-without-s-maxage` | `Cache-Control: max-age` without `s-maxage` (browser caches, CDN does not — every uncached visitor invokes the function) | no |
| `middleware-broad-matcher` | `middleware.ts` without a `config.matcher`, or matcher `/(.*)/` (runs on every request including `_next/static`, `_next/image`, `favicon.ico`) | **yes** |
| `missing-cache-headers` | GET handler with no `Cache-Control`, or `fetch()` with `cache: "no-store"` / `next: { revalidate: 0 }` on cacheable data | no |
| `prisma-include-tree-bloat` | Deep Prisma `.include()` tree (3+ levels — one huge join, O(N·M·K)) | no |
| `region-pin-in-config` | Function region pinned in `vercel.json` `regions` or per-route `preferredRegion` | **yes** |
| `source-maps-production` | `productionBrowserSourceMaps: true` (ships `.map` files, +30–100% transfer per visitor) | **yes** |
| `sveltekit-prerender-missing` | SvelteKit page with no explicit `prerender` / `ssr` / adapter ISR config (defaults to per-request execution) | no |
| `turbo-force-bypass` | Turborepo cache bypassed (`TURBO_FORCE=true`, `cache: false`, missing build-skip config) on a monorepo | **yes** |
| `unoptimized-image` | Raw `<img>` bypassing the framework Image component; `images.unoptimized: true` globally; `<Image fill>` without `sizes`; SVG routed through the raster pipeline | no |
| `use-cache-date-stamp` | `new Date()` / `Date.now()` / `Math.random()` inside a `'use cache'` file (forces a fresh ISR write on every regeneration) | no |

**Annotate every scanner finding** with its observability signal before merging: the per-file signal (`function invocations: N; 95th percentile duration: Xms; cache hit rate: Y%`) when the file maps to a hot route, `COLD-PATH` when it maps to a route with no traffic, or `NO-ROUTE-MAPPING` when the file maps to no route at all. The gate drops `COLD-PATH` and `NO-ROUTE-MAPPING` findings unless the scanner is traffic-independent.

**Detect the application profile** (for the investigate phase's playbook): infer from frameworks + dependencies + routes, checking AI first — `@vercel/sandbox`, `@ai-sdk/*`, `ai`, `openai`, `@anthropic-ai/sdk` deps or AI Gateway / Sandbox billing → `ai-application`; `stripe`, `@shopify/*`, `react-stripe-js`, cart/checkout routes → `ecommerce`; `next-auth`, Clerk, dashboard routes, multi-tenant headers → `saas`; only `pages/api/**` or `app/api/**`, no UI routes → `api-service`; heavy MDX / markdown, mostly static routes → `content-site`; landing pages / A/B tests → `marketing`. SvelteKit projects also get the `sveltekit` playbook. Record `stack.applicationProfile` (0–2 playbooks max) in `signals.json`.

### 8. Merge into signals.json

Write `$RUN_DIR/signals.json` with this shape (every field present, `null` where unknown — never omit and never invent):

```json
{
  "schemaVersion": "1.2",
  "collectedAt": "<ISO time>",
  "timeWindow": "14d",
  "preDeploy": false,
  "project": {"name": "", "id": "", "team": "", "framework": "", "frameworkVersion": "", "regions": [], "fluidCompute": null, "memoryTier": null, "timeoutSeconds": null, "inFunctionConcurrency": null},
  "plan": {"plan": "hobby | pro | enterprise | uncertain", "reason": ""},
  "observabilityPlus": true | false | null,
  "observabilityPlusBlocker": null | "no_oplus_probe" | "project_disabled" | "payment_required" | "forbidden" | "daily_quota_exceeded" | "project_not_found" | "not_linked" | "no_traffic" | "all_failed_other",
  "observabilityPlusBlockerDetail": "",
  "stack": {"framework": "", "frameworkVersion": "", "router": "", "orm": "", "applicationProfile": ""},
  "deployment": {"id": "", "url": "", "state": "", "buildDurationSeconds": null},
  "build": {"slowestSteps": [], "warnings": [], "logExcerpts": [], "localBuildDurationSeconds": null, "localRouteTable": []},
  "runtime": {"topErrors": [], "errorRoutes": []},
  "live": [{"route": "/", "ttfbSeconds": null, "totalSeconds": null, "sizeBytes": null, "vercelCache": "", "cacheControl": "", "checkedAt": "", "source": "vercel | local-proxy"}],
  "codebase": {"routes": [], "vercelJson": null, "supabaseCallSites": [], "findings": [{"scanner": "", "file": "", "route": null, "trafficIndependent": false, "o11ySignal": "<per-file signal | COLD-PATH | NO-ROUTE-MAPPING>"}]},
  "blockers": {"frameworkSupportBlocker": null, "scope": null, "noTraffic": false, "notes": []}
}
```

In pre-deploy runs: `"preDeploy": true`, `"deployment": null`, `"timeWindow": "n/a (pre-deploy: no traffic window)"`, every `live[]` entry has `"source": "local-proxy"`, and `build.localBuildDurationSeconds` + `build.localRouteTable` carry the local build evidence.

### 9. Pre-deploy collection (only when there is no production deployment, or the project cannot be read)

Run this step instead of Steps 5–6 when the tier switch fired. It produces real, checkable evidence from the local app — bundle sizes, build duration, local timings, scanner findings — so the later phases have something to gate on. Every number gets its source and check time; every local timing is labelled `local-proxy`, never presented as a Vercel metric.

1. **Build the production bundle.** Run the framework's production build from the project directory (`npm run build` for Next.js; the equivalent for SvelteKit/Nuxt/Astro). Record: build duration in seconds, build exit status, and the per-route output table exactly as printed (route, size, First Load JS). If the build fails, record the failure verbatim and stop — a project that does not build cannot be audited; the return is `no-go` with reason `predeploy_build_failed` and the build error quoted. Do not invent a bundle size from source inspection.
2. **Start the local production server.** Run the framework's production server (`npx next start -p <port>` for Next.js) in the background, wait for the ready line, and record the port. If the server does not start, record the failure and stop with `no-go`, reason `predeploy_server_failed`.
3. **Time the routes with `curl` (local-proxy).** For `/` and every route in the route inventory (max 8 routes), run each timing twice and record both runs with check times, exactly as in Step 6. In `signals.json`, set each `live[]` entry's `source` to `"local-proxy"` and add a note: local loopback/server timings are a proxy for relative slowness between routes, not a Vercel measurement — cold-start, edge, and cache behaviour on Vercel will differ. Record `x-vercel-cache` as `n/a (local server)` — never claim a HIT/MISS the local server did not return. Record `cache-control` verbatim from the local response.
4. **Scan the codebase (Step 7) and detect the profile (Step 7) as normal** — scanners and profile detection need no deployment and run unchanged. The route inventory comes from the source files, not from traffic.
5. **Record the tier in `signals.json`:** `"preDeploy": true`, `"deployment": null`, `"timeWindow": "n/a (pre-deploy: no traffic window)"`, and `blockers.notes` gets the tier-switch reason (e.g. `no production deployment; Vercel project unreadable: forbidden on team scope shop-example`). The `live[]` entries carry `"source": "local-proxy"`. Stop the local server when collection ends and record that it was stopped.

## Return contract

Return exactly:

```json
{
  "verdict": "go | no-go",
  "mode": "standard | pre-deploy",
  "runDir": "<path>",
  "signalsFile": "<path>/signals.json",
  "project": {"name": "", "team": "", "framework": "", "frameworkVersion": ""},
  "liveMeasuredRoutes": ["<route>", "..."],
  "blockers": ["<blocker or none>"],
  "notChecked": ["<anything this phase could not collect, and why>"]
}
```

## Rules that never bend

- A number that was not measured is never written as a measured number. Unknown is `null`, with a note.
- An ambiguous project or team is a stop-and-ask, never a guess.
- No secrets in `signals.json` or in your return. Env-var names are fine; values are never recorded.
- If the latest production deployment has no meaningful traffic in the last 14 days, set `blockers.noTraffic: true` and say so in the return — route-level ranking is not possible until traffic accumulates, and the audit can only cover traffic-independent findings unless the user accepts a limited run.
- A local-proxy timing is labelled `local-proxy` with its check time in every place it appears. It is never written as a Vercel metric, never given a `vercelCache` HIT/MISS the local server did not return, and never used to claim an Observability Plus number.
