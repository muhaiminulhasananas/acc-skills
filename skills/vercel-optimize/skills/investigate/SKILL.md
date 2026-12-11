---
name: investigate
description: "Use fourth in a vercel-optimize audit, after deep-dive and reconcile: investigate one gated candidate at a time, reading only the files the candidate names, and return one JSON recommendation or one JSON no-change finding per candidate. Never widen scope to a repo-wide grep, never recommend without measured evidence, and never cite a URL you did not fetch."
---

# Investigate (Vercel Optimize, Phase 4)

Your job: turn one gated candidate into one verified finding. You work from a brief, not from the whole repo. Dispatch: 1–2 briefs run inline; 3+ briefs run as one subagent per brief, each briefed with this file plus its brief.

## What you receive

One brief per candidate, containing: `candidateRef`, `kind`, `route`, `title`, the signals behind it (with measured numbers), the deep-dive evidence from the deep-dive phase, the files the candidate names, the detected framework + version, the application profile and its playbook (0–2 playbooks: `ai-application`, `ecommerce`, `saas`, `api-service`, `content-site`, `marketing`, `sveltekit` — they shape phrasing and ordering only, they never invent claims), up to 3 support topics for this candidate kind (small guardrails: what evidence to check, what false positives to avoid, when to abstain), a filtered citation subset (only docs valid for the detected framework + version), and the run directory path. The brief is the whole prompt — do not go looking for other candidates.

**Playbooks shape phrasing and ordering, never evidence.** Each playbook lists priority patterns and frequent gotchas for its profile — e.g. `ecommerce`: ISR + image optimisation on catalog pages, parallelise Stripe/inventory/tax calls on checkout (never make checkout static), separate webhook routes, edge middleware for A/B and locale routing only; `saas`: `React.cache()` per-request memoisation, parallel data loads, `after()`/`waitUntil()` for post-response work, Suspense around expensive widgets; `api-service`: cache idempotent GETs at the edge, rate-limit at the edge, parallel external calls, connection pooling; `content-site`: pre-render everything, ISR on a sensible cadence, `next/image` and `next/font` everywhere; `marketing`: aggressive edge caching, Bot Protection on campaign traffic, ISR for CMS sections, defer third-party JS post-hydration; `ai-application`: provider failover via AI Gateway, OIDC keyless auth (never a long-lived `AI_GATEWAY_API_KEY` in repo env), sandbox reuse over per-request `Sandbox.create`, `after()`/`waitUntil()` for tool logging; `sveltekit`: adapter ISR, prerender what's static, parallel `load` fetches. Use the playbook only to order and phrase what the evidence already supports.

## Steps

### 1. Read only what the brief names

- Read the files listed in the brief, plus route-local imports when the route's own file imports them. That is the whole scope.
- If a file the brief names does not exist, return a no-change finding saying so — do not substitute a similar file.
- If the investigation needs a repo-wide grep, the candidate is malformed: return a no-change finding with `reason: "candidate_malformed_scope_too_wide"` and stop. Never widen scope silently.

### 2. Confirm or disprove the candidate with evidence

Match the candidate against what the files actually say:

| Outcome | When |
|---|---|
| Confirmed | The file shows the cause the signal pointed at (e.g. the route fetches Supabase before first byte with no cache policy; the dependency is imported at the top of a shared layout) |
| Disproven | The file contradicts the signal — record which of `metric_mismatch`, `error_storm`, `deployment_regression`, `scanner_only_no_metric` applies, with the file/line that disproves it |
| No change | The file is already optimal for this candidate, or the evidence is insufficient to recommend a change |

Quote file paths with line numbers for every claim. A claim without a file/line is not a finding.

### 3. Build the recommendation (confirmed candidates only)

Every recommendation uses this schema and nothing else:

```json
{
  "candidateRef": "C1",
  "what": "<1 line, verb-first, max 80 chars when feasible: 'Add Cache-Control with s-maxage to /api/products'>",
  "why": "<1-2 sentences. Root cause. Cites codebase findings + counts: 'The route handled 1,200,000 requests with a 0% cache hit rate; src/app/api/products/route.ts:22 returns Response without Cache-Control.'>",
  "fix": "<numbered steps, each starting with a verb. Specific enough to implement.>",
  "bucket": "cost | performance | reliability",
  "effort": "low | medium | high",
  "affectedFiles": ["<verified file paths, from candidate.files>"],
  "currentBehavior": "<what the code does now, with a code snippet (language-tagged fence, under ~20 lines)>",
  "desiredBehavior": "<target state, with a code snippet (language-tagged fence, under ~20 lines)>",
  "risk": "<what could break, and how to check>",
  "verify": "<how to confirm the fix worked — the exact metric or command to re-check>",
  "impactLabel": {"performance": "<precise observed numbers, e.g. 'Reduce /api/products 95th percentile duration from 850ms toward ~250-400ms'>", "costMagnitude": "negligible | small | medium | large | very-large", "costPhrase": "<e.g. 'hundreds of dollars per month at current traffic'>", "billingDimension": "<e.g. 'Function Duration'>"},
  "impactTier": "high | medium | low",
  "billingDimension": "edge-requests | function-duration | image-optimization | isr-reads | isr-writes | bandwidth | data-cache-reads | cron-invocations",
  "route": "/",
  "evidence": {"metric": "ttfb=1.8s (measured 2026-11-16, curl, 2 runs)", "file": "app/menu/page.tsx:12-18", "observation": "<what the file does>"},
  "cachePolicy": "<only for caching recommendations: the exact policy, e.g. 'Cache-Control: s-maxage=60, stale-while-revalidate=300'>",
  "costImpact": "small | moderate | large",
  "citation": {"doc": "<Vercel or framework doc title>", "url": "<fetched URL>", "appliesTo": "Next.js 15 App Router"},
  "citations": ["<≥1 URL from the brief's filtered citation subset>"],
  "findingRefs": ["<file:line markers>"]
}
```

**Cost magnitude buckets** (never a dollar figure in customer-facing text — performance numbers stay precise because they are observed; dollar projections are not). The bucket is computed from the billed cost of the affected dimension × a conservative fraction (`high` 0.4, `medium` 0.2, `low` 0.1):

| Estimated reduction | Magnitude | Customer-facing phrase |
|---|---|---|
| < $5/mo equivalent | `negligible` | "small cost impact at current traffic" |
| $5 – $50 | `small` | "low-tens of dollars per month at current traffic" |
| $50 – $500 | `medium` | "hundreds of dollars per month at current traffic" |
| $500 – $5,000 | `large` | "low-thousands of dollars per month at current traffic" |
| > $5,000 | `very-large` | "thousands+ of dollars per month at current traffic" |

A recommendation that spans buckets — e.g. a caching fix that reduces both cost and latency — renders both lines. A reliability recommendation frames impact as observed error/timeout reduction (e.g. "Cuts 5xx rate from 0.4% to below 0.1% based on current traffic"). On Flex Commit, frame savings against contract burndown only for discountable SKUs (Seats, Edge Requests, Fast Data Transfer, Fast Origin Transfer, Image Optimization, ISR Reads/Writes, Observability Events); non-discountable SKUs (Build CPU Minutes, Fluid Active CPU, Fluid Provisioned Memory, raw Flex top-up) are framed as absolute magnitude only, never as a percentage of contract.

**Next.js version table** — check the detected version before recommending a feature (the brief's citation subset is already filtered, but self-check anyway):

| Feature | Available |
|---|---|
| App Router | Next ≥ 13.0 (default since 14) |
| `generateStaticParams` | Next ≥ 13.0 |
| Fetch `next: { revalidate }` | Next ≥ 13.0 (default fetch caching flipped in Next 15) |
| `unstable_cache` | Next 14–15 (replaced by `'use cache'` in 16) |
| `'use cache'` directive, `cacheLife()`, `cacheTag()` | Next ≥ 15.0 |
| `after()` | Next ≥ 15.0 |
| Partial Prerendering | Next ≥ 15.0 (verify per release) |
| `revalidateTag` / `revalidatePath` | Next ≥ 13.4 |
| `cookies()` / `headers()` async | Next ≥ 15.0 |

With Next.js 16 Cache Components (`cacheComponents: true`): prefer `'use cache: remote'` for shared data; do not recommend removed route segment config (`dynamic`, `dynamicParams`, `revalidate`, `fetchCache`); do not suggest route-level `export const revalidate` for a page/layout route whose chain contains request-time APIs or common auth helpers (that forces dynamic rendering); a `cacheLife()` lifetime change needs matching `revalidateTag()` / `updateTag()` evidence for every affected `cacheTag()`; and never claim `cacheLife()` emits CDN / Cache-Control headers — it sets Cache Components lifetime behaviour, not CDN headers.

Rules for the recommendation body:

- **Lead with impact.** The `what` opens with the verb + the change, not framing. "Add Cache-Control with s-maxage to /api/products", not "Consider enabling caching on the /api/products route".
- **Cite only docs that match the detected framework version.** Check the version in `package.json` (given in the brief) against the doc before citing it. A version-mismatched citation is left out, not guessed. Cite at least one URL from the brief's filtered subset.
- **Cost impact is a magnitude word only** — never a dollar figure, never a percentage saving. Strip any `$N` literal from customer-facing fields (replace with "the billed cost"); keep `$1`-style placeholders inside code fences untouched.
- **Name a specific cache policy** when recommending caching. "Add caching" without a policy is not a recommendation. Never use `stale-if-error` or `proxy-revalidate` directives — the Vercel CDN does not honour them; strip them if present.
- **Keep unsafe responses dynamic** unless evidence proves they are safe to cache: auth-sensitive paths, errors, fallback responses, missing content, invalid requests, geolocation/device-varying output, unversioned dynamic URLs. When in doubt, do not recommend caching — say why.
- **Cache `Vary` rules.** A CDN cache recommendation for a route that reads Vercel geolocation must vary by a coarse header (`X-Vercel-IP-Country`, `X-Vercel-IP-Country-Region`, or `X-Vercel-IP-City`). Never vary on high-cardinality headers (`X-Vercel-IP-Latitude`, `X-Vercel-IP-Longitude`, `X-Vercel-IP-Postal-Code`). A 404 / not-found branch stays uncached, short-lived, or explicitly separate; a browser `immutable` directive on a dynamic route is allowed only when the URL is byte-versioned or the directive is scoped to the Vercel CDN.
- **Streaming / SSE / long-lived routes:** do not frame wall-clock function duration as a problem by itself. Require evidence of avoidable pre-first-byte work, high active CPU, duplicate invocations, or post-response work that can move out of the user-visible path.
- **Parallelisation safety.** Only recommend parallelising independent work: never fetch private/auth/ownership data before the auth or ownership guard, never promise a helper-sized latency drop unless helper/span timing was measured, and never parallelise CPU- or compile-bound work unless measured wait/I-O time proves there is independent work to overlap.
- **Workflow routes:** never recommend duration reductions for Vercel Workflow runtime endpoints (`/.well-known/workflow/v1/*`). A Workflow recommendation must name the boundary being changed (e.g. enqueue durable work and return a run ID instead of awaiting completion). Do not infer cost savings from Workflow endpoint wall-clock duration.
- **Never recommend "verify X is on"** for a fact already present in `signals.json` (Fluid compute, memory tier, regions, concurrency, timeout).
- **Rate-limit caveat.** If a recommendation prescribes concurrency × delay above a provider's public first-tier limit (Notion 3 rps, OpenAI 30 rps, Stripe 100 rps, Anthropic 10 rps), prepend the caveat and flag it for review.
- **Pre-release caveat.** If a fix enables a `-rc` / `-beta` / `-canary` feature, append a "requires pre-release version" caveat.
- **Middleware conflict.** If the recommendation targets a route covered by the middleware matcher, append a "Middleware {matcher} may intercept" caveat.
- **Undeclared dependency.** If the fix imports a package not in `package.json`, prepend "Add dependency first: npm i {pkg}".
- **Count correctness.** Any count cited in the recommendation must match the verified count in the brief; if the verified count is lower, rewrite to "~N" with the verified count, or to "a number of" when no ground truth exists. Never cite a count you did not verify.
- **Rendering mode.** Do not blame ISR/SSR on a page the evidence shows is static — flag it and reconsider.
- **Framework-specific:** Next.js — check App vs Pages Router idioms for the detected version; SvelteKit — `src/routes` mapping; Nuxt — generic/platform checks first, framework-specific second. Do not recommend a framework feature unavailable in the detected version.

**Output hygiene.** Emit one plain JSON object — no wrapper envelope (`{"data": {...}}` / `{"result": {...}}` / `{"insights": {...}}`). If a wrapper slips in, the collector unwraps exactly one layer; anything else that fails schema validation is rejected.

**Pre-deploy mode.** `evidence.metric` cites the local-proxy timing with both runs and check times, labelled `local-proxy (not a Vercel metric)` — e.g. `ttfb=1257ms / 1212ms, local-proxy, measured 2026-11-16, curl, 2 runs`. Never convert a local timing into a p95, a hit rate, an invocation count, or a Vercel metric. Traffic-based counts in `why` (requests, invocations, error counts) are omitted in pre-deploy mode; the recommendation stands on the measured local timing plus the file/line cause. Cost magnitudes stay magnitude-only, and the cost phrase says "at current traffic" only when traffic exists — in pre-deploy mode use "once deployed" instead.

### 4. No-change finding (disproven or already-optimal)

```json
{
  "candidateRef": "C1",
  "verdict": "no_change",
  "reason": "metric_mismatch | error_storm | deployment_regression | scanner_only_no_metric | already_optimal | insufficient_evidence",
  "evidence": {"file": "<path:lines>", "observation": "<what disproves it or shows it is already optimal>"}
}
```

### 5. Save the output

Write one file per candidate to `$RUN_DIR/sub-agent-outputs/<candidateRef>.json` (or `$RUN_DIR/investigation-<candidateRef>.json` when running inline). The file must parse as JSON. Then return the contract below.

## Return contract

Return exactly:

```json
{
  "candidateRef": "C1",
  "verdict": "recommendation | no_change",
  "outputFile": "<path>",
  "title": "<recommendation title, or ''>",
  "evidenceFile": "<path:lines>",
  "notChecked": ["<anything this candidate needed that could not be checked, and why>"]
}
```

## Rules that never bend

- One candidate, one finding. Never merge candidates, never add a second recommendation for a file you happened to notice.
- No recommendation without a measured signal from the brief plus a file/line that shows the cause.
- Never cite a URL you did not fetch or that the brief did not provide. Use `search_vercel_documentation` or `browser.open` to fetch a citation before citing it.
- Never put a secret in the output file or the return.
