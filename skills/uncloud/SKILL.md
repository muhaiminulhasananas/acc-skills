---
name: uncloud
description: "Operate an Uncloud cluster with the uc CLI: add machines, deploy Compose services, publish HTTP/HTTPS via Caddy or raw TCP/UDP ports, route to non-cluster devices, scale services, and manage volumes, images, DNS, and logs. Use for self-hosting on Uncloud's Docker + WireGuard mesh."
---

# Uncloud Operations

Uncloud turns a handful of machines into a small self-hosted platform: Docker containers, a WireGuard mesh between machines, and Caddy as the ingress reverse proxy. The `uc` CLI is the control surface; Compose files describe services, with `x-` extension fields for Uncloud-specific concerns.

## Mental model

- **Machines** are cluster members joined over WireGuard; each runs containers and can host services.
- **Services** are Compose services deployed with `uc deploy`; Uncloud schedules replicas across machines.
- **Ingress:** HTTP/HTTPS traffic goes through Caddy (automatic TLS for published domains); TCP/UDP ports are host-bound and bypass Caddy.
- **Internal DNS:** services reach each other by service name over the mesh, regardless of which machine hosts them.

Confirm which cluster/context you're operating on before mutating anything (`uc` context/DNS commands) — deploying to the wrong cluster is the self-hosting equivalent of applying to prod.

## Machines

```bash
uc machine add <host>     # bootstrap/join a machine (SSH access required)
uc machine ls             # members, status, roles
uc machine rm <name>      # remove — check what runs there first
```

Before removing a machine, list services/volumes placed on it and migrate or accept the loss explicitly. A machine that is offline but still a member affects scheduling; distinguish "down" from "removed."

## Deploying services

Services are defined in `compose.yaml` and deployed with `uc deploy`. Uncloud extensions live alongside standard Compose keys:

```yaml
services:
  web:
    image: ghcr.io/example/web:1.4.2
    x-ports:
      - "app.example.com:80/https"   # publish via Caddy with TLS
    x-machines:
      - "tag=ssd"                    # placement constraint (example shape)
  worker:
    image: ghcr.io/example/worker:1.4.2
    # no x-ports: reachable internally by service name only
```

- `x-ports` publishes ports with domains for HTTP/HTTPS through Caddy; raw TCP/UDP publishing binds on the host and skips the proxy — use it for databases, game servers, DNS, anything non-HTTP, and remember it also skips Caddy's TLS and access control.
- `x-caddy` attaches custom Caddy configuration to a service (headers, rewrites, auth) when the defaults aren't enough.
- `x-machines` constrains placement (specific machines or tags) — required for services bound to local volumes or hardware.
- Image tags can use templates so deploys pick up the intended build; pin versions for anything you can't afford to have change under you. `latest` plus a redeploy is an unplanned upgrade.

Deploy, then verify: service status, replica placement, and logs (`uc` service/log commands) — a successful `uc deploy` means the spec was accepted, not that containers are healthy.

## Routing to non-cluster devices

A printer, NAS, or home server that isn't a cluster member can still get a domain: add a static proxy route in Caddy pointing at the device's LAN address. The cluster machine running Caddy must actually be able to reach that address — check from the machine, not from your laptop. Document these routes; they're invisible in Compose files and otherwise get forgotten until they break.

## Scaling and global services

Scale replicas up/down per service; stateless services scale freely, volume-bound services effectively don't. Global services run one replica per machine — right for agents, log shippers, and node-local proxies, wrong for anything with shared state. After scaling, confirm replicas landed on distinct machines if that's what you intended.

## Volumes and images

Volumes are machine-local unless your setup says otherwise: a service with a volume is pinned to that machine, and machine loss is data loss without backups. List volumes before machine maintenance. Prune old images deliberately — disk pressure on a small machine takes services down; check image/volume usage when a machine misbehaves.

## Common workflows

- **New app:** write compose file → `uc deploy` → check status/logs → curl the published domain → confirm TLS issued.
- **Update:** bump the pinned image tag → deploy → watch logs → keep the old tag noted for rollback (redeploy with previous tag).
- **Debug unreachable service:** is it running? right machine? port published as HTTP vs TCP correctly? DNS resolving to the cluster? Caddy route present? Test internal name from another service to separate ingress problems from app problems.

## Verification gate

- `uc machine ls` / service list shows expected members, replicas, placement.
- Published domains answer over HTTPS with valid certs; raw ports answer on the intended host only.
- Logs show clean startup, no restart loop.
- Rollback path (previous image tag) known before you need it.

## Pitfalls

- Publishing a database port as raw TCP to the internet because it was the quick way to connect from home. Use the mesh/VPN or an SSH tunnel instead.
- Forgetting that `x-ports` HTTPS needs DNS pointing at the cluster before Caddy can issue certificates.
- Stateful service rescheduled to a machine without its volume, starting empty and looking "up."
- Operating on the wrong context/cluster. Check first, every time.

## Deep reference

### CLI map (verify against installed `uc` version)

```bash
uc machine add|ls|rm|update     # cluster membership
uc deploy [-f compose.yaml]     # deploy/update services from Compose
uc service ls|ps|logs|inspect   # service state and logs (names vary by version)
uc image ls|prune               # images on machines
uc volume ls|inspect|rm         # volumes
uc caddy ...                    # ingress config inspection/reload where exposed
uc dns / uc context             # cluster DNS and context selection
uc scale <service>=<n>          # replica count (or via compose deploy.replicas)
```

Run `uc --help` / `uc <cmd> --help` on the actual install before scripting against flags; Uncloud is young and CLI surfaces move. Record the `uc` version in runbooks.

### Compose extensions in depth

```yaml
services:
  api:
    image: ghcr.io/acme/api:${TAG:-latest}     # pin in prod; template for CI-injected tags
    environment: [DATABASE_URL, LOG_LEVEL=info] # secrets via env/secret files, not committed values
    volumes: [api-data:/data]
    x-ports:
      - "api.example.com:8080/https"           # Caddy + automatic TLS
      - "8080/http"                            # plain HTTP publish (internal/LAN patterns)
    x-machines: ["name=node-2"]                # placement pin (shape per version)
    deploy:
      replicas: 2
  db:
    image: postgres:16
    volumes: [db-data:/var/lib/postgresql/data]
    x-machines: ["tag=ssd"]                    # volume lives on that machine
    # no x-ports: internal only, reachable as "db" by other services
volumes: { api-data: {}, db-data: {} }
```

Port publishing grammar: domain + container port + protocol for HTTP(S) via Caddy; host-bound `hostport:containerport/tcp|udp` style for raw protocols bypassing Caddy. Raw publishing exposes on the machine's interfaces — firewall accordingly; a raw-published database port is internet-facing if the machine is. Prefer internal-only + mesh access for data services.

`x-caddy` custom snippets: extra headers, basic auth, rewrites, rate limiting where Caddy modules support. Keep snippets minimal and commented; they bypass Compose-level review habits. Validate by reloading/inspecting generated Caddy config after deploy.

Image tag templates: variables resolved at deploy time (git SHA, date, env). Pinning discipline: prod deploys reference immutable tags/digests; templates that resolve to moving targets (`latest`) make rollback and audit guesswork.

### DNS and TLS

Published domains need DNS A/AAAA pointing at cluster machine(s) running ingress before Caddy can complete ACME issuance; propagation delays look like Caddy failures — check DNS first (`dig +short app.example.com`). Multiple machines: DNS round-robin or a floating IP/LB in front; understand which machine terminates TLS in your topology. Internal service DNS: `<service>` names resolve over the mesh; from outside the cluster they don't — debugging from a laptop needs mesh membership or a published port.

### Scaling, placement, global services

Stateless HTTP services: replicas across machines behind Caddy. Stateful/volume services: effectively single-placement; scaling replicas without shared storage creates divergent data. Global mode (one per machine): node agents, log/metric shippers, local proxies. Placement constraints combine with volume locality: moving a service ≠ moving its volume; plan data migration explicitly (dump/restore or volume copy) and verify checksums/counts after.

### Volumes and backup

Volume data lives on one machine's disk. Backup strategy is yours: scheduled dumps to object storage/another machine, tested restores. Before machine maintenance/removal: list volumes, snapshot/backup, verify restore on a scratch service. Disk pressure: images + volumes + logs fill small VPS disks; monitor `df`, prune images deliberately (`uc image prune` equivalent), rotate container logs.

### External device routing in depth

Static Caddy routes to LAN devices (NAS, printer UI, home automation): define upstream as device IP:port, publish under a domain with TLS terminated at Caddy. Requirements: cluster machine can route to the device (same LAN/VPN), device IP stable (DHCP reservation), route documented in the cluster repo (it's not in Compose). Security: you're publishing a LAN device to wherever the domain resolves — put auth in front (Caddy basic auth / forward auth) unless it's intentionally public. Health-check the upstream; device sleep/IP change is the usual failure.

### Operations runbooks

- **Deploy:** update tag → `uc deploy` → service status → logs → curl domain (status + TLS) → smoke the app's health endpoint.
- **Rollback:** redeploy previous pinned tag; if schema migrated, rollback includes DB plan — know before deploying.
- **Machine down:** services reschedule if replicas/placement allow; volume-pinned services wait for machine or restore-from-backup decision. Distinguish machine-offline from machine-removed in membership.
- **Add machine:** provision (Docker, SSH), `uc machine add`, verify mesh connectivity, deploy a test service pinned there, then allow general scheduling.
- **Remove machine:** drain (move/scale services), backup volumes, `uc machine rm`, verify DNS/ingress not pointing at it.
- **Logs/debugging:** service logs per replica; machine-level Docker logs if service layer is blind; Caddy access logs for ingress issues (which upstream, status, latency).

### Common mistakes (expanded)

Wrong context/cluster · `latest` tags in prod · raw-publishing databases · DNS not propagated, blaming Caddy · stateful service scaled like stateless · volume assumed replicated · external route undocumented and unauthenticated · no backups because "it's a cluster" · disk full from unpruned images · secrets committed in compose environment values.
