---
name: canary-watch
description: Watch a deployed URL after a release, merge, or dependency upgrade — HTTP status, console and network errors, static assets, API health, SSE streams, and performance versus baseline — with alert thresholds and a clear healthy/regressed verdict. Use for post-deploy verification and launch-window monitoring.
---

# Canary Watch

A deploy is not done when CI goes green; it's done when the live URL behaves. This skill checks the deployed surface against its pre-deploy baseline and says plainly whether the release is clean.

## Modes

- **Quick check** — one pass, immediate report. Default after any deploy.
- **Sustained watch** — repeat at an interval for a bounded window (launch, risky migration). Always set an end; an unbounded watch becomes noise nobody reads.
- **Compare** — staging vs production side by side, to catch environment drift before promotion.

## What to check each pass

1. **HTTP** — status, redirects, TLS validity, response time vs baseline.
2. **Content markers** — key elements present (heading, nav, primary CTA, footer); a 200 with an empty shell is a failure.
3. **Console** — new first-party errors since baseline (known third-party noise listed separately).
4. **Network** — failed API calls, 5xx responses, unexpected new third-party requests.
5. **Static assets** — JS/CSS/images/fonts return success with expected content types; a HTML error page served as `.js` is a classic silent break.
6. **API health** — critical endpoints within their latency/error budget.
7. **SSE/streaming** — event-stream endpoints connect and deliver an initial event or heartbeat within the expected window; record heartbeat latency.
8. **Performance** — LCP/CLS/INP versus baseline, same measurement profile each pass.

Read-only by default: health checks must not mutate production data. Use dedicated health endpoints or safe GETs; never probe with real user credentials.

## Thresholds (tune per product, then keep them stable)

**Critical — alert immediately:** non-200 on primary pages; API 5xx; asset 4xx/5xx or wrong content type; SSE fails to connect or drops before first heartbeat; LCP > 4s; a burst of new console errors (>5 distinct first-party).

**Warning — flag in report:** LCP up >500ms vs baseline; CLS > 0.1; response time >2× baseline; SSE heartbeat latency >2× baseline; new console warnings.

**Info — log only:** minor variance; new third-party requests (worth a human glance — supply-chain changes hide here).

Baselines come from the last known-good deploy, measured the same way. Without a baseline, report absolute values and label regression judgement as unavailable rather than inventing deltas.

## Escalation

On a critical threshold: notify through the channel the team actually watches (chat webhook, paging tool, desktop notification for local watches), include URL, failing check, baseline vs observed, and first-seen time, and keep checking — a single failed pass may be a blip; two consecutive is a pattern. Recommend rollback when a critical failure persists and correlates with the deploy; the decision and execution stay with the release owner and their runbook.

## Report shape

```markdown
## Canary — <host> — <time, deploy/build id>
Status: HEALTHY | DEGRADED | REGRESSED
| Check | Observed | Baseline | Delta |
| HTTP / console / LCP / CLS / API / assets / SSE | … | … | … |
New issues since baseline: …
Action: none | investigate <x> | recommend rollback (reason)
Watch window: passes n, next check / ended at …
```

## Verification gate

- [ ] Baseline identified (or its absence stated)
- [ ] Every check measured, none assumed from CI status
- [ ] Criticals alerted with evidence; blips distinguished from patterns
- [ ] Watch has an end condition; final status reported even if healthy

## Pitfalls

Checking only the homepage status code; no baseline, so "slow" is unfalsifiable; alerting on third-party noise until alerts get ignored; mutating probes; watching forever with no verdict; declaring clean while assets or streams are broken.
