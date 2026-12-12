# Deployment patterns — deep reference

Companion to SKILL.md: strategy selection, Docker recipes (Node/Go/Python),
CI/CD pipeline anatomy, health checks and probes, environment configuration,
rollback, and the production-readiness checklist with verification.

## Strategy selection by blast radius

| Strategy | Mechanism | Pros | Cons | Use when |
|---|---|---|---|---|
| Rolling (default) | replace instances gradually; old+new coexist | no extra infra, no downtime | two versions live → changes must be backward-compatible | standard deploys, compatible changes |
| Blue-green | two full environments, switch traffic | instant rollback (switch back), clean cutover, test green before traffic | double infra cost, DB/schema coordination | risky releases, instant-rollback requirement |
| Canary | small % traffic to new version, ramp on metrics | real-traffic validation, tiny blast radius | needs traffic splitting + good metrics/alerts | high-traffic services, risky changes, feature-flag rollouts |

Canary discipline: define promotion criteria *before* starting (error rate,
p95 latency, business metric vs baseline for N minutes), automate rollback
on breach, ramp in steps (1% → 10% → 50% → 100%) with bake time each.
Blue-green: verify green with smoke tests/synthetic traffic before switch;
keep blue warm until the rollback window closes; schema changes must work
for both colours. Rolling: readiness probes gate traffic to new instances;
`maxUnavailable`/`maxSurge` tuned so capacity never drops below safe level;
termination grace period lets in-flight requests drain (SIGTERM handling in
app: stop accepting, finish current, then exit).

Feature flags decouple deploy from release in all three: ship dark, enable
per cohort, kill-switch without redeploy. Flags need owners and expiry —
stale flags are untested code paths.

Database changes follow expand/contract: add new schema (compatible) →
deploy code using both → backfill → deploy code using new only → drop old.
Destructive migration in the same deploy as code that needs it makes
rollback impossible.

## Docker recipes

Principles for every stack: specific version tags (`node:22-alpine`, never
`latest`), multi-stage builds, non-root user, dependency manifests copied
before source (layer caching), `.dockerignore` (node_modules, .git, tests,
local env files), HEALTHCHECK, resource limits in compose/K8s, no secrets in
image layers (build args and env in history count as leaked).

Node (install → build → slim runtime):
```dockerfile
FROM node:22-alpine AS deps
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
FROM node:22-alpine AS build
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY . .
RUN npm run build && npm prune --omit=dev
FROM node:22-alpine
WORKDIR /app
ENV NODE_ENV=production
COPY --from=build /app/node_modules ./node_modules
COPY --from=build /app/dist ./dist
USER node
HEALTHCHECK CMD wget -qO- http://127.0.0.1:3000/health || exit 1
CMD ["node", "dist/server.js"]
```

Go (static binary into scratch/distroless): build with
`CGO_ENABLED=0 go build -trimpath -ldflags="-s -w"`, copy binary + CA certs,
run as numeric non-root uid. Python/Django: slim base, venv in builder stage
copied to runtime, `collectstatic` at build, gunicorn/uvicorn entrypoint,
no dev dependencies in the production image. Reproducibility: pin base by
digest for release images; record image digest as the deployable identity
(tags are mutable, digests are not). Scan images (Trivy/Grype) in CI and
rebuild on base-image CVEs even without app changes.

Anti-patterns: running as root, `:latest`, one giant COPY of the repo
(cache-busting + secret leakage), dev dependencies in prod, secrets via
`ARG`/`ENV`, shell-form CMD that swallows SIGTERM (use exec form).

## CI/CD pipeline anatomy

Stages, cheapest/fastest first, fail fast:
1. Lint + typecheck.
2. Unit tests with coverage.
3. Build artifact/image once; tag with commit SHA; push to registry.
4. Integration/E2E against the built artifact.
5. Security scans (dependencies, image, secrets).
6. Deploy to staging automatically; smoke tests.
7. Production deploy (approval gate per risk), canary/blue-green/rolling.
8. Post-deploy verification: health, error rate, key journeys; auto-rollback
   triggers armed.

GitHub Actions shape: `actions/checkout@v4`, `actions/setup-node@v4` with
cache, `npm ci`, lint/typecheck/test, `actions/upload-artifact@v4` for
reports; build job with `docker/setup-buildx-action@v3`,
`docker/login-action@v3`, `docker/build-push-action@v5` pushing
`ghcr.io/<repo>:<sha>`; deploy step platform-specific
(`kubectl set image deployment/app app=ghcr.io/<repo>:<sha>`,
`vercel --prod`, `railway up`). Build once, promote the same digest through
environments — rebuilding per environment tests a different artifact than
you ship. Secrets from the CI secret store, OIDC federation to cloud over
long-lived keys; least-privilege `permissions:` per job. Cache dependencies,
not build outputs that must be fresh. Concurrency groups prevent two
production deploys racing.

## Health checks and probes

Endpoint semantics: `/health/live` = process alive (no downstream deps —
failure means restart), `/health/ready` = can serve traffic (DB/cache
reachable, migrations applied — failure means remove from rotation, not
restart). Return meaningful status + component detail (without leaking
internals publicly). Kubernetes probes: `livenessProbe` (generous threshold,
avoid restart loops), `readinessProbe` (tight, gates traffic),
`startupProbe` for slow-booting apps so liveness does not kill them early.
Probe timeouts/periods tuned to real boot/shutdown behaviour; a readiness
probe that checks a flaky dependency without caching can cascade an outage.

## Environment configuration (twelve-factor)

All config via environment variables, never in code; strict separation of
config from code so the same artifact runs everywhere. Validate at startup
with a schema (required vars present, types/ranges sane) and fail fast with
a named missing variable — not at first request. Document every variable
(name, purpose, example, required?) in README/.env.example with fake values.
Environment-specific behaviour via explicit env name checks sparingly;
prefer capability flags. Secrets injected by the platform/secret manager,
rotated, never committed, never baked into images, masked in logs.

## Rollback, rehearsed

Instant paths: Kubernetes/Docker — point to previous image digest
(`kubectl rollout undo` or set image to prior SHA); Vercel — promote previous
deployment; Railway — redeploy previous commit; database — reverse migration
only if designed reversible (expand/contract usually makes code rollback
sufficient). Checklist: previous artifact available and tagged; migrations
backward-compatible; feature flags can disable the feature without deploy;
alerts on error-rate spikes wired to the deploy; rollback *tested in
staging* before production release — an untested rollback is a hypothesis.
Decide rollback triggers in advance (error budget burn, p95 breach, failed
smoke) and who can call it; minutes matter more than blame.

## Production readiness checklist

Application: tests pass (unit/integration/E2E); no hardcoded secrets;
error handling covers edge cases; structured JSON logging without PII;
meaningful health endpoint; graceful shutdown.
Infrastructure: reproducible pinned image; env vars documented + validated;
CPU/memory requests+limits; horizontal scaling bounds; TLS everywhere;
backups + restore tested.
Monitoring: metrics (rate/latency/errors), alerts on error-rate threshold,
log aggregation searchable, uptime check on health endpoint, dashboards for
the deploy window, tracing with correlation ids.
Security: dependency CVE scan; CORS allow-list; rate limiting on public
endpoints; authN/authZ verified; headers (CSP, HSTS, X-Frame-Options);
least-privilege runtime identity.
Operations: rollback plan documented + tested; migration tested against
production-sized data; runbooks for common failures; on-call rotation and
escalation path; deploy freeze/communication norms agreed.

## Verification gate

- Staging deploy of the exact digest + smoke suite green.
- Canary/rolling metrics watched for the bake period; promotion criteria met.
- Rollback executed once in staging this quarter (timed).
- Alerts fire on a synthetic error (test the pager path).
- Config validation rejects a deliberately broken env in staging.
