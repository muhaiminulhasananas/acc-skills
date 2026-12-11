---
name: web-perf
description: "Use when the user asks how fast a site loads, why it is slow, or for a Lighthouse, PageSpeed, or Core Web Vitals LCP INP CLS audit — measure website speed, bundle size, images, fonts and caching, then rank fixes by impact. Also covers core-web-vitals and performance audits and speeding up a Vercel site. Do NOT use to deploy a site (use deploy-to-vercel), for SEO rankings or store conversion work (use seo-ecommerce / claude-ecom), or for a single quick fact."
---

# Web Performance (Muse)

Turn "my site feels slow" into measured numbers, a named culprit for each bad number, and fixes ranked by impact — with nothing claimed that was not actually measured. Built from Cloudflare's `web-perf` skill (cloudflare/skills, read in full 2026-11-16), rebuilt for Muse: the original is a single flat file built around Chrome DevTools MCP tools (`navigate_page`, `performance_start_trace`, `performance_analyze_insight`) that do not exist in Muse, so it cannot run at all here. This version replaces that tooling with what Muse can really do — `curl` timing, a curl-based request waterfall (`scripts/measure-waterfall.py`, the path that actually runs in this VM), a single attempted `npx lighthouse` run that hands off to the live browser when it fails (it fails in this VM — see Honest limits), and PageSpeed Insights / CrUX field data with the keyless-quota failure recorded honestly — and adds what the original lacks: a measurement-first verification gate, effort tiers, a before/after re-measure, and a structured report.

## When to use

- The user asks how fast a site loads, why it is slow, or for a Lighthouse / PageSpeed / Core Web Vitals check.
- A Vercel site (e.g. ShopExample) needs a performance audit or a speed improvement plan.
- The user wants bundle, image, font or caching optimisation for a site they own.
- A regression is suspected: "it got slower after the last deploy".

## When NOT to use

- Deploying, previewing, or rolling back a site — use **deploy-to-vercel**.
- SEO rankings, keywords, or store conversion analysis — use **seo-ecommerce** (SEO) or **claude-ecom** (orders/sales data). Performance is one ranking input, not the SEO job.
- A single quick fact ("what is LCP?") — answer directly.
- Native app performance (ExampleApp Android app) — this skill is for websites, not apps.
- Live-browser functional testing (clicking through a site, checking it renders correctly) — use **webapp-testing**. Web-perf measures speed; webapp-testing checks behaviour.

## Honest limits — read before promising anything

- **No live browser runs from a skill.** Muse has no Chrome DevTools MCP here, so there is no `navigate_page` / trace / insight tool. The lab Lighthouse run happens in the user's own browser or via a live-browser agent (the measure phase writes a `browser-brief.md` for that pass). Say which route was used.
- **Lab Lighthouse does NOT run in this VM — diagnosed 2026-11-16.** Hatch's bundled Chrome refuses to start (`Hatch WebGL domain policy is required for browser startup`); a stock Chromium installed via `npx puppeteer browsers install chrome` starts and renders local files but cannot reach the network through the VM's authenticated egress proxy (net_error -336 / -105). `npx lighthouse` therefore cannot load any URL here. The measure phase attempts it once, records the verbatim error, and hands the lab run to the live browser — it never presents a missing lab run as a score.
- **What DOES run in this VM: the curl waterfall.** `scripts/measure-waterfall.py` measures the document (TTFB, headers) plus a timed request waterfall for every asset the HTML references — request count, total bytes by kind, render-blocking assets, cache headers, compression. That is the primary in-VM measurement. It cannot produce LCP / INP / CLS / Speed Index — those need a rendering browser, so without a lab run they are "not measured", never estimated.
- **Field data (real users) is unreliable keyless.** The keyless PageSpeed Insights API returns HTTP 429 (shared daily quota exhausted, confirmed 2026-11-16) and the `pagespeed.web.dev` page sticks at "Running analysis / data loading" when read with `browser.open`. The measure phase tries the API (one retry), then a user-supplied key if one exists, then the page — and records which route produced the numbers, or that field data was not measured. A keyed PSI call needs a key the user supplied through the secure connection flow, never in chat.
- **A lab score is not a field score.** Lighthouse runs on a fast datacentre connection, not a Bangladeshi mobile network. Always report lab and field numbers separately and label which is which. For the user's users, the field number on a slow 4G connection is the one that matters.
- **Never claim a number that was not run or seen.** A threshold from memory is not a measurement. A fix with no measured before/after is an unproven suggestion, not a result.
- **Thresholds go stale.** Before citing any Core Web Vitals threshold or Lighthouse weight, check the current page: `https://web.dev/articles/vitals` and `https://developer.chrome.com/docs/lighthouse/performance/performance-scoring`. Retrieval beats pre-training.

## Thresholds (starting values — verify against web.dev before citing)

| Metric | Good | Needs improvement | Poor |
|---|---|---|---|
| LCP (largest contentful paint) | < 2.5s | < 4s | > 4s |
| INP (interaction to next paint) | < 200ms | < 500ms | > 500ms |
| CLS (cumulative layout shift) | < 0.1 | < 0.25 | > 0.25 |
| TTFB (time to first byte) | < 800ms | < 1.8s | > 1.8s |
| FCP (first contentful paint) | < 1.8s | < 3s | > 3s |
| TBT (total blocking time) | < 200ms | < 600ms | > 600ms |
| Speed Index | < 3.4s | < 5.8s | > 5.8s |

Core Web Vitals pass/fail is judged on the 75th percentile of real-user (field) data, not on a single lab run.

## Effort tiers — scale to the ask

| Tier | When | Phases |
|---|---|---|
| quick | One URL, user wants a fast verdict | Measure only (TTFB + PageSpeed read), short verdict, no fix plan |
| standard | The default: audit one site and fix it | All 5 phases |
| deep | High-stakes or a regression after a deploy | All 5 phases + a second measure run after fixes, plus a comparison against the previous deployment |

Never run a deep tier on a quick question. Never present a quick tier as a verified audit.

## Phases — one subagent per phase

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the files and numbers on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Measure | `skills/measure/SKILL.md` | TTFB via curl (median of 3), request waterfall via `scripts/measure-waterfall.py`, one Lighthouse attempt (fails in VM — browser brief written), field data via PageSpeed Insights / CrUX; writes the raw numbers to disk |
| 2. Diagnose | `skills/diagnose/SKILL.md` | Breaks down LCP / INP / CLS into culprits, rates each metric, kills non-issues (0ms impact) |
| 3. Network & bundle | `skills/network-bundle/SKILL.md` | Request inventory, render-blocking chains, bundle size and dead code, image/font/caching checks |
| 4. Fix | `skills/fix/SKILL.md` | Specific fixes with code/config, Vercel-specific optimisations, ranked by estimated impact |
| 5. Verify | `skills/verify/SKILL.md` | Re-measures after fixes, before/after table, report per template, "what was not measured" |

## Rules that never bend

- **Measure before recommending.** Confirm something is unused before suggesting removal; confirm a resource is render-blocking before suggesting deferring it.
- **Quantify impact.** Every recommendation carries an estimated saving (ms or KB) and a source for the estimate (Lighthouse opportunity, measured payload, or labelled estimate). Don't prioritise changes with 0ms impact — note them and move on.
- **Be specific.** "Compress hero.png (450 KB) to WebP (~90 KB)" not "optimise images". Name the file, the size, and the fix.
- **Prioritise ruthlessly.** A site with 200 ms LCP and 0 CLS is already excellent — say so and stop.
- **Field beats lab.** When lab and field disagree, trust field data and say why the lab run differs.
- **Only the user's own sites get code changes.** Auditing a third-party site stops at measurement and public recommendations — no codebase phase, no fix edits.
- **Approval before any outward action.** No deploy, no config change on a live project, no message to anyone, without the user's explicit approval for that step. Measuring is read-only; fixing is not.
- **Evidence lives on disk** (`~/workspace/web-perf/<slug>/`), not in chat alone. Verify reads from the persisted numbers, never from memory alone.
- **No secrets.** Never put an API key, token, or password in a skill file, a command, or a report. PageSpeed Insights reads need no key; if a keyed API is ever needed, the user supplies it through the secure connection flow, never in chat.

## Vercel note (the user's stack: Vercel + Supabase)

Vercel-specific levers live in the fix phase: `next/image` optimisation, Edge Middleware vs Serverless, ISR / caching headers, Speed Insights, and checking the deployment's region and function logs via the Vercel connector (read its `CONNECTOR.md` first). This skill measures and recommends; the actual deploy or rollback is deploy-to-vercel's job.

## Worked examples

**Example 1 — standard tier.** User: "My ShopExample site feels slow on phones." Measure runs `curl` (TTFB 1.9 s) and the waterfall script (87 requests, 1.4 MB, hero PNG 1.1 MB, 3 font weights); the Lighthouse attempt fails in the VM, so a `browser-brief.md` goes to the live-browser pass, which returns LCP 4.8 s, CLS 0.31; PageSpeed field data confirms LCP 4.2 s at the 75th percentile. Diagnose traces LCP to the uncompressed hero image and CLS to product images with no dimensions. Network-bundle finds the hero is a 1.1 MB PNG and three font weights load. Fix ranks "convert hero to WebP + `fetchpriority`" first (est. −2 s LCP), then image dimensions, then font subsetting. Verify re-runs the waterfall after the deploy (hero now 90 KB WebP, total payload down) and notes lab LCP as pending until the live-browser re-run; field marked pending until the CrUX window refreshes.

**Example 2 — quick tier.** User: "Is my site's TTFB okay?" Measure only: `curl` shows TTFB 320 ms, status 200, `cache-control: public, max-age=60`. Verdict in one line — good, no audit needed — and stop.

## Output format

Every audit ends with:

1. **Core Web Vitals summary** — table: metric, lab value, field value (or "not measured"), rating.
2. **Top issues** — prioritised, each with estimated impact (high/medium/low) and the culprit file or element.
3. **Recommendations** — specific fixes with code snippets or config changes, ranked by impact.
4. **Codebase findings** — framework/bundler detected, optimisation opportunities (omit if no codebase access).
5. **What was not measured** — every number the run could not collect, and why.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase.
- `muse.exec` — `curl` timing, `scripts/measure-waterfall.py` (the VM working path), the one Lighthouse attempt.
- `browser.open` / `browser.search` — PageSpeed Insights and CrUX field data, current thresholds and Lighthouse scoring docs.
- Vercel connector — deployment, region, function logs, Speed Insights (read its `CONNECTOR.md` first).
- `muse.read` / `muse.exec` — codebase analysis for the user's own repos (framework, bundler, bundle stats).
- Artifact tools — write the audit report as a document when the user asked for a file.
