# kubectl debugging playbook

## First five minutes
```bash
kubectl get pods -n <ns> -o wide            # status, restarts, node, age
kubectl describe pod <pod> -n <ns>          # events at the bottom: read them
kubectl logs <pod> -n <ns> --tail=200       # current container
kubectl logs <pod> -n <ns> --previous       # crashed container (CrashLoop)
kubectl get events -n <ns> --sort-by=.lastTimestamp | tail -30
kubectl top pods -n <ns>                    # needs metrics-server
kubectl exec -it <pod> -n <ns> -- sh        # only if image has a shell
kubectl port-forward svc/<svc> 8080:80 -n <ns>
kubectl rollout status deployment/<name> -n <ns>
kubectl rollout history deployment/<name> -n <ns>
kubectl rollout undo deployment/<name> -n <ns>   # rollback
kubectl scale deployment/<name> --replicas=5 -n <ns>
kubectl apply --dry-run=server -f manifests/     # validate before applying
kubectl diff -f manifests/                       # what would change
```

## Diagnosing the classics
- **CrashLoopBackOff**: container starts and exits. `--previous` logs +
  exit code in `describe` (137 = SIGKILL/OOM or liveness kill, 143 SIGTERM,
  1 app error, 127 command not found). Check probe config killing a slow
  starter, missing env/secret keys, read-only FS writes, wrong entrypoint.
- **ImagePullBackOff / ErrImagePull**: wrong tag, private registry without
  `imagePullSecrets`, registry rate limit/outage, architecture mismatch.
  `describe` shows the exact pull error.
- **Pending**: unschedulable — insufficient CPU/memory on nodes, nodeSelector/
  affinity no node satisfies, taint without toleration, PVC unbound, quota
  exhausted. `describe` scheduler events name the reason per node.
- **OOMKilled**: memory limit below working set, or a leak. Raise limit to
  measured peak + headroom, check JVM heap vs container limit, profile
  before blindly doubling. Repeated OOM at same uptime = leak pattern.
- **Running but no traffic**: readiness failing (endpoints empty —
  `kubectl get endpoints`), selector/label mismatch, NetworkPolicy denying,
  wrong targetPort. Check endpoints before blaming the app.
- **Terminating forever**: finalizers, stuck volume detach, PDB blocking
  voluntary eviction, node unreachable.

## Pods replaced with zero restarts (churn)
A young pod with `RESTARTS 0` may be a fresh replica or a *replacement*.
Compare Pod UID and `creationTimestamp` across observations: a changed UID
proves replacement; restart count alone proves nothing.
| Signal | Likely cause | Confirm with |
|---|---|---|
| New ReplicaSet, only template change is `kubectl.kubernetes.io/restartedAt` | `kubectl rollout restart` | audit log: Deployment patch, who sent it |
| Same ReplicaSet, same nodes | API eviction (descheduler, `kubectl drain`) | audit log: `pods/eviction` create |
| Same ReplicaSet, node added/removed | node reclaim/replacement (spot, autoscaler, upgrade) | `kubectl get nodes` ages, cloud logs |

Audit-log hunting: evictions appear as `objectRef.subresource=eviction`,
`verb=create`; on GKE, query Cloud Logging for those fields; a descheduler
CronJob's own logs name the plugin behind each eviction.
Classic self-inflicted churn: a descheduler enforcing
`RemovePodsViolatingTopologySpreadConstraint` with both `DoNotSchedule`
**and** `ScheduleAnyway` constraints, replicas close to node count, nodes
near-full on requests — every run evicts a pod, the replacement lands on a
busy node, the next run evicts it again, all day. Fix: let the descheduler
enforce only `DoNotSchedule` (its default), or raise `maxSkew` / keep spare
capacity so the spread is actually satisfiable. General rule: never
automate eviction toward a state the scheduler cannot reach.

## Extra verification drills
- Drain a node in staging: PDB respected? pods reschedule within capacity?
- Kill a pod during load: readiness removes it before SIGTERM completes?
- Roll a bad image: rollout stalls safely at `maxUnavailable: 0`, rollback
  is one command, alerts fire on unavailable replicas.
- Rotate a secret: pods pick it up only after roll; old value revoked after.
- HPA load test: scale-up latency vs traffic ramp; downstream (DB) headroom
  at `maxReplicas` verified, not assumed.

Related: docker-patterns (images), deployment-patterns (CI/CD, rollback),
security-review (hardening), GitOps with ArgoCD/Flux for manifest delivery.
