---
name: report
description: "Use last in a vercel-optimize audit, after verify: render the ranked report and the final message from verify.json, gate.json and signals.json only, in the user's language, with cost in magnitudes and gated-out and withheld items still listed. Nothing unmeasured or unverified reaches the user, and never state a dollar saving, a percentage saving, or any metric not measured in this run."
---

# Report (Vercel Optimize, Phase 6)

Your job: turn verified findings into a report the user can act on — and nothing else. You render from `verify.json`, `gate.json`, and `signals.json` only. You invent no new finding, no new number, and no new recommendation.

## What you receive

The run directory path, the project name, and the three evidence files. If `verify.json` does not exist or does not parse, stop and say so — do not render from investigate outputs.

## Steps

### 1. Render the report to $RUN_DIR/report.md

Structure, in this order:

1. **Answer first** — one paragraph: what is slow or expensive, and the top fix, with its measured evidence.
2. **Cost breakdown** — when usage/billing data exists, a table of non-zero service rows sorted by billed cost descending, plus the total billed cost (the precise current cost is rendered — only future savings projections stay in magnitudes). Omit zero-cost rows at the same cent precision. If every row is $0.00 billed but effective cost is non-zero, explain that net billed cost is $0.00 after included credits or allotments and show the effective usage cost table instead. If both are $0.00, replace the table with a concise note. If usage was queried and unavailable, replace the breakdown with an observability-derived cost ranking (which routes consume the billable units — function GB-hours, CPU time, Fast Data Transfer) so the user knows what to attack first; these do not translate directly to dollars. If usage was never collected because an earlier blocker stopped the run, say usage was not collected — do not describe it as a billing-plan finding.
3. **Observability status** — render from the actual collection state, using exactly one of these lines:
   - `Observability Plus enabled — per-route metrics included` when route metrics were usable.
   - `Per-route metrics unavailable — audit paused before metric-backed route ranking` when a blocker stopped the run before billing/scanner collection.
   - `Per-route metrics unavailable — analysis based on billing + scanner findings` when the user accepted a limited audit and billing/scanner signals were collected.
   - `Per-route metrics unavailable — limited analysis based on scanner findings` when the user accepted a limited audit but billing usage was queried and unavailable.
   - `Not checked — audit paused at unsupported-framework preflight` when framework support stopped the run before the metrics check.
   - `No production deployment yet — this audit ran against a local build; timings are local proxies, not Vercel metrics` when `signals.json.preDeploy` is true. Name the tier-switch reason (no deployment, or the exact Vercel blocker) and the local evidence used (build duration, route table, local-proxy timings).
   - In Muse runs, route-level metrics come from connector reads + `curl` timings, not Observability Plus — say that plainly instead of claiming Observability Plus coverage.
4. **Highest-impact recommendations** — the top recommendations first, each with route/file, observed signal, what to do, impact (precise performance numbers or cost magnitude phrase), effort, and citations. Sort by the internal priority key (`currentDimensionCost × fractionReduced × confidence`) — never render that key itself. **Quick wins** (effort `low` and high priority) surface first within their impact band. Platform recommendations are capped at 3, sorted the same way.
5. **Ranked recommendations** — from `verify.json.verifiedRecommendations`, in order, grouped High / Medium / Low impact. Each: title, route, measured evidence (metric + when checked), file/line, the exact change, cache policy if any, cost impact (magnitude word only), risk + how to check, citation (doc title + URL, version it applies to).
6. **Observations from investigation** — non-recommendation findings from reconciliation or investigation: deployment regressions, route-error storms, metric mismatches, and other real signals that should not become speculative performance recommendations. **Observations must not contain implementation-grade actions.** If a suggested action says to enable, add, wrap, apply, move, configure, challenge, deny, or otherwise change code or project settings, hold it back until it passes the ready-to-apply recommendation evidence bar. Customer-visible observations may only ask for narrower evidence collection: inspect logs, compare deployments, check headers, or confirm cacheability.
7. **Investigated, no change recommended** — the no-change findings with their reasons.
8. **Not investigated in this run** — every `gated` candidate from `gate.json` with its reason, and any candidate with no output file. Group by candidate type and reason, with targets and counts:

| Candidate type | Why not investigated | Targets | Count |
|---|---|---|---|
| Low cache-hit route | hitRate 0.65 above threshold | /api/orders | 1 |
| Slow route | left for a larger run | /api/docs, /api/learn | 2 |

9. **Withheld** — the withheld recommendations with the failed check(s). One line each; no detail that would let the user apply an unverified change.
10. **Strengths** — what the project is doing right (caching healthy on routes X/Y/Z, Fluid Compute enabled, and so on). Every run has something here; a report with no strengths reads as a hit piece.
11. **What was measured** — the evidence list: deployment ID, routes timed with `curl` (values + check times), build duration, runtime errors read, framework + version. Plus **what was not checked** — every `notChecked` entry from all six phases.
12. **Data gaps** — what could not be measured, named per metric (never convert a failed query into a "no measurements" or "not used" claim):
    - Core Web Vitals empty: Speed Insights returned no measurements for the 14-day window — the `cwv_poor` gate stayed dormant; no claims about LCP/INP/CLS are made.
    - ISR empty: the project does not use Incremental Static Regeneration — the `isr_overrevalidation` gate stayed dormant.
    - Middleware empty: no `middleware.ts`, or its matcher excludes all observed traffic — the `middleware_heavy` gate stayed dormant.
    - Image transformations empty: no `next/image` usage or no images served in the window.
    - BotID checks empty: BotID is disabled — see the `platform_bot_protection` recommendation for the toggle.
    - Cold-start data near-zero: Fluid Compute may already be enabled, or the traffic pattern keeps warm instances available — the `cold_start` gate evaluates the data but emits no candidate.
13. **Deployment-readiness checklist (pre-deploy runs only)** — the concrete steps before the first deploy, each with its owner and its evidence: fix the verified recommendations above; deploy with `deploy-to-vercel`; confirm the production URL responds and re-time the slow routes live; enable Observability Plus from the Vercel dashboard's Observability tab; re-run the standard audit once traffic accumulates so routes rank by measured latency, cache hit rate, and cost. Never present this checklist as a traffic-ranked audit — it is the pre-deploy tier's output, and route ranking by traffic waits for a deployment with traffic.

**Enterprise opening (plan = enterprise only).** Before the code-level recommendations, surface the four account-level checks in this order: (1) Observability Plus enabled? (from `signals.observabilityPlus` — if false, the whole audit degrades; surface as a top-of-report item); (2) reverse proxy in front? (heuristic from response headers / CNAME chain when collected — a non-Vercel CDN over Vercel ISR is usually wasted spend); (3) WAF rules enabled? (from `signals.project.security` — BotID + managed rules absent on a project with bot evidence is the most common cost spike); (4) ISR read:write ratio (from ISR reads + writes, including CDN-tier reads before flagging "writes > reads").

**Voice.** Write in Vercel's customer-facing voice: sharp teammate, clear, competent, no fluff. Plain words ("use", not "leverage"; "reduce", not "optimize" when the action is specific). Direct, no apologetic preambles, no marketing language. Short bullets and tables; full sentences with punctuation in reports. Never use: `seamlessly`, `effortlessly`, `powerful`, `robust`, `leverage`, `unleash`, `blazing`, `lightning-fast`, `turnkey`, `holistic`, `best-in-class`, `next-generation`, `cutting-edge`, `world-class`, `streamline`, `elevate`, `harness`, `crafted`, `myriad`, `plethora`, `empower`, `utilize`; filler adverbs `just`, `simply`, `actually`; hedge starts `Consider`, `You may want to`, `It is important to note`; rhetorical reframes ("It's not X, it's Y"); unicode arrows in prose (`->`, `→`, `⇒`). Use the customer terms: `recommendations ready`, `observations from investigation`, `investigated, no change recommended`, `not investigated in this run`. Avoid: `sub-agent`, `abstention`, `passRate`, `quality score`, `gate`, `LLM`. Replace internal terms: `inv` → `function invocations` or `requests`; `p95` → `95th percentile`; `perf` → `performance`; `CWV` → `Core Web Vitals`. Product names: `Observability Plus` (never OPlus/O11y Plus), `Vercel Functions` (not "serverless functions" for the product), `fluid compute` mid-sentence, `BotID`, `AI Gateway`, `AI SDK`, `Edge Config`, `Routing Middleware`, `Web Analytics`, `Hobby` / `Pro` / `Enterprise` capitalised as plan names. Mirror billing names from the user's dashboard; if it says `Edge Requests`, use that — do not rename it.

### 2. Write the final message

- Plain language, in the user's language (Bengali for the user when he is speaking Bengali; otherwise the language he used for the request).
- Lead with the top recommendation and its measured evidence. State the cost impact as a magnitude word only.
- Use the customer terms: `recommendations ready`, `observations from investigation`, `investigated, no change recommended`, `not investigated in this run`. Avoid: `sub-agent`, `abstention`, `passRate`, `quality score`, `gate`, `LLM`.
- End with the approval ask: applying any fix, changing project settings, or redeploying needs the user's explicit approval. List the fixes as options; do not apply any.
- Save the final message text to `$RUN_DIR/final-message.md` and print it verbatim as your return's `finalMessage`. Do not add highlights, debug notes, raw counts, or extra explanation beyond it.

### 3. Failure copy — use verbatim, no sales copy, no process detail

- **No traffic in the last 14 days:** "This project has no meaningful traffic in the last 14 days, so route-level metrics are sparse. I can still check traffic-independent scanner findings and project settings, but I cannot rank route fixes until traffic accumulates."
- **Not deployed yet:** "This project has no production deployment, so there are no Vercel metrics to rank by. I audited the local build instead — bundle sizes, local timings, and code patterns — and the report lists what to fix before the first deploy. Deploy with `deploy-to-vercel`, then re-run the audit once traffic accumulates."
- **Route-level metrics unavailable:** use the verbatim choice template below. Do not silently fall back to code-only mode; present the two-path choice: enable Observability Plus and rerun the metric-backed audit, or accept a limited code-only run. In Muse runs, "route-level metrics" means the connector + `curl` measurement layer — if that layer itself is unavailable (connector not connected, URLs unreachable), say exactly which layer failed instead of invoking Observability Plus.

**Per-route metrics are unavailable.** (Observability Plus blocker template — render this first, then wait for the user's choice. Replace only `<detail>`. Do not add a preface; the heading is the opening line.)

```md
**Per-route metrics are unavailable.**

<detail>

This audit needs route-level metrics to rank fixes by observed latency, cache hit rate, error rate, cold-start rate, and Incremental Static Regeneration reads and writes. Without them, I can run a scanner-only audit for traffic-independent code issues, but I cannot tell which routes matter most or prove cost impact.

Docs: https://vercel.com/docs/observability/observability-plus

Choose one:
1. Enable Observability Plus, then re-run the metric-backed audit.
2. Continue in scanner-only mode for a limited audit.
```

Ask as a structured question when the host supports it: "Enable Observability Plus and re-run, or continue with a limited scanner-only audit?" with options `Enable and re-run` ("Use route-level metrics to rank the routes that matter most for cost and performance.") and `Run scanner-only` ("Check traffic-independent code patterns without route ranking or proven cost impact."). Use the full product name; do not abbreviate product names or metrics in blocker copy.

Blocker details (`<detail>` per blocker):

| Blocker | Detail |
|---|---|
| `payment_required` | `Detected: route-level metrics were recognized for this team, but these metric queries are not usable.` |
| `no_oplus_probe` | `Detected: this team does not expose the route-level metrics this audit needs.` |
| `not_linked` | `Detected: this app directory is not linked to a Vercel project.` |
| `forbidden` | `Detected: the Vercel CLI is authenticated to a team that cannot read this project.` |
| `project_not_found` | `Detected: the project ID is not visible to the authenticated team.` |
| `project_disabled` | `Detected: route-level metrics are enabled for the team but disabled for this project.` |
| `all_failed_other` | `Detected: every per-route metric query failed. Error code: <code>.` |

Special cases: for `not_linked`, do not use the template — link the app directory first. For `forbidden` and `project_not_found`, ask the user to confirm the exact project and team/personal scope before presenting the choice. For `project_disabled`, do not present it as a team subscription problem — ask the user to enable it for this project, then re-run. For `no_traffic`, do not use this template — tell the user the project has no meaningful traffic in the 14-day window, then ask whether to run scanner-only now or come back after traffic accumulates.

If the user chooses **Enable and re-run**, stop after this short response: "Enable Observability Plus from the Vercel dashboard's Observability tab, then tell me to rerun. I'll restart the metric-backed audit once route-level metrics are available." Do not include raw team IDs, org IDs, project IDs, pricing language, dashboard screenshots, or extra persuasion.

If the user chooses **Run scanner-only**, continue with scanner-only steps: re-run collection with the limited flag, run code scanners, launch only traffic-independent findings, and render a clear data gap (per-route metric gates were skipped because the data was unavailable). Do not imply the scanner-only report is a complete optimization audit.
- **Project is not linked:** "This worktree is not linked to a Vercel project. Run `vercel link --yes --project <project-name-or-id> --cwd <app-dir>` and rerun the audit. If the team is known, add `--team <team-id-or-slug>`." (For the user's Muse runs the Vercel connector resolves the project instead; keep the message accurate to the path actually used.)
- **Most route-to-file mappings failed:** "The route inventory matched fewer than half of the routes we saw in observability. This is common in monorepos with custom routing. I've surfaced what I can match; the rest appear in the 'Not investigated in this run' section."

## Return contract

Return exactly:

```json
{
  "reportFile": "<path>/report.md",
  "finalMessageFile": "<path>/final-message.md",
  "finalMessage": "<verbatim final message text>",
  "recommendationsReady": 0,
  "noChangeCount": 0,
  "notInvestigatedCount": 0,
  "withheldCount": 0,
  "notChecked": ["<anything left unchecked across the run>"]
}
```

## Rules that never bend

- Render only from `verify.json`. Never summarize from raw investigate outputs — render-time dedupe, platform caps, and withholds can change the visible count.
- Never state a `$N` saving, a percentage saving, a Lighthouse score, or any metric that was not measured in this run.
- Every report ends with what was not checked and when each live fact was checked.
- The report recommends; it does not apply. No fix, setting change, or redeploy happens in this phase.
