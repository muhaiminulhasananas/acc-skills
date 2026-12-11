---
name: vercel-optimize
description: "Use when the user asks to optimize, speed up, or cut the cost of a project already deployed on Vercel — slow routes, big bundle, long builds, cold starts, high bill, or bad caching — or audit a not-yet-deployed app locally before its first deploy (pre-deploy tier). Runs a metrics-first audit: collects real Vercel signals and live measurements first, investigates only the routes those signals point at, and returns ranked recommendations with evidence. Do NOT use to deploy a new project (use deploy-to-vercel), or for a how-Vercel-works question (answer directly)."
---

# Vercel Optimize (Muse)

Run an observability-first optimization audit of a project already deployed on Vercel. Measure first, then recommend — never the other way round.

Built from Vercel's own `vercel-optimize` skill (`vercel-labs/agent-skills`, ~30k stars — the largest skill in that collection; original version 1.2.0, gate version 1.8.0, commit `1a2c79d`, 2026-10-27), rebuilt for Muse: the original is a Claude Code skill that depends on the Vercel CLI v53+ (`vercel metrics`, `vercel usage`, `vercel contract`), a set of local Node scripts (`collect-signals.mjs`, `gate-investigations.mjs`, `deep-dive.mjs`, `verify-and-regen.mjs`, `render-report.mjs`, `scan-codebase.mjs`, `merge-signals.mjs`, `prepare-investigation-brief.mjs`, `reconcile-candidates.mjs`, `collect-sub-agent-outputs.mjs`, `budget-summary.mjs`) and ~30 `lib/` modules (15 gates, 15 scanners, 12 sanitizers, a 30-type claim verifier), plus 10 reference docs, 7 playbooks, 41 support topics, and a 99-URL citation library — all read in full 2026-11-16 and safety-scanned (no credentials, tokens, deletion, exfiltration, or obfuscation; the only shell-outs are the Vercel CLI and `rg` via `execFile`, with token redaction in the CLI helper). None of those scripts or CLI commands exist in Muse, so this version keeps the original's doctrine — metrics first, deterministic gates, candidate-bound scope, version-aware citations — and re-implements every step with Muse's real tools: the Vercel connector, `curl` timing, live URL fetches, and the workspace source. See `improvements.md` for the full delta and the re-research log. Nothing from the original was copied into this skill; thresholds, scanner names, and template strings are restated as Muse-native rules.

## When to use

- The user asks to optimize, speed up, or cut the cost of a Vercel deployment.
- A route is slow, the bundle is big, builds take too long, functions cold-start, or the bill jumped.
- The user asks for a performance or cost audit of a deployed Vercel project.
- The app is not deployed yet and the user wants it checked before the first deploy — run the **pre-deploy tier** below, never the standard pipeline on a project with no deployment.

## When NOT to use

- The project is not deployed yet and the user wants it deployed — use `deploy-to-vercel` first, then audit the live deployment. If they want the app checked before deploying, run the pre-deploy tier instead of the standard pipeline.
- The user only asks how Vercel works, what something costs, or whether to use Vercel — answer directly, or use `search_vercel_documentation` for one fact.
- The app lives somewhere else (Netlify, a VPS, Replit) — this skill is Vercel-only.
- The input is a single static file with no `package.json`, no framework source, and no Vercel project (a mockup, a screenshot export, a lone HTML file) — that input is outside this skill's scope. Stop and say so; offer the pre-deploy tier (build a minimal deployable app from the design first) or stop. Never run the standard pipeline on such an input: with no deployment, no traffic, and no source, every gate goes dormant and the run returns an empty report that proves nothing.

## Standing rules

- **Metrics first. Never invent a metric.** A recommendation must trace to a measured signal: a Vercel connector read, a `curl` timing, a build log line, or a file actually read. A number that was not measured is not reported as a number — it is labelled an estimate with its basis, or left out.
- **No `$N` savings claims.** Cost impact is stated in magnitude phrases only ("small", "moderate", "large"), never as a dollar amount. The original forbids customer-facing `$N` savings and this version keeps that rule.
- **Candidate-bound scope.** Investigate only files named by a gated candidate or a route-local import chain. Repo-wide grep is out of scope; if an investigation needs it, the candidate is malformed — drop it or abstain.
- **Approval before outward action.** The audit only reads and recommends. Applying a fix, changing project settings, redeploying, or spending money needs the user's explicit approval for that run. Never change a live project as a side effect of auditing it.
- **No secrets in chat or files.** Env-var values (Supabase keys, Stripe keys, tokens) are never printed, echoed, or written into skill files or run files. If the user pastes a secret, use it once for the connector call and never repeat it. Never ask for a Vercel token — the Vercel connector signs in through its own page.
- **Budgets are hard stops.** Default candidate budget is 6, with the diversity selection in the gate phase (one per failure mode first, kind caps 2/2/2 second, final fill). Connector calls: max 3 retries on a transient failure. Live-URL fetches: max 3 per URL. When a budget is spent, stop and report — never retry endlessly.
- **Production scope must be exact.** Resolve the team and project before collecting any signal. An ambiguous project or team is a stop-and-ask, never a guess — unscoped reads can report the user's personal account while the metrics belong to a team project. Resolve raw team IDs to slugs and raw user IDs to usernames, and verify the resolved account can read the resolved project before drawing any conclusion about metrics or billing.
- **All signals share one 14-day window.** Never pin a different window per query. A failed read becomes `null` with a note, never a crash of the whole collection, and never a guessed value.
- **Out of scope.** Deployment artifact size alone; build-time issues without runtime impact (except Build Minutes billing pressure, via the `build_minutes_fanout` gate); security advisories and credential rotation (except when a security setting is also a cost lever — BotID = bot traffic = edge cost, via `platform_bot_protection`); commercial / billing-process trivia. Route these out, do not investigate them.

## The tools (Muse)

Read `/opt/hatch/connectors/vercel/CONNECTOR.md` first. The Vercel connector CLI is `/opt/hatch/bin/vercel`:

```text
/opt/hatch/bin/vercel status
/opt/hatch/bin/vercel list-tools
/opt/hatch/bin/vercel call-tool --name <tool> --arguments-json '<JSON object>'
```

Always build arguments from the **live** `list-tools` schema for the run. The tools this skill relies on (confirm each exists in `list-tools` before calling it):

| Need | Tool |
|---|---|
| Connection state | `status` |
| Team / project resolution | `list_teams`, `list_projects`, `get_project` |
| Deployment state | `list_deployments`, `get_deployment` |
| Build evidence | `list_deployment_events` |
| Runtime evidence | `get_runtime_logs`, `get_runtime_errors` |
| Docs, not guesses | `search_vercel_documentation` |

**Live measurement** (no connector tool covers this, so use the shell — read-only, no writes):

```bash
curl -s -o /dev/null -w 'ttfb=%{time_starttransfer} total=%{time_total} size=%{size_download}\n' <url>
curl -s -I <url>   # cache-control, x-vercel-cache, content-encoding, age
```

**Framework versions** come from the project's own `package.json` (read it, never guess). **Citations** come from `search_vercel_documentation` and the framework's own docs fetched with `browser.open` — a recommendation cites only docs that match the detected framework version; a version-mismatched citation is stripped in verification.

**What Muse does not have:** the original's `vercel metrics` / `vercel usage` / `vercel contract` CLI commands and its Node scripts do not exist here, and there is no Lighthouse binary guaranteed in the VM. Do not claim a Lighthouse score, a Web Vitals number, or an Observability Plus route metric unless a tool actually returned it. If `npx lighthouse` runs successfully in the run, its output may be cited with the run time; if it is not installed, say so and use `curl` timing instead. Route-level metrics in Muse come from connector reads + `curl` timings, not Observability Plus — say that plainly in the report instead of claiming Observability Plus coverage. The gate thresholds in the gate phase are the original's Observability Plus thresholds; each has a labelled Muse proxy, and a gate whose proxy cannot be evaluated stays dormant with a recorded data gap. **Pre-deploy tier:** when the project has no production deployment (or the Vercel project cannot be read — `forbidden`, `project_not_found`, `not_linked`), the audit does not return an empty report. It switches to the pre-deploy tier: a local production build (`next build` or the framework equivalent) supplies real bundle and build evidence, a local production server (`next start`) supplies `curl` timings labelled `local-proxy` with check times — never presented as Vercel metrics — and the 15 scanners run over the real code. Traffic-dependent gates stay dormant; scanner-driven and platform-config gates can fire on real code and config facts. The pre-deploy tier exercises the full pipeline (collect → gate → deep-dive → investigate → verify → report) on evidence that exists, and ends with a deployment-readiness checklist instead of a route ranking by traffic.

## Phases — one subagent per phase

Dispatch with `subagent.spawn`, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases run in order; each phase's return is verified before the next starts. A subagent's "success" report is never evidence on its own — check the files it wrote on disk before telling the user anything.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Collect | `skills/collect/SKILL.md` | Resolve team/project, collect Vercel signals + live measurements + codebase scan (15 scanners, route inventory, application profile), merge into `signals.json` — the only evidence the rest of the run may use |
| 2. Gate | `skills/gate/SKILL.md` | Deterministic ranking of candidates from `signals.json` — 15 named gates with exact thresholds, auth disqualifier, hard gates, diversity selection, default budget 6 — returns `gate.json`; nothing is investigated before this exists. Asks the budget checkpoint when the default budget skipped candidates |
| 3. Deep-dive + Reconcile | `skills/deep-dive/SKILL.md` | Re-measure each gated candidate with a second independent signal pass, then deterministically drop disproven candidates (`metric_mismatch`, `error_storm`, `deployment_regression`, `scanner_only_no_metric`) into observations — returns `reconciled-investigation.json` |
| 4. Investigate | `skills/investigate/SKILL.md` | One brief per kept candidate (brief = candidate + deep-dive evidence + version-filtered citations + playbook + up to 3 support topics); 1–2 briefs inline, 3+ as one subagent per brief — each returns one JSON recommendation or one JSON no-change finding |
| 5. Verify | `skills/verify/SKILL.md` | Verifies every claim (30 claim types), applies the 12 sanitizers, grades quality (floor 0.55, prune cap 30%), withholds unsafe or unproven recommendations; regen plan for failures (one retry, accept only if pass rate does not drop) |
| 6. Report | `skills/report/SKILL.md` | Ranked report + final message in the user's language; cost in magnitudes only; cost breakdown, strengths, data gaps, observations, gated-out candidates still listed |

## The 15 gates at a glance

The gate phase runs these threshold rules (full definitions + Muse proxies in `skills/gate/SKILL.md`). Sort is priority descending, then kind, then route. Account-scope gates never compete with code-scope gates for the budget.

| Gate | Threshold (original) | Scope |
|---|---|---|
| `slow_route` | (p95 > 500ms AND inv ≥ 1400) OR (p95 > 1500ms AND inv ≥ 250); 5xx rate > 50% disqualifies | route |
| `uncached_route` | requests > 500 AND hitRate < 0.5 AND GET share > 0.2 | route |
| `route_errors` | count > 250 OR (totalRequests ≥ 1000 AND errorRate > 0.01) | route |
| `cold_start` | coldPct > 0.4 AND total ≥ 1000 | route |
| `isr_overrevalidation` | writes/reads > 0.5 AND writes > 100 | route |
| `cwv_poor` | LCP p75 > 2500 OR INP p75 > 200 OR CLS p75 > 0.1, AND Speed Insights count > 50 | route |
| `external_api_slow` | p75 > 2000ms AND calls ≥ 500 | route |
| `middleware_heavy` | middlewareInv/totalInv > 0.5 AND middlewareInv > 1000 | account |
| `observability_events_attribution` | Observability Events share > 0.20 (critical > 0.30) | account |
| `usage_spike_triage` | any-day total > 2× mean OR any-day SKU > 3× SKU mean | account |
| `build_minutes_fanout` | Build Minutes share > 0.15 OR turbo-force-bypass finding | account |
| `platform_bot_protection` | botIdEnabled = false AND (botPct ≥ 0.05 OR edge cost ≥ $25/window OR requests ≥ 14k/14d) | account |
| `platform_fluid_compute` | fluid = false AND (cold-start signal OR route p95 > 1000ms AND inv > 1000) | account |
| `region_misconfig` | single-region pin AND routes.length > 20 | account |
| `scanner-driven` | per-kind minimum match count; cold-path findings dropped unless traffic-independent | mixed |

Auth-like routes (`login|logout|auth|account|dashboard|checkout|cart|profile|session|me`) are disqualified from cache-kind candidates. Vercel Workflow runtime endpoints (`/.well-known/workflow`, `/api/.well-known/workflow`) and the Flags endpoint (`/.well-known/vercel/flags`) are hard-gated — never investigated as optimisation targets.

## Cost magnitudes (never precise dollars)

Performance numbers stay precise because they are observed ("Reduce /api/products 95th percentile duration from 850ms toward ~250–400ms based on similar cached routes"). Cost is always a magnitude phrase, computed from the billed cost of the affected dimension × a conservative fraction (`high` 0.4, `medium` 0.2, `low` 0.1):

| Estimated reduction | Magnitude | Phrase |
|---|---|---|
| < $5/mo | `negligible` | "small cost impact at current traffic" |
| $5 – $50 | `small` | "low-tens of dollars per month at current traffic" |
| $50 – $500 | `medium` | "hundreds of dollars per month at current traffic" |
| $500 – $5,000 | `large` | "low-thousands of dollars per month at current traffic" |
| > $5,000 | `very-large` | "thousands+ of dollars per month at current traffic" |

## Playbooks (0–2 per run)

Collect detects the application profile from frameworks + dependencies + routes (AI checked first) and investigate shapes phrasing and ordering from the matching playbook — never evidence. `ai-application` (AI SDK / AI Gateway / Sandbox), `ecommerce` (Stripe, Shopify, cart/checkout — ShopExample's profile), `saas` (auth, dashboards, multi-tenant), `api-service` (mostly API routes, no UI), `content-site` (blog/docs, mostly static), `marketing` (landing pages, A/B tests), `sveltekit` (SvelteKit projects). Full priority patterns and gotchas per playbook live in the investigate phase.

## Effort tiers — scale to the request

| Tier | When | Phases |
|---|---|---|
| pre-deploy | The app is not deployed yet (or the Vercel project cannot be read) and the user wants it checked before the first deploy | Collect (local build + local server + scanners, `preDeploy: true` in `signals.json`) → Gate (traffic-dependent gates dormant, scanner/config gates live) → Deep-dive (fresh local-server re-measurement) → Investigate → Verify → Report (readiness checklist, no traffic ranking) |
| quick | User names one route or one symptom ("the checkout page is slow") and wants a fast answer | Collect (scoped to that route) → Gate (budget 2) → Deep-dive → Investigate → Verify → Report |
| standard | The default: a full audit of a deployed project | All 6 phases, default budget 6 |
| deep | High bill, production incident, or user asked for exhaustive coverage | Standard, plus: budget up to 12 on the user's say-so, and a second collect pass after fixes are applied to measure the change |

Never run a deep tier on a quick question. Never present a quick tier as a full audit — say which checks were skipped. Never present a pre-deploy tier as a traffic-ranked audit — say plainly that timings are local proxies and route ranking by traffic waits for a deployment with traffic.

## Worked example

**ShopExample web app, standard audit.** User: "audit ShopExample on Vercel, it's slow and the bill went up". Collect resolves the team and the ShopExample project, reads the latest production deployment and its build events, pulls runtime errors, and times the live routes with `curl` — the `/menu` route shows a 1.8s TTFB and a `x-vercel-cache: MISS` on repeat fetches, while the build log shows a 9-minute build dominated by one large dependency. Gate ranks 6 candidates: uncached `/menu` data fetch first, the oversized dependency second, the rest gated out and listed. Investigate reads only the files the candidates name and finds `/menu` refetches Supabase on every request with no cache policy, and the dependency is imported by a single admin page but bundled everywhere. Verify confirms the file/line evidence, checks the cache recommendation against the detected Next.js version's docs, and withholds a suggested `force-dynamic` removal that would have broken an auth-sensitive route. Report ranks the two fixes with measured evidence, states cost impact as "moderate" (no dollar figure), lists what was gated out, and asks for approval before any change is applied.

**Quick tier, one route.** User: "why is /checkout slow?" Collect times `/checkout` (TTFB measured, not guessed), reads its runtime logs and the deployment's build events, and scans only the checkout route's import chain. Gate budgets 2 candidates. The report names the one verified cause — a blocking Supabase query before first byte — with the measured TTFB, and says plainly that the rest of the site was not audited.

**Pre-deploy tier, not yet deployed.** User: "audit ShopExample before we deploy it — is it ready?" Collect finds no production deployment (the Vercel project cannot be read: the team scope returns `forbidden`), so it switches to the pre-deploy tier instead of returning an empty report. It runs `next build` (8.0 s, route table recorded), starts the local production server, and times the routes twice each with `curl` — `/menu` shows a 1.2 s TTFB on both runs against 8.8 ms for the fastest warm route, and `/api/products` returns no `Cache-Control` header at all. The 15 scanners flag 8 findings on the real code: `force-dynamic` + `headers()` on `/menu`, a broad-matcher `middleware.ts`, `productionBrowserSourceMaps: true`, a single-region `iad1` pin in `vercel.json`, a 716,800-byte `public/hero-banner.jpg`, and raw `<img>` tags. Gate launches 7 candidates (traffic-dependent gates dormant, each with a recorded reason) and the budget checkpoint fires because the default budget of 6 skipped one. Deep-dive re-times `/menu` on a fresh server run and confirms the 1.2 s reading. Investigate confirms the cause in `app/menu/page.tsx` — a blocking 1,200 ms data fetch before first byte with no cache policy — and verify grades the recommendation before it reaches the report. The report ranks the fixes with local-proxy evidence labelled as local, lists the dormant gates, and ends with a deployment-readiness checklist: fix the findings, deploy with `deploy-to-vercel`, enable Observability Plus, then re-run the standard audit once traffic accumulates.

## Rules that never bend

- No recommendation without a measured signal behind it. "Probably slow" is not a finding.
- No `$N` savings, no invented Lighthouse score, no invented metric of any kind.
- A not-deployed project never gets an empty standard report. When there is no production deployment (or the Vercel project cannot be read), run the pre-deploy tier; when even a local app cannot be built or started, stop and say exactly what is missing. A run that measured nothing and recommends nothing is a failed run, not a clean audit.
- Do not silently fall back to a code-only audit when metrics are unavailable: tell the user the two paths (connect / enable what is missing and rerun, or accept a limited code-only run) and wait for their choice.
- Do not recommend caching an auth-sensitive, error, fallback, or geolocation-varying response unless evidence proves it is safe to cache — and name the exact cache policy when caching is recommended.
- Do not frame wall-clock duration as a problem by itself for streaming, SSE, or intentionally long-lived routes; require evidence of avoidable pre-first-byte work, high active CPU, duplicate invocations, or post-response work that can move out of the user-visible path.
- Never recommend "verify X is on" for a fact already present in `signals.json` (Fluid compute status, memory tier, regions, concurrency, timeout).
- Say what was not checked. Every report ends with the run's evidence list, the time each live fact was checked, and what was skipped.
