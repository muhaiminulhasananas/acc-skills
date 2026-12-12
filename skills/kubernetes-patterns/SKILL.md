---
name: kubernetes-patterns
description: Production Kubernetes patterns — workloads, probes, resources, RBAC, ConfigMaps/Secrets, autoscaling, disruption budgets, jobs, and kubectl debugging. Use when writing or reviewing manifests or diagnosing evictions, probe failures, and rollout problems.
---

# Kubernetes Patterns

Manifests are production code: review them for failure behaviour, not just
happy-path shape. Use when writing/reviewing Deployments, Services, Ingress,
Jobs, RBAC, probes, resources, autoscaling, secrets, or debugging
CrashLoopBackOff, OOMKilled, Pending, ImagePullBackOff, and pod churn.
Full YAML patterns and the kubectl playbook:
[references/manifests.md](references/manifests.md),
[references/debugging.md](references/debugging.md).

## Production Deployment baseline
Every production Deployment should state, explicitly:
- `replicas` ≥2 for anything user-facing; `strategy: RollingUpdate` with
  `maxUnavailable: 0` and a bounded `maxSurge` (e.g. 25% or 1).
- Immutable image reference: semver or digest/SHA tag, never `:latest`
  (non-deterministic rollouts and rollbacks).
- Labels `app`, `version`, `environment` on pod template and selectors that
  match them exactly (selector mismatch = Deployment that never finds pods).
- All three probes (below), resource requests **and** limits on every
  container including sidecars, and a dedicated ServiceAccount.
- Pod/container `securityContext`: `runAsNonRoot: true`, explicit `runAsUser`,
  `allowPrivilegeEscalation: false`, `readOnlyRootFilesystem: true` with
  `emptyDir` mounts for genuinely writable paths, `capabilities.drop: [ALL]`
  (add back only what is proven necessary), seccomp `RuntimeDefault`.
- `terminationGracePeriodSeconds` long enough to drain (and app handling
  SIGTERM), `preStop` hook or endpoint-removal delay where load balancers
  lag, topology spread / pod anti-affinity so replicas do not share a node
  or zone fate, and `priorityClassName` only where preemption is intended.
- Config via ConfigMap/Secret references, not baked into the image.

## Probes: startup, liveness, readiness
| Probe | On failure | Purpose |
|---|---|---|
| `startupProbe` | container killed/restarted | slow starters (JVM, large Python imports, migrations-on-boot) |
| `livenessProbe` | container restarted | deadlock/hung process only |
| `readinessProbe` | removed from Service endpoints | temporary unavailability (DB reconnect, warming) |

Rules that prevent self-inflicted outages:
- Budget startup as `failureThreshold × periodSeconds` ≥ worst realistic
  boot time; do **not** fake it with a huge `initialDelaySeconds` on
  liveness — that delays real hang detection for the pod's whole life.
- Liveness must be cheap and dependency-free: if liveness checks the
  database, a DB outage restarts every pod simultaneously. Dependency
  health belongs in readiness.
- Readiness failing should be survivable and common; liveness failing
  should be rare and mean "this process cannot recover".
- Separate endpoints (`/healthz` vs `/readyz`) or at least separate
  semantics; TCP probes only when HTTP is impossible; exec probes are the
  most expensive and brittle — avoid in hot paths.
- Tune `timeoutSeconds` above p99 handler latency under load, or probes
  themselves become the outage during CPU contention.

## Services and Ingress
- `ClusterIP` (default): internal only. `NodePort`: rarely right in prod.
  `LoadBalancer`: cloud external traffic, one LB per Service (cost).
  `ExternalName`: DNS alias, no proxying. Headless (`clusterIP: None`):
  StatefulSet peer discovery, direct pod DNS.
- Ingress: TLS via cert-manager annotations/Issuer, host + path routing,
  and controller-specific annotations treated as code (timeouts, body size,
  rate limits) — they are not portable between controllers; document which
  controller each annotation targets. Prefer Gateway API where the platform
  has standardised on it; do not mix both for one hostname casually.
- Session affinity, `externalTrafficPolicy: Local` (preserves client IP,
  risks uneven load) are deliberate choices, not defaults to copy blindly.

## ConfigMaps and Secrets
- ConfigMap: non-sensitive config as env (`envFrom`, `env.valueFrom`) or
  mounted files. File mounts update in place (eventually); env vars do not —
  changing env-sourced config requires pod restart, so rollouts must be
  triggered (checksum annotation) or config changes silently do nothing.
- Secrets are base64-encoded, **not encrypted**, unless etcd encryption at
  rest is configured. Real handling: Sealed Secrets, External Secrets
  Operator syncing from Vault/cloud KMS, or SOPS in Git. Never plaintext
  secrets in ConfigMaps, never secrets committed to Git, rotate by updating
  the source and rolling pods. `kubectl create secret generic --from-literal`
  is a bootstrap step, not a storage strategy.
- Least exposure: mount only the keys a container needs (`items:`), prefer
  files over env for secrets (env leaks via `/proc`, crash dumps, child
  processes), set restrictive `defaultMode` (e.g. `0400`).

## Resources: requests schedule, limits contain
Requests drive scheduling and HPA maths; limits cap usage. No requests =
unpredictable placement and eviction priority. Limits without requests =
requests silently default to limits and over-reserve the node.
| Workload | CPU request | Memory request | Guidance |
|---|---|---|---|
| Web API | 100–250m | 128–256Mi | limits ~2–4× requests |
| Worker/consumer | 250–500m | 256–512Mi | memory limit = request for predictability |
| JVM | 500m–1 | 512Mi–2Gi | headroom above `-Xmx` for metaspace/native |
| Sidecar | 10–50m | 32–64Mi | keep minimal, still explicit |

CPU limit throttling vs memory limit OOMKill are different failure modes:
CPU is compressible (throttled), memory is not (killed). Many teams set
memory limit=request and omit CPU limits to avoid throttling — decide
deliberately per platform policy, and measure with `kubectl top` / VPA
recommendations rather than guessing. QoS classes follow from what you set:
Guaranteed (requests=limits, all containers), Burstable, BestEffort
(evicted first).

## RBAC and ServiceAccounts (least privilege)
- **App does not call the Kubernetes API (most apps)**: dedicated
  ServiceAccount with `automountServiceAccountToken: false` (also settable
  on the pod spec). No Role, no binding, no token to steal.
- **App does call the API** (operator, controller, config watcher): token
  enabled for that SA only; namespace-scoped `Role` granting named verbs on
  named resources (never `*` verbs/resources, never `cluster-admin`);
  `RoleBinding` to the SA; reference the SA in the Deployment. `ClusterRole`
  only for genuinely cluster-scoped resources, with the same verb discipline.
- Never run workloads as the `default` SA; never bind cluster-admin to an
  application identity "temporarily".

## HPA and PodDisruptionBudget
- HPA requires `resources.requests` on all containers: utilisation is
  `current / request`. Set `minReplicas` ≥2, `maxReplicas` bounded by
  downstream capacity (DB connections!), target CPU ~60–70% or memory/custom
  metrics (queue depth, RPS) where CPU is a poor proxy. Configure scale-down
  stabilisation to avoid flapping; remember HPA cannot scale past node
  capacity — cluster autoscaler is the other half.
- PDB protects voluntary disruptions (drains, upgrades): `minAvailable: 1`
  or `maxUnavailable: 1` for replicated services. `minAvailable: 0` defeats
  the purpose. A PDB that can never be satisfied blocks node drains forever —
  with 2 replicas and `minAvailable: 2`, maintenance deadlocks; alert on
  stuck drains instead of discovering them during an upgrade.
- HPA + PDB + `maxUnavailable: 0` rollouts compose; test the combination,
  not each in isolation.

## Namespaces and multi-tenancy
Namespace per app/team/environment with `ResourceQuota` (CPU/memory/pod
counts) and `LimitRange` defaults so a tenant cannot starve the cluster,
NetworkPolicies default-deny with explicit allows, and RBAC scoped to the
namespace. Quotas without LimitRange let one pod request the whole quota.

## Jobs and CronJobs
- Job: `restartPolicy: Never` or `OnFailure` (**never `Always`** — infinite
  restart loop), `backoffLimit`, `activeDeadlineSeconds`,
  `ttlSecondsAfterFinished` for cleanup, `completions`/`parallelism` for
  batch shapes. Migrations as Jobs must be idempotent and ordered relative
  to the Deployment rollout.
- CronJob: schedule in UTC awareness, `concurrencyPolicy: Forbid` for
  non-overlapping work, `startingDeadlineSeconds`, history limits, and a
  job that tolerates being run twice or not at all (missed schedules happen).

## Anti-patterns (reject in review)
`:latest` tags; root containers; missing requests/limits; plaintext secrets
in ConfigMaps/Git; cluster-admin app SAs; `minAvailable: 0` PDBs;
`restartPolicy: Always` in Jobs; liveness probes checking dependencies;
single replica + PDB theatre; descheduler enforcing a soft topology spread
the scheduler cannot satisfy (see churn, debugging reference).

## Checklists
**Security**: non-root + explicit UID; read-only root FS; no privilege
escalation; drop ALL capabilities; dedicated SA, token automount off unless
needed; Role not ClusterRole by default; secrets via Sealed Secrets/ESO;
NetworkPolicy present.
**Reliability**: three probes; requests+limits everywhere; ≥2 replicas;
PDB for critical services; RollingUpdate `maxUnavailable: 0`; HPA for
variable load; spread across nodes/zones.
**Observability**: distinct health/readiness endpoints; structured JSON logs
without PII/secrets; `app/version/environment` labels; metrics endpoint and
alerts on restart rate, OOMKills, HPA saturation, PDB-blocked drains.

## Verification gate
- [ ] `kubectl apply --dry-run=server -f` (or kustomize/helm lint+template) clean
- [ ] Rollout watched: `kubectl rollout status`, old ReplicaSet drains
- [ ] Probes pass under load, not just at idle; resources match measured use
- [ ] Failure drill reasoned: node drain, pod kill, dependency outage
