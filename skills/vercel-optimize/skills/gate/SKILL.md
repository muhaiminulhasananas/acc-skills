---
name: gate
description: "Use second in a vercel-optimize audit, after collect and before any investigation: rank optimization candidates deterministically from signals.json using the original's 15 named gates with exact thresholds, a fixed budget and a diversity selection, and return gate.json plus a budget checkpoint when the default budget skipped candidates. Nothing is investigated before this file exists. Never invent a candidate the signals do not support."
---

# Gate (Vercel Optimize, Phase 2)

Your job: decide what deserves investigation, using only `signals.json`. You read no source files beyond `signals.json`. You return `gate.json` — the ranked, budgeted candidate list every later phase must follow — and a budget checkpoint when the default budget skipped candidates.

## What you receive

The run directory path and `signals.json` (verify it exists and parses before doing anything; if it does not, stop and say so — do not reconstruct it from memory).

## Step 1. Run the 15 gates — each is a threshold, not a judgement

Every gate below is one deterministic rule. A candidate exists only when its threshold is met. The thresholds are the original's (gate version 1.8.0); the **Muse proxy** column is how the same threshold is evaluated with the evidence Muse can actually collect (Vercel connector reads + `curl` timings + build logs), because Muse has no Observability Plus route metrics. A proxy that cannot be evaluated leaves its gate **dormant** — record that in `gate.json` notes, never guess the metric.

| Gate | Original threshold (Observability Plus) | Muse proxy (from `signals.json`) | Priority |
|---|---|---|---|
| `slow_route` | (p95 > 500ms AND inv ≥ 1400) OR (p95 > 1500ms AND inv ≥ 250); disqualified when 5xx rate > 50% | `curl` TTFB or total time on 2 runs materially above the site's own fastest route, or runtime logs naming the route with long durations; disqualified when most sampled errors on the route are 5xx | measured TTFB in ms |
| `uncached_route` | requests > 500 AND hitRate < 0.5 AND GET share > 0.2 (missing GET share is gated, not launched) | `x-vercel-cache: MISS` on a repeat fetch AND `cache-control` showing no CDN caching; skip routes that are mostly mutations (Server Actions, POST/PUT/DELETE) | measured `sizeBytes` of the route |
| `route_errors` | count > 250 OR (totalRequests ≥ 1000 AND errorRate > 0.01) | runtime errors naming the route repeatedly (≥ 3 distinct error entries in the window, or errors dominating that route's log sample) | error count in the window |
| `cold_start` | coldPct > 0.4 AND total ≥ 1000 | runtime logs mention cold starts on the route, or first-run TTFB far above warm-run TTFB on repeat runs | cold penalty in ms (first-run TTFB − warm-run TTFB) |
| `isr_overrevalidation` | writes/reads > 0.5 AND writes > 100 | code or deployment events show a short `revalidate` on a high-traffic ISR route | writes count when known, else 1 |
| `cwv_poor` | LCP p75 > 2500 OR INP p75 > 200 OR CLS p75 > 0.1, AND Speed Insights count > 50; one candidate per (route, metric) | `npx lighthouse` output when it ran in collect; otherwise the gate stays **dormant** — record the data gap, never infer Core Web Vitals from `curl` | worst vital's excess over its threshold |
| `external_api_slow` | p75 > 2000ms AND calls ≥ 500 | the route calls an external host before first byte AND `curl` timing shows the route slow with that call on the critical path, or runtime logs name the host with long durations | measured TTFB in ms |
| `middleware_heavy` | middlewareInv/totalInv > 0.5 AND middlewareInv > 1000 | middleware matcher missing or `/(.*)/` (covers most routes) AND the site has meaningful traffic | 1 |
| `observability_events_attribution` | Observability Events share > 0.20 (critical > 0.30) | usage/billing data from the connector when it returns a service breakdown; otherwise **dormant** | share × 100 when known |
| `usage_spike_triage` | any-day total > 2× mean OR any-day SKU > 3× SKU mean | daily usage breakdown from the connector when available; otherwise **dormant** | spike multiple |
| `build_minutes_fanout` | Build Minutes share > 0.15 OR turbo-force-bypass finding present | build duration share from deployment events, or a `turbo-force-bypass` scanner finding | build share × 100 when known, else 1 |
| `platform_bot_protection` | botIdEnabled = false AND (botPct ≥ 0.05 OR edge cost ≥ $25/window OR requests ≥ 14k/14d) | project `security.botIdEnabled` false AND (runtime logs show bot-like traffic, or high request volume in logs, or edge cost visible in usage) | 1 |
| `platform_fluid_compute` | fluid = false AND (any cold-start signal OR any route p95 > 1000ms AND inv > 1000) | Fluid Compute false in project facts AND (cold-start proxy signal OR a route with TTFB > 1000ms on repeat runs) | 1 |
| `region_misconfig` | single-region pin found AND routes.length > 20 (scanner-only branch) | `vercel.json` `regions` or per-route `preferredRegion` pin AND 20+ routes in the inventory | 1 |
| `scanner-driven` | per-kind minimum match count; cold-path / NO-ROUTE-MAPPING findings dropped unless the scanner is traffic-independent | same, using collect's annotations (`COLD-PATH`, `NO-ROUTE-MAPPING`, or a per-file observability signal) | scanner match count |

**Gates intentionally NOT registered** (do not invent them): `oversized_memory` — the Fluid Compute floor is 2 GB, so per-route memory right-sizing is not a customer lever; `deploy_regression` — it overlaps agent investigations and the deep-dive phase already carries per-deployment p95 trends.

**Pre-deploy mode (`signals.json.preDeploy: true`).** Gates evaluate on local-proxy evidence, and the dormancy table changes:

- `slow_route` — proxy: local TTFB on 2 runs materially above the app's own fastest warm route (same-run, same-server comparison only — never against a Vercel threshold). A route whose local TTFB is an order of magnitude above the fastest route, on both runs, fires; the `o11ySignal` records both runs with check times and the label `local-proxy`.
- `uncached_route` — proxy: `cache-control` from the local response showing no CDN caching (`no-store` / `private, no-cache` / no header at all) on a GET route. Hit rate is unknown locally — record that; the candidate's question is about the missing policy, not a measured hit rate.
- `scanner-driven` — fires on real findings exactly as in standard mode; traffic-independent scanners fire on code/config facts alone.
- Platform gates (`platform_fluid_compute`, `platform_bot_protection`, `region_misconfig`, `build_minutes_fanout`) — evaluate on config facts from `signals.json` (Fluid status, BotID flag, `vercel.json` regions pin, local build duration). A gate whose config fact is absent stays dormant.
- Dormant in pre-deploy mode, each with a recorded reason: `route_errors` (no runtime logs), `cold_start` (local warm/cold gap is not a Vercel cold start), `isr_overrevalidation` (no ISR read/write counts), `cwv_poor` (no Speed Insights), `external_api_slow` (no call counts; a slow route that calls an external host still fires `slow_route`, not this gate), `middleware_heavy` (no invocation counts — the broad-matcher finding itself fires `scanner-driven`), `observability_events_attribution` (no usage data), `usage_spike_triage` (no usage data).
- The `o11ySignal` of every pre-deploy candidate carries the `local-proxy` label so no later phase mistakes a local timing for a Vercel metric.

**Candidate shape.** Every emitted candidate carries: `kind`, `scope` (`route` or `account`), `route` (or `hostname` for external-api), `files` (named by the signal, if any), `priority` (from the table), `o11ySignal` (a compact string, e.g. `ttfb=1800ms, runs=2` or `errs=14`), `reason`, and `question` (the one question the investigation must answer, e.g. "What is the concrete bottleneck in /menu, and which file-level change would reduce it?"). A candidate with no cited signal is invalid — drop it, do not score it.

**Route normalisation.** Normalise route labels before gating: strip Next.js 16 segment-tree artefacts (`_tree` / `_index` siblings, base64 flag prefixes, `[*]` wildcards) and collapse variants that map to the same source file into one candidate, keeping the best display route. Duplicates merged this way go in `gated` with reason `coveredBy (<kept ref>)`.

## Step 2. Disqualify before selection

Apply in this order; a disqualified candidate goes in `gated` with its reason, never in `toLaunch`:

1. **Auth disqualifier** — cache-kind candidates (`uncached_route`, `cache_header_gap`) on an auth-like route are disqualified: route matches `/(login|logout|auth|account|dashboard|checkout|cart|profile|session|me)(/|$)/i`. Auth routes carry user state and must not be cached at the edge. Non-cache candidates on the same routes still pass — errors and slowness there still warrant investigation.
2. **Hard gates** — a candidate on a Vercel Workflow runtime endpoint (`/.well-known/workflow`, `/api/.well-known/workflow`, and anything under them) is hard-gated: long-running step/flow requests are expected orchestration, not an app-route bottleneck. A candidate on the Flags endpoint (`/.well-known/vercel/flags`) is hard-gated the same way. Reason: `hardGated: <endpoint> is not an optimization target`.
3. **Gate-internal disqualifiers** — the slow-route 5xx-rate rule from the table above.

## Step 3. Sort and select (diversity selection, not a score)

1. **Sort** by priority descending, then kind ascending, then route ascending. The sort is total and deterministic: the same `signals.json` always produces the same `gate.json`.
2. **Split scope.** Account-scope candidates (platform kinds: fluid compute, bot protection, region misconfig, observability events, usage spike, build minutes) do **not** compete with code-scope candidates for the budget and are uncapped. Code-scope candidates compete for the budget below.
3. **Budget: 6 code-scope candidates by default** (quick tier: 2; deep tier: up to 12, only on the user's say-so; `all` only when the user explicitly picks it at the budget checkpoint). Select with the diversity passes:
   - **First pass:** one candidate per failure mode (kind), in sorted order — but only kinds whose signal is strong enough for a default slot: `route_errors` needs error count ≥ 1000; a scanner `cache_header_gap` needs invocations ≥ 50,000 or p95 ≥ 2000ms; a rendering candidate needs invocations ≥ 50,000. Other kinds take a first-pass slot on their threshold alone.
   - **Second pass:** allow a second entry for high-frequency families, capped at 2 per kind for `slow_route`, `uncached_route`, and `route_errors`; 1 per kind for everything else.
   - **Final fill:** if the project has only one or two candidate kinds, use the whole budget rather than leaving slots empty.
4. **Everything not selected** goes in `gated` with its exact reason: `skippedByBudget (max-candidates=6; raise with --max-candidates N or =all)` — in Muse terms, "raise by asking the user at the budget checkpoint" — `disqualified`, `hardGated: …`, or `coveredBy (<ref>)`. Gated candidates must still appear in the final report — gating is a scope decision, not a deletion.

## Step 4. Budget checkpoint (ask only when it matters)

Compute the checkpoint from `gate.json`:

- **Ask only when** the budget was the default (6) **and** at least one candidate was skipped by budget. Only budget skips can be reached by raising the budget; disqualified, hard-gated, and covered candidates cannot.
- **When asking:** print this message verbatim first, then ask the question — do not summarise, truncate, reorder, or rewrite it:

```text
Found <totalPassed> potential issues worth checking. By default I'll inspect the 6 strongest now; <skipped> will stay in the report for a larger run.
Choose a larger scope if you want broader coverage. More checks take longer.

Checking now:
  1. <candidate line: kind + route + signal>
  ...

Only checked if you expand this run (<skipped>):
  1. <candidate line>
  ...
```

- **Question:** "How many potential issues should I check in this run?" Options: `Check 6 (default)` (recommended — fastest first pass), `Check all <total>` (most complete; takes longer), `Pick a number` (more than 6 without running the full total).
- **On the user's answer:** if they pick a different number, re-run this gate with that budget and continue; if they pick the default, continue with 6. Never put the long preview inside the question field — the preview and the question are separate surfaces. In a non-interactive run (no user to ask), skip the checkpoint, log "no question needed", and continue with the default budget.

## Step 5. Write gate.json

```json
{
  "gateVersion": "1.8.0",
  "budget": {"maxCandidates": 6, "source": "default | user", "selection": "diverse-default | priority | all"},
  "toLaunch": [{"ref": "C1", "kind": "slow_route", "scope": "route", "route": "/", "title": "", "priority": 1800, "o11ySignal": "ttfb=1800ms, runs=2", "reason": "", "question": "", "files": ["<file named by the signal, if any>"]}],
  "platform": [{"ref": "P1", "kind": "platform_fluid_compute", "scope": "account", "title": "", "priority": 1, "o11ySignal": "..."}],
  "gated": [{"ref": "C7", "kind": "...", "title": "", "reason": "skippedByBudget (max-candidates=6) | disqualified | hardGated: … | coveredBy (C1)"}],
  "dormantGates": ["cwv_poor: no Speed Insights data in this run"],
  "notes": ["<e.g. route-level ranking not possible: no traffic>"]
}
```

## Return contract

Return exactly:

```json
{
  "gateFile": "<path>/gate.json",
  "toLaunchCount": 0,
  "platformCount": 0,
  "gatedCount": 0,
  "topCandidate": "<ref + title, or 'none'>",
  "budgetCheckpoint": {"asked": false, "chosenBudget": 6},
  "askUser": false,
  "notChecked": ["<anything this phase could not decide, and why>"]
}
```

Set `askUser: true` only when the candidate list is empty and the run would otherwise end with nothing to report — the orchestrator then asks the user whether to accept a limited code-only audit or stop, and proceeds only on their answer. In pre-deploy mode an empty candidate list does NOT set `askUser: true`: the report renders the deployment-readiness checklist (the pre-deploy tier's real output) instead of asking. Never ask the user to pick candidates; the gate is deterministic. The budget checkpoint in Step 4 is a separate, narrower ask (budget size only) and is reported in `budgetCheckpoint`, not in `askUser`.

## Rules that never bend

- Nothing is investigated before `gate.json` exists. A phase that starts from a hunch instead of a gated candidate is out of scope.
- A candidate with no cited signal is dropped, not scored.
- The budget is a hard stop: 6 by default, 2 quick, 12 deep max. Expanding it needs the user's say-so, recorded in `gate.json` notes.
- Gated candidates are listed, never silently discarded.
- Never create a candidate from a generic best practice ("add caching", "use a CDN") with no signal behind it. Never create a candidate from a file you have not seen in `signals.json`.
- If the only evidence is traffic-independent scanner findings and `blockers.noTraffic` is true, gate only scanner-driven and platform candidates, and note in `gate.json` that route-level ranking was not possible.
