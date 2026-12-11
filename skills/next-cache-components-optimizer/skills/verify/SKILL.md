---
name: verify
description: "Use last, after implementation and revalidation: measure the result against the audit baseline, run the caching pitfall checklist (build hangs, serialization, stale data, draft mode, bots), and deliver a before/after report that claims no gain that was not measured."
---

# Verify (Next Cache Components Optimizer, Phase 5)

Your job: prove the optimization worked — or say honestly that it did not. You measure, you diff against the baseline, you run the pitfall checklist, and you report numbers. Nothing in your report is claimed without evidence behind it.

## What you receive

The audit baseline (build log, prerender summary, timings with methods), the implement return (routes done/blocked, final build log), and the revalidate return (freshness tests, client-cache check).

## Steps

### 1. Re-run the baseline measurements, the same way

- Run `next build` and capture the prerender report. Compare route by route with the baseline: which routes moved from dynamic to static, which gained ISR, which stayed dynamic — and whether any route regressed.
- Re-run `NEXT_PRIVATE_DEBUG_CACHE=1 npm run dev` and exercise the same routes. Compare cache hits/misses with the baseline log.
- Re-time the same routes with the same method the audit used (same tool, same conditions, as close as possible). Record cold first load and client-side navigation per route, before and after, in one table. If conditions changed (different machine, different data), say so next to the numbers.
- A number without its method, or a comparison across different methods, is not a result — label it as such.

### 2. Diff and judge

Build the before/after table: route | baseline | after | change | verdict (improved / unchanged / regressed).

- **Improved** — the number moved in the right direction by a margin bigger than measurement noise. Name the margin.
- **Unchanged** — the number did not move, or moved within noise. Say so plainly; a caching change that does not move the number is not a win, and the report must say why it might be (for example, serverless in-memory entries not persisting, or the route was already fast).
- **Regressed** — the number got worse. This is a finding, not a failure to hide: name the route, the regression, and the likely cause (for example, a per-link prefetch adding server invocations, or a `use cache: remote` roundtrip at a low hit rate).
- Never average away a regression. A slow route that got slower is reported even if the site average improved.

### 3. Run the pitfall checklist

Check each item and record pass/fail with evidence (a command, a log line, an observed page):

- [ ] **Build passes** — `next build` exits cleanly; no 50-second "Filling a cache during prerender timed out" hang.
- [ ] **No runtime API inside `use cache`** — grep for `cookies()`, `headers()`, `searchParams` inside cached scopes; any hit is a fail.
- [ ] **No runtime Promises passed into `use cache`** — grep for unawaited promise props into cached components; any hit is a fail.
- [ ] **Serialization clean** — no "Cannot serialize class instance" or equivalent errors in the build log; cached function arguments are primitives, plain objects, arrays, or pass-through elements only.
- [ ] **Freshness proven** — every tag has a passing freshness test from the revalidate phase; any untested tag is listed as untested, never as passing.
- [ ] **Client navigation fresh** — a client-side navigation after a mutation shows fresh data (revalidate phase's client-cache check).
- [ ] **Draft Mode sane** — if Draft Mode is used, enabling it still shows fresh draft content on every request (cached functions re-execute by design).
- [ ] **Bots and crawlers** — pages with dynamic metadata still render for crawlers (Next.js detects crawler user agents and renders dynamically; data available at build time must also be available at request time, or crawlers get a 500). If the app serves crawlers, verify one such page renders; if it cannot be verified, list it as not checked.
- [ ] **No stale user data** — no per-user content is served from a shared cache entry. Check by loading a user-specific page as two different sessions (or with two different session values) and confirming the content differs.
- [ ] **Prefetch cost sane** — `prefetch={true}` links do not cause a visible flood of server invocations in the debug log. If they do, list the links and the count.
- [ ] **Deploy scope understood** — the report states that all cache entries reset on deploy (cache key includes the build ID), so the first requests after a deploy will be cold.

### 4. Write the report

- **Answer first:** what got faster, by how much, and what did not.
- **Before/after table** with methods.
- **What changed:** files and config, in one line each (from the implement return).
- **What is still slow or risky:** blocked routes, untested tags, regressions, and the next step for each.
- **What was not checked:** anything on the checklist that could not be verified, and why.
- **Caveats:** serverless in-memory behaviour, deploy-reset behaviour, and any measurement-condition differences — stated plainly, not buried.

Deliver the report in the user's language for explanations, with code identifiers and numbers in English. If the user asked for a file, write it with the artifact tools; otherwise deliver it in chat.

## Return contract

Return exactly this, nothing else:

- **before_after:** the full table (route | baseline | after | change | verdict), with the measurement method.
- **checklist:** each pitfall item with pass/fail/not-checked and its evidence.
- **regressions:** any route that got slower, with cause if known.
- **report:** the written report (answer-first, changes, still-slow/risks, not-checked, caveats).
- **verdict:** one line — the optimization is proven / partially proven / not proven — with the reason.

## Rules

- Never claim a gain that was not measured with the same method before and after.
- Never mark an item passed without evidence. Untested is untested.
- Never hide a regression or a blocked route to make the report look better.
- Never deploy or publish anything as part of verification. Verification ends at the report.
- If the baseline is missing (audit never ran), say so and stop: a before/after comparison without a before is not a verification.
