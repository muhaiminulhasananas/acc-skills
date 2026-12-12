# Manifest patterns (own examples)

## Deployment with probes, resources, security context
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: orders-api
  labels: {app: orders-api, version: "1.4.2", environment: prod}
spec:
  replicas: 3
  strategy:
    type: RollingUpdate
    rollingUpdate: {maxUnavailable: 0, maxSurge: 1}
  selector: {matchLabels: {app: orders-api}}
  template:
    metadata:
      labels: {app: orders-api, version: "1.4.2", environment: prod}
      annotations: {checksum/config: "REPLACE_WITH_HASH"}  # roll on config change
    spec:
      serviceAccountName: orders-api
      automountServiceAccountToken: false
      terminationGracePeriodSeconds: 45
      topologySpreadConstraints:
        - maxSkew: 1
          topologyKey: topology.kubernetes.io/zone
          whenUnsatisfiable: ScheduleAnyway
          labelSelector: {matchLabels: {app: orders-api}}
      containers:
        - name: api
          image: registry.example.com/orders-api:1.4.2   # or @sha256:...
          ports: [{containerPort: 8080}]
          envFrom: [{configMapRef: {name: orders-config}}]
          env:
            - name: DB_PASSWORD
              valueFrom: {secretKeyRef: {name: orders-secrets, key: db-password}}
          resources:
            requests: {cpu: 200m, memory: 256Mi}
            limits: {cpu: 800m, memory: 512Mi}
          startupProbe:
            httpGet: {path: /healthz, port: 8080}
            periodSeconds: 5
            failureThreshold: 24        # up to ~120s to boot
          livenessProbe:
            httpGet: {path: /healthz, port: 8080}
            periodSeconds: 10
            failureThreshold: 3
          readinessProbe:
            httpGet: {path: /readyz, port: 8080}
            periodSeconds: 5
            failureThreshold: 2
          securityContext:
            runAsNonRoot: true
            runAsUser: 10001
            allowPrivilegeEscalation: false
            readOnlyRootFilesystem: true
            capabilities: {drop: [ALL]}
          volumeMounts: [{name: tmp, mountPath: /tmp}]
      volumes: [{name: tmp, emptyDir: {}}]
```
Slow starter arithmetic: if boot p99 is 75s, `5s × 24 = 120s` budget is
safe; `initialDelaySeconds: 90` on liveness would also "work" but then a
hang at minute 10 takes 90s+ to detect, forever.

## Service + Ingress with TLS
```yaml
apiVersion: v1
kind: Service
metadata: {name: orders-api}
spec:
  type: ClusterIP
  selector: {app: orders-api}
  ports: [{port: 80, targetPort: 8080}]
---
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: orders-api
  annotations:
    cert-manager.io/cluster-issuer: letsencrypt-prod
spec:
  ingressClassName: nginx
  tls: [{hosts: [orders.example.com], secretName: orders-tls}]
  rules:
    - host: orders.example.com
      http:
        paths:
          - path: /
            pathType: Prefix
            backend: {service: {name: orders-api, port: {number: 80}}}
```

## ConfigMap as file, Secret handling
```yaml
apiVersion: v1
kind: ConfigMap
metadata: {name: orders-config}
data:
  LOG_LEVEL: info
  FEATURE_FLAGS: "new-checkout=false"
  app.yaml: |
    cache: {ttlSeconds: 300}
# mount: volumes: [{name: cfg, configMap: {name: orders-config}}]
#        volumeMounts: [{name: cfg, mountPath: /etc/orders, readOnly: true}]
```
Bootstrap a Secret once, then move it to Sealed Secrets/ESO:
`kubectl create secret generic orders-secrets --from-literal=db-password=...`
Remember: the value in YAML is base64, trivially reversible — treat the
manifest as sensitive and keep it out of Git.

## RBAC: the two patterns
Pattern A (no API access): ServiceAccount with
`automountServiceAccountToken: false`, referenced by the Deployment. Done.
Pattern B (API access, e.g. watching ConfigMaps):
```yaml
apiVersion: v1
kind: ServiceAccount
metadata: {name: config-watcher}
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata: {name: config-watcher}
rules:
  - apiGroups: [""]
    resources: [configmaps]
    verbs: [get, list, watch]     # exactly what the code calls
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata: {name: config-watcher}
roleRef: {apiGroup: rbac.authorization.k8s.io, kind: Role, name: config-watcher}
subjects: [{kind: ServiceAccount, name: config-watcher}]
```
Verify with `kubectl auth can-i --as=system:serviceaccount:<ns>:config-watcher list configmaps`
and negative checks (`delete secrets` must be *no*).

## HPA, PDB, quota
```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata: {name: orders-api}
spec:
  scaleTargetRef: {apiVersion: apps/v1, kind: Deployment, name: orders-api}
  minReplicas: 3
  maxReplicas: 12
  metrics:
    - type: Resource
      resource: {name: cpu, target: {type: Utilization, averageUtilization: 65}}
  behavior:
    scaleDown: {stabilizationWindowSeconds: 300}
---
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata: {name: orders-api}
spec:
  maxUnavailable: 1
  selector: {matchLabels: {app: orders-api}}
---
apiVersion: v1
kind: ResourceQuota
metadata: {name: team-quota}
spec:
  hard: {requests.cpu: "8", requests.memory: 16Gi, pods: "60"}
```

## Job and CronJob
```yaml
apiVersion: batch/v1
kind: Job
metadata: {name: db-migrate-2026-12}
spec:
  backoffLimit: 2
  activeDeadlineSeconds: 900
  ttlSecondsAfterFinished: 86400
  template:
    spec:
      restartPolicy: Never
      containers:
        - name: migrate
          image: registry.example.com/orders-api:1.4.2
          command: ["./migrate", "up"]
---
apiVersion: batch/v1
kind: CronJob
metadata: {name: nightly-reconcile}
spec:
  schedule: "17 2 * * *"          # mind cluster timezone (usually UTC)
  concurrencyPolicy: Forbid
  startingDeadlineSeconds: 600
  successfulJobsHistoryLimit: 3
  failedJobsHistoryLimit: 3
  jobTemplate:
    spec:
      backoffLimit: 1
      template:
        spec:
          restartPolicy: Never
          containers:
            - name: reconcile
              image: registry.example.com/orders-api:1.4.2
              command: ["./reconcile"]
```

## Decision table: probe endpoint design
| Check | Liveness | Readiness | Startup |
|---|---|---|---|
| Process event loop responsive | yes | yes | yes |
| DB reachable | **no** | yes | maybe |
| Cache warmed | no | yes | yes |
| Downstream API healthy | no | usually no (cascade risk) | no |
| Migration complete | no | yes | yes |
