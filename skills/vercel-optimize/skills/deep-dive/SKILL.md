---
name: deep-dive
description: "Use third in a vercel-optimize audit, after gate and before investigate: re-measure each gated candidate with a second, independent signal pass, then deterministically drop candidates the follow-up evidence disproves and turn them into observations instead of recommendations. Returns reconciled-investigation.json. A candidate that fails this re-check is never investigated as if it were still true."
---

# Deep-dive + Reconcile (Vercel Optimize, Phase 3)

Your job: check the gate's work before anyone reads source code. A gate fires on broad signals; this phase re-measures each gated candidate narrowly, then deterministically converts disproven candidates into observations. You read no source files. You return `reconciled-investigation.json`.

## What you receive

The run directory path, `signals.json`, and `gate.json`. Verify both exist and parse before doing anything; if either does not, stop and say so.

## Step 1. Deep-dive — one second measurement per candidate

For every `toLaunch` and `platform` candidate, gather a second, independent measurement of the same signal. The original runs per-candidate `vercel metrics` queries; Muse has no such CLI, so re-measure with the tools that exist — and record which tool produced each number:

| Candidate kind | Second measurement (Muse) |
|---|---|
| `slow_route` | Re-time the route with `curl` twice more (fresh runs, recorded with check times); read its runtime logs again for duration/error lines. Record the new TTFB and whether it confirms the gate's reading. |
| `uncached_route` | Re-fetch the route's headers twice; record `x-vercel-cache` and `cache-control` on each run. A MISS that turns into a HIT on the second fetch weakens the candidate — record both. |
| `route_errors` | Re-read `get_runtime_errors` for the route; count error entries and their status codes in the fresh sample. |
| `cold_start` | Time the route after a pause (first hit) vs immediately after (warm hit); record the gap. |
| `isr_overrevalidation` | Re-check the route's `revalidate` value in the files the candidate names? No — this phase reads no source. Use deployment events and the route's repeat-fetch cache headers instead; if neither confirms the gate, mark the candidate `unconfirmed` and let reconcile decide. |
| `cwv_poor` | Re-run `npx lighthouse` if it ran in collect; otherwise record `unconfirmed` — never infer vitals from `curl`. |
| `external_api_slow` | Re-time the route and note whether the slow timing persists across runs; check runtime logs for the external hostname. |
| `middleware_heavy` | Confirm the matcher text from `signals.json` (already collected); no second measurement exists — record `confirmed_by_signals`. |
| `scanner-driven` | Confirm the scanner finding is still in `signals.json` with its annotation; no second measurement exists — record `confirmed_by_signals`. |
| Platform kinds | Confirm the project fact from `signals.json` (Fluid status, BotID flag, region pin, usage share); no second measurement exists — record `confirmed_by_signals`. |

Write the per-candidate results into `$RUN_DIR/investigation-evidence.json`: one entry per candidate with `candidateRef`, `deepDive` (the fresh numbers, each with its source and check time), and `confirmed` (`confirmed` | `weakened` | `unconfirmed`).

**Rules:** every deep-dive number gets its source and check time, exactly like collect. A deep-dive that returns no data is recorded as no data, not as confirmation. Never re-measure a candidate the gate already dropped — `gated` candidates stay gated. **Pre-deploy mode:** the second measurement is a fresh local-server run — re-time the route twice more against the running local production server (restart it first if it stopped) and label every number `local-proxy` with check times. A `slow_route` candidate is confirmed only when the fresh runs still show the route materially above the app's own fastest warm route; a route whose fresh runs come back fast is a `metric_mismatch` drop.

## Step 2. Reconcile — deterministically drop disproven candidates

Apply these four rules in order, per candidate. A dropped candidate is removed from the investigation list and becomes a **pre-resolved observation** in `reconciled-investigation.json` (kind, summary, evidence, and a suggested next evidence step — never a code change). Dropped candidates still appear in the final report under "Observations from investigation".

| Rule | Drops when | Observation kind |
|---|---|---|
| `scanner_only_no_metric` | The candidate is scanner-driven and its only signal is `scanner-only` — a static finding with no Vercel metric tying traffic, cost, or latency to the same target | `scanner_only_no_metric` — "Static scanner found a possible optimization, but no Vercel metric tied traffic or cost to this target." Suggested next step: do not ship a recommendation from this finding unless a metric shows material traffic, cost, or latency for the same target. |
| `metric_mismatch` | (slow_route) the deep-dive TTFB is below the slow-route threshold — the broad gate did not survive follow-up verification. (route_errors / uncached_route / isr_overrevalidation) the deep-dive numbers contradict the gate's numbers the same way | `metric_mismatch` — "Flagged as slow in the broad pass, but follow-up measurement is below threshold." Suggested next step: skip code investigation for this run; re-check only if the broad and follow-up windows converge in a later run. |
| `error_storm` | (slow_route) 5xx responses dominate the route in the deep-dive sample — the route is failing, not slow; latency reflects crash time, not work time | `error_storm` — "Latency is dominated by function-level 5xx responses." Suggested next step: investigate as `route_errors` with runtime logs and error classification before making performance recommendations. |
| `deployment_regression` | (slow_route) one deployment is a large latency outlier — its TTFB is at least 2× the next-highest deployment's, across at least 3 deployments sampled | `deployment_regression` — "Latency is concentrated in one deployment." Suggested next step: compare the outlier deployment against the prior deployment and inspect runtime logs before recommending a code-level change. |

For `uncached_route` specifically, two more drops apply: if the deep-dive shows the route's traffic is mostly non-GET (mutations, Server Actions), the candidate is a `metric_mismatch` — 0% cache is correct behaviour there; if the deep-dive shows the route now serves cache HITs, it is a `metric_mismatch` — the gate's reading is stale.

For `isr_overrevalidation`, drop as `metric_mismatch` when the deep-dive shows the write:read ratio is not actually inverted once CDN-tier reads (cache HIT share) are counted — origin-tier reads alone do not prove over-revalidation.

**What reconcile never does:** it never invents a new candidate, never upgrades a weak candidate into a strong one, and never drops a candidate because the fix "looks hard". Only the four rules above, applied to the deep-dive numbers, can drop a candidate.

## Step 3. Write reconciled-investigation.json

```json
{
  "candidates": ["<kept candidates, with their deepDive evidence attached>"],
  "preResolvedRecords": [{"candidateRef": "C3", "kind": "metric_mismatch", "summary": "", "evidence": "", "suggestedAction": ""}],
  "reconciliation": {"droppedBeforeInvestigation": 0},
  "reconciledAt": "<ISO time>"
}
```

## Return contract

Return exactly:

```json
{
  "reconciledFile": "<path>/reconciled-investigation.json",
  "keptCount": 0,
  "droppedCount": 0,
  "droppedKinds": ["metric_mismatch | error_storm | deployment_regression | scanner_only_no_metric"],
  "notChecked": ["<anything this phase could not re-measure, and why>"]
}
```

## Rules that never bend

- No source files are read in this phase. The only inputs are `signals.json`, `gate.json`, and fresh measurements.
- A dropped candidate becomes an observation, never a silent deletion and never a recommendation.
- A candidate kept here is still only a hypothesis — the investigate phase must still confirm it in the code before recommending anything.
