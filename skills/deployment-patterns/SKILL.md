---
name: deployment-patterns
description: Choose and implement a deployment strategy — rolling, blue-green, or canary — with CI/CD pipeline stages, health checks, config management, and a rehearsed rollback. Use when setting up CI/CD, containerising an app for release, or checking production readiness.
---

# Deployment Patterns

A deployment system is judged on its worst day: the bad release at peak traffic. Design for detection and reversal first, speed second.

## Pick a strategy by blast radius

- **Rolling** — replace instances gradually. Default for stateless services behind a load balancer. Requires backward-compatible changes (old and new versions serve side by side) and readiness gates so traffic only hits warmed instances.
- **Blue-green** — two full environments, switch traffic at the router. Instant rollback, double infrastructure cost, and the database is the hard part: both colours share it, so schema must suit both (see expand-and-contract migrations).
- **Canary** — small traffic slice to the new version, compare error rate/latency against baseline, ramp in steps. Best when you have real metrics and automated abort; theatre if nobody watches the dashboard.

Whichever you choose: deploy ≠ release. Feature flags decouple shipping code from exposing behaviour, which shrinks most rollbacks to a flag flip.

## Pipeline stages (fail fast, cheapest first)

1. Lint/format/typecheck and unit tests.
2. Build the artifact **once** (image/binary), tag with the commit SHA, promote that exact artifact through environments — never rebuild per environment.
3. Integration/contract tests against ephemeral dependencies.
4. Security/dependency scan; fail on known-critical, warn otherwise (a pipeline that always fails gets bypassed).
5. Deploy to staging, run smoke tests + migrations dry-run.
6. Production deploy with the chosen strategy, health-gated.
7. Post-deploy verification: synthetic checks, error-budget burn alert, automatic rollback trigger if defined thresholds breach.

## Health checks that mean something

- **Liveness**: process is up; failure = restart. Keep it dependency-free or a database blip restarts every instance at once.
- **Readiness**: can serve traffic now; check critical dependencies with short timeouts. Failure = remove from rotation, don't restart.
- **Startup**: slow-booting apps get time before liveness judges them.

A `/health` that returns 200 unconditionally is decoration. Equally, readiness that checks *everything* makes one sick dependency empty the whole fleet.

## Configuration

Twelve-factor discipline: config from environment, validated at startup with a clear error naming the missing/invalid variable (fail at boot, not at first request). Secrets from a secret manager, injected at runtime, never baked into images or committed. Same artifact + different env = different environment; if staging needs a different build, staging proves nothing.

## Rollback, rehearsed

- Previous artifact retained and one command/action away (repoint service, promote previous deployment, flip flag).
- Database changes backward compatible for at least one version, or rollback is fiction.
- Rollback decision criteria written before the deploy: which metric, what threshold, who can call it.
- Practice it in staging; an untested rollback path is a hypothesis.

## Production readiness checklist

- [ ] Resource limits/requests set; autoscaling signals chosen
- [ ] Logs structured, shipped, searchable; traces/metrics with alerts on symptoms (error rate, latency), not just causes (CPU)
- [ ] Graceful shutdown: stop taking traffic, drain in-flight, then exit
- [ ] Backups taken and restore tested; migration plan compatible with rollback
- [ ] TLS, security headers, dependency scan clean or accepted
- [ ] Runbook: deploy, rollback, scale, and "who to wake" in one place
- [ ] Cost visibility: what this service spends at idle and at peak

## Pitfalls

Rebuilding per environment · `:latest` tags in prod · health checks that lie in either direction · canary without automated comparison · migrations that break the previous version · deploying on Friday with no rollback owner (the day matters less than the owner).

## Deep reference

Read [`references/deep-patterns.md`](references/deep-patterns.md) for the full detail: decision tables, worked examples, edge cases, pitfalls, and verification steps beyond this summary.
