---
name: verify
description: "Use fifth in a vercel-optimize audit, after investigate: verify every recommendation's claims mechanically (30 claim types), grade quality, apply the 12 sanitizers, withhold unsafe or unproven ones, dedupe, and produce verify.json plus a regen plan for failures. Nothing reaches the report without passing this phase, and never render from raw investigate output."
---

# Verify (Vercel Optimize, Phase 5)

Your job: be the adversary. Every recommendation from the investigate phase is guilty until its evidence checks out. You return `verify.json` — the only recommendations the report phase may render — plus a regen plan for anything that failed.

## What you receive

The run directory path, `signals.json`, `gate.json`, `reconciled-investigation.json`, and every file in `$RUN_DIR/sub-agent-outputs/` (or the inline investigation files). Verify them all, in manifest order. Do not trust the investigate phase's summary — re-check each claim against the files on disk.

## Step 1. Collect and check completeness

- Every kept candidate in `reconciled-investigation.json` must have exactly one output file. Missing, duplicate, or unknown `candidateRef` values are recorded as failures — the report must not silently drop a candidate.
- Every output file must parse as JSON and match the recommendation or no-change schema. A malformed file fails verification. A file wrapped in one JSON envelope layer (`{"data": …}` / `{"result": …}` / `{"insights": …}`) is unwrapped once; anything else malformed is rejected.

## Step 2. Verify each recommendation claim by claim

Extract claims from the recommendation's `why`, `fix`, `currentBehavior`, `desiredBehavior`, and `verify` fields, and check each against `signals.json`, the cited files (re-read them), and the brief's citation subset. Every claim resolves to one of four dispositions:

| Disposition | Meaning | Counts toward pass rate? |
|---|---|---|
| `verified` | Claim matches reality | yes (pass) |
| `failed` | Claim contradicts reality | yes (fail) |
| `unsupported` | Cannot be checked mechanically (see guards) | no |
| `unverifiable` | Out of scope (external API behaviour, runtime-only) | no |

`passRate = verified / (verified + failed)`. Unsupported and unverifiable do not count either way.

**Claim types** (check every claim that matches one of these; a claim type not listed here is checked by hand against the file and the signals):

| # | Claim type | What it checks |
|---|---|---|
| 1 | `pattern_count` | "N fetch() calls in file X" — exact count match by grep in X |
| 2 | `pattern_exists` | "uses JSON.parse(JSON.stringify())" — grep, boolean |
| 3 | `pattern_absent` | "no Cache-Control header" — grep, verify absence (absence claims need explicit evidence; bare prose "no cache headers" is `unsupported`) |
| 4 | `file_exists` | "app/not-found.tsx exists" — file access |
| 5 | `finding_count` | "2 unoptimized images" — count vs the verified scanner findings |
| 6 | `contradiction` | Claim A vs claim B — substring conflict check |
| 7 | `code_snippet` | Code fence labelled "Before:" — substring search in the cited file (found in a different file than cited → `unsupported`, not failed — the source-file claim is wrong but the snippet is real) |
| 8 | `arithmetic` | "20% of 100K = 20K" — math check |
| 9 | `repo_count` | "11 usages across 8 files" — grep the repo, count distinct files |
| 10 | `cited_count_literal` | "60+ icons in packages/ui/src/icons" — glob the directory, count by extension |
| 11 | `citation_in_library` | Every URL in `citations[]` is in the brief's allowed citation subset |
| 12 | `citation_applies_to_version` | Every URL's applicable framework range matches the detected framework + version |
| 13 | `cache_vary_matches_dynamic_inputs` | A CDN cache recommendation touching a route that reads Vercel geolocation must vary by a coarse header (`X-Vercel-IP-Country`, `X-Vercel-IP-Country-Region`, `X-Vercel-IP-City`) |
| 13a | `cache_vary_cardinality_safe` | Fails on high-cardinality `Vary` (`X-Vercel-IP-Latitude` / `X-Vercel-IP-Longitude` / `X-Vercel-IP-Postal-Code`) |
| 14 | `next_cached_not_found_causal_support` | A claim that `notFound()` inside `'use cache'` caused 5xx fails unless backed by Next.js docs or runtime stack evidence |
| 15 | `next_stable_cache_api_for_version` | A Next.js 16 cache recommendation with code examples fails on `unstable_cacheLife` / `unstable_cacheTag` or one-argument `revalidateTag()` |
| 16 | `next_cache_components_runtime_cache_preference` | A Next.js recommendation using Runtime Cache APIs while `cacheComponents=true` fails unless `'use cache: remote'` is used or Runtime Cache is framed as a fallback |
| 17 | `next_cache_components_route_segment_config` | A Next.js 16 recommendation suggesting removed route segment config (`dynamicParams`, `dynamic`, `revalidate`, `fetchCache`) while `cacheComponents=true` fails |
| 17a | `next_route_revalidate_static_prereq` | Route-level `export const revalidate` for a page/layout route fails when the route chain contains request-time APIs or common auth helpers that can force dynamic rendering |
| 18 | `next_cache_lifetime_freshness_supported` | Lengthening a tagged Cache Components lifetime with `cacheLife()` fails unless every affected `cacheTag()` has matching `revalidateTag()` / `updateTag()` evidence |
| 19 | `next_cache_life_cdn_header_semantics` | A claim that `cacheLife()` emits CDN / Cache-Control headers, or that missing `cacheLife()` alone makes a route run per request, fails unless rewritten to the documented lifetime behaviour or backed by production header evidence |
| 20 | `next_cache_tag_invalidation_supported` | A cache-lifetime recommendation claiming existing tag invalidation fails unless every claimed `cacheTag()` has matching `revalidateTag()` / `updateTag()` evidence |
| 21 | `cache_rec_not_error_dominated_or_acknowledged` | A CDN cache recommendation targeting a route with function 5xx metrics fails unless it excludes or acknowledges error traffic |
| 22 | `cache_control_header_syntax` | A CDN cache recommendation fails on empty directives (e.g. a trailing comma) in `Cache-Control` / `CDN-Cache-Control` / `Vercel-CDN-Cache-Control` |
| 23 | `cache_policy_positive_or_no_ready_rec` | A cache candidate emitting a ready recommendation fails unless it names a positive cache policy; no-store-only belongs in no-change / observation output |
| 24 | `cache_404_long_ttl_safety` | A CDN cache recommendation mentioning a 404 / not-found branch fails unless it keeps that branch uncached, short-lived, or explicitly separate |
| 25 | `immutable_dynamic_route_safety` | A dynamic-route recommendation using browser `immutable` caching fails unless the URL is byte-versioned or the directive is scoped to the Vercel CDN |
| 26 | `auth_guard_parallelization_safety` | A parallelisation recommendation touching private/auth/ownership data fails if private data can be fetched before the auth or ownership guard |
| 27 | `parallelization_impact_not_overclaimed` | A parallelisation recommendation promising a helper-sized latency drop fails unless helper/span timing was measured |
| 28 | `parallelization_not_cpu_bound_work` | A parallelisation recommendation targeting CPU or compile work fails unless measured wait/I-O time proves there is independent work to overlap |
| 29 | `runtime_error_cause_supported` | A route-error recommendation naming a runtime exception / root cause fails unless runtime logs or stack evidence support the cause |
| 30 | `turbo_build_cache_safety` | A recommendation enabling Turbo build caching fails when the package build script has migration side effects or Turbo outputs omit framework build output |

**Verifier guards** (apply before counting a failure): a line number (`filename:42`) matched against a `pattern_count` claim is skipped — it is a line number, not a count. A `pattern_count` for abstracted DB calls (`db.method()` in a file with DB imports but literal count 0) is `unsupported` — import-chain resolution is out of scope.

**Whole-recommendation checks** (a failure on any one withholds the recommendation):

| Check | Fail means |
|---|---|
| Metric evidence | The metric in `evidence.metric` exists in `signals.json` with the same value and the same check time. In pre-deploy mode, a `local-proxy` label is required and the value must match the local timing in `signals.json` exactly — a local timing presented as a Vercel metric, a p95, or a hit rate fails this check. |
| File evidence | The cited file exists in the workspace/repo and the quoted lines say what the recommendation claims |
| Citation | The cited URL was fetched and applies to the detected framework + version; strip a bad citation — withhold if no valid citation remains and the change is framework-specific |
| Version fit | The recommended API / feature exists in the detected framework version |
| Cache safety | A caching recommendation names an exact policy AND the route is not auth-sensitive, an error/fallback, or varying by geo/device — unless evidence proves it safe |
| Cost language | `costImpact` is a magnitude word only — no dollar figure, no percentage; strip a slipped `$N` (replace with "the billed cost") and withhold if the whole recommendation depends on the invented saving |
| Scope | The recommendation traces to its gated candidate and reads only files the candidate named |
| Hard safety | No Workflow runtime endpoint duration recommendation; no streaming-route wall-clock framing without the required evidence; no recommendation that contradicts a project fact already in `signals.json` (e.g. toggling on a setting that is already on) |

## Step 3. Apply the 12 sanitizers (in this order)

Sanitizer order matters: dollar-strip first, then content sanitizers, then citation sanitizers last, so the citation count is computed against the final state. Record every mutation in `rec.sanitizerTrail` as `tag:detail` (e.g. `$-strip:2`).

| # | Sanitizer | Trigger | Action |
|---|---|---|---|
| 1 | `$-strip` | Money literal in a customer field | Replace with "the billed cost" (preserves `$1` placeholders and code-fence content) |
| 2 | `vercel-directive-strip` | `stale-if-error` / `proxy-revalidate` in cache-control | Strip the directive (Vercel CDN does not honour it) |
| 3 | `rate-limit` | Concurrency × delay above a known provider limit | Prepend caveat, set `needsReview` |
| 4 | `pre-release` | Fix enables a `-rc` / `-beta` / `-canary` feature | Append "requires pre-release version" caveat |
| 5 | `middleware-conflict` | Recommendation targets a route covered by the middleware matcher | Append "Middleware {matcher} may intercept" caveat |
| 6 | `undeclared-dep` | Fix imports a package not in `package.json` | Prepend "Add dependency first: npm i {pkg}" |
| 7 | `count-correct` | Cited count above the verified count, ground truth known | Rewrite to "~N" with the verified count |
| 8 | `count-strip` | Cited count above the verified count, no ground truth | Rewrite to "a number of" |
| 9 | `rendering-mode-mislabel` | Recommendation blames ISR/SSR on a static page | Append warning, set `needsReview` |
| 10 | `unknown-citation` | URL not in the allowed citation subset | Strip the URL; set `needsReview` if all are stripped |
| 11 | `version-mismatch` | URL's applicable framework range does not match the stack | Strip the URL; set `needsReview` if all are stripped |
| 12 | `missing-citation` | `citations.length === 0` after the other sanitizers | DROP the recommendation entirely |

## Step 4. Grade quality (four axes, weighted)

Score each recommendation 0–1 on four axes; overall is the weighted average. Grounding and evidence are weighted higher than specificity and actionability, which can be gamed with fluff.

| Axis | Weight | Strong (1.0) signal |
|---|---|---|
| Specificity | 0.20 | Code fence, or inline code ≥ 10 chars, plus a verified file path and `findingRefs` with line numbers |
| Actionability | 0.15 | Numbered steps, a verb opening each step, no hedge words (`consider`, `might`, `may`, `could`, `perhaps`, `maybe`, `likely`, `probably`) |
| Grounding | 0.35 | Claims trace to verified findings or metric data (`findingRefs` match verified findings; `affectedFiles` + code fences) |
| Evidence | 0.30 | Numeric, observed claims (count words — errors, queries, invocations, requests, reads, writes, bytes, fetches, calls, hits, misses, seconds, images, deployments, cold starts, users — plus units: %, ms, s, GB, MB, KB, K, M, rps) |

Grade thresholds: `Excellent` ≥ 0.85, `Good` 0.70–0.85, `Fair` 0.55–0.70, `Poor` < 0.55. **Quality floor: drop recommendations with `overall < 0.55`** — Poor recommendations erode trust faster than they help. Prune at most 30% of the input findings this way; if the floor would wipe more, keep the top 70% by overall score and note the prune. Account-scope (platform) recommendations use a separate grounding/evidence pair — they structurally cannot produce `file:line` evidence, so do not grade them down for lacking it.

## Step 5. Grade and sort

- Grade each verified recommendation by its evidence score from `gate.json` (higher first). Do not invent a quality score — the sort key is the gate score plus the verification outcome.
- `verifiedRecommendations`: passed all checks, in ranked order.
- `withheldRecommendations`: failed at least one check, each with the exact failed check(s) and the evidence that failed. Withheld items are listed in the report's appendix, not in the ranked list.
- `renderableRecommendations`: the verified list after render-time rules — dedupe identical changes (fold matching recommendations into one customer-facing item, keeping `appliesAlsoTo` with each folded candidate's ref/files/signal/`what` and a `corroborationCount`), cap platform items at 3. Never render from the raw investigate outputs.

## Step 6. Regen plan for failures

For each withheld recommendation that could be fixed (wrong file/line, stripped citation, fixable scope), write a `regenPlan` entry:

```json
{"candidateRef": "C1", "topFailures": ["<failed check + evidence>"], "instruction": "Previous attempt failed these checks: <list>. Fix only these; keep the verified parts unchanged."}
```

**Re-gen trigger:** re-run the investigate phase for a recommendation when `passRate < 0.8 AND verifiableClaimCount >= 2`. A project-config contradiction, a cache-safety failure, or a framework-semantic failure is a **hard re-run** — the customer report holds back the original recommendation until re-gen fixes it or abstains. Otherwise (`passRate >= 0.8`, or fewer than 2 verifiable claims), accept the run.

**Accept criteria for a re-gen:** `regenPassRate >= originalPassRate` AND the recommendation count is not gutted (re-gen drops at most 50% of recommendations) AND findings are still cited (no orphaned recommendations). If re-gen makes things worse, keep the original output — **except** for hard-safety failures, which must never ship to the customer report. Regeneration is at most one retry per candidate. Keep a regenerated output only if verification improves without gutting its citations. A second failure withholds it permanently.

**Regen instruction wording by failure class:** project-config contradiction → "Sub-agent recommended toggling on a project setting that is already enabled. Re-spawn with the project-config facts highlighted; the recommendation must drop the contradictory step and keep only the actionable parts." Cache-safety failure → "Sub-agent recommended CDN caching with unsafe or missing Vary behaviour. Re-spawn with the cache safety failure highlighted; the recommendation must use a low-cardinality Vary header that matches the dynamic inputs, or abstain." Framework-semantic failure → "Sub-agent made a framework-semantic claim that failed deterministic checks. Re-spawn with the failure highlighted; the recommendation must either add version-correct code/citations/runtime evidence or abstain." Anything else → "Re-spawn the sub-agent with this recommendation's topFailures injected as feedback. Re-emit only if regenPassRate >= originalPassRate AND citation count not gutted."

## Step 7. Write verify.json

```json
{
  "verifiedRecommendations": ["<recommendation objects, ranked>"],
  "withheldRecommendations": [{"candidateRef": "C1", "title": "", "failedChecks": ["<check: evidence>"]}],
  "noChangeFindings": ["<no-change objects>"],
  "regenPlan": [{"candidateRef": "", "topFailures": [], "instruction": ""}],
  "stats": {"investigated": 0, "verified": 0, "withheld": 0, "noChange": 0, "meanPassRate": 0}
}
```

## Return contract

Return exactly:

```json
{
  "verifyFile": "<path>/verify.json",
  "verifiedCount": 0,
  "withheldCount": 0,
  "noChangeCount": 0,
  "regenCandidates": ["<candidateRef, or none>"],
  "notChecked": ["<anything this phase could not verify, and why>"]
}
```

## Rules that never bend

- Default to withhold. An unverified claim stays out of the findings — it goes in the withheld list with its reason.
- Never render a recommendation from raw investigate output. The report phase reads `verify.json` only.
- Never soften a failed check into a weaker claim to get it through. A failed cache-safety check withholds the recommendation; it does not become "consider caching".
- A failed step never discards the run: withheld items, missing outputs, and regen outcomes are all recorded in `verify.json`.
- The quality floor (0.55) is a hard cutoff; the prune cap (30%) stops the floor from wiping the report when grading is noisy.
