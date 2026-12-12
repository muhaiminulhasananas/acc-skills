# Container security, secrets, isolated installer harnesses, debugging

## Dockerfile hardening checklist

1. Pin base images by version tag; pin by digest (`python:3.12-slim@sha256:…`)
   where reproducibility matters, with a process to bump digests for CVEs.
2. Run as a non-root user created in the image; verify with
   `docker compose exec web id`.
3. One process per container; a supervisor inside the container hides
   crashes from the orchestrator's restart/health logic.
4. No secrets in layers: `ENV API_KEY=…`, `COPY .env`, or a build `ARG`
   secret all persist in image history (`docker history --no-trunc` shows
   them) even if a later layer deletes the file. Build-time secrets use
   BuildKit mounts: `RUN --mount=type=secret,id=pip_token …` with
   `docker build --secret id=pip_token,src=…`; the secret never lands in a
   layer.
5. Minimal final image: slim/distroless/alpine (mind musl vs glibc wheels),
   no compilers, no package caches (`rm -rf /var/lib/apt/lists/*` in the
   same `RUN` that installed).
6. `HEALTHCHECK` that exercises the app, not just process existence.
7. `.dockerignore` covering `.git`, `node_modules`, `.env*`, virtualenvs,
   test artefacts, large data — otherwise they enter the build context and
   possibly the image via a broad `COPY . .`.

## Compose-level hardening

```yaml
services:
  web:
    read_only: true
    tmpfs: [/tmp, /run]
    cap_drop: [ALL]
    cap_add: [NET_BIND_SERVICE]   # only if binding <1024 as non-root
    security_opt: ["no-new-privileges:true"]
    mem_limit: 512m
    cpus: 1.0
    restart: unless-stopped
    logging:
      driver: json-file
      options: {max-size: "10m", max-file: "3"}
```

- `privileged: true` and mounting `/var/run/docker.sock` are effectively
  host root; require explicit justification and isolation.
- Resource limits prevent one leaking service from OOM-killing neighbours;
  unbounded logs fill disks (`max-size` above).
- Secrets at runtime: environment injection from a gitignored `.env`
  (dev), orchestrator secrets / mounted files (production). Compose
  `secrets:` mounts files under `/run/secrets/` — prefer files over env
  vars for high-value credentials (env leaks via `/proc`, crash dumps,
  child processes).

## Hardened CLI installer / agent harnesses

Running an untrusted or semi-trusted installer, plugin setup, or coding
agent inside Docker is a legitimate pattern — if the isolation contract is
explicit:

- **Platform boundary**: the harness gets a throwaway container, a named
  volume for its home/state, and *only* the project directory bind-mounted
  (read-only if the task is analysis). No host home, no SSH keys, no cloud
  credentials, no Docker socket.
- **Network**: default-deny where possible; allowlist registries/docs the
  installer needs. A fully networked session is a deliberate, time-boxed
  choice (e.g. authenticating a CLI inside the session), not the default.
- **Identity**: non-root user matching host UID for bind-mount writes;
  dropped capabilities; read-only root filesystem with tmpfs scratch.
- **Lifecycle**: named session/container so you can start, open a shell,
  reconnect after disconnect, and clean up deterministically
  (`docker compose -p harness up -d`, `exec`, `down -v` when done).
  State that must survive lives in the named volume, and you know exactly
  which volume to delete to revoke everything.
- **Verification**: after setup, list what the harness can reach
  (`mount`, `env`, `id`, network probes to host services) and confirm the
  contract before handing it real work. Test the harness with a dry run
  (print what it would change) before a mutating run.
- **Credentials inside**: authenticate interactively inside the session so
  tokens live only in the volume; never bake them into the image or pass
  them as build args. Revoke by deleting the volume and rotating the token.

## Debugging toolkit

```bash
docker compose ps                     # state + health of every service
docker compose logs -f --tail=100 web # follow one service
docker compose exec web sh            # shell in the running container
docker compose run --rm web python manage.py check   # one-off, fresh container
docker compose build --no-cache web   # rule out stale layers
docker compose down                   # stop; add -v ONLY to wipe volumes
docker inspect <container> --format '{{json .State.Health}}'
docker stats                          # live CPU/memory per container
docker system df                      # where disk went (images/volumes/cache)
docker image history <image>          # layer sizes; find the fat layer
```

Common failure shapes:

| Symptom | Likely cause | First check |
|---|---|---|
| `exec format error` | Image built for another arch (arm64 vs amd64) | `docker image inspect --format '{{.Architecture}}'`; buildx `--platform` |
| App can't reach DB at start, works after restart | Readiness race | Healthcheck + `service_healthy`; app-side retry |
| File changes not reflected | Bind mount masked / wrong path / polling needed on some hosts | `compose config`; check mount inside container |
| Permission denied writing volume | Container UID ≠ volume owner | `exec … id`, `ls -ln` on the path; chown in entrypoint or align UIDs |
| Port already allocated | Host process or another project | `ss -tlnp` / change host side of mapping |
| Image huge | Build deps/caches in final stage, broad COPY | `docker image history`; multi-stage; `.dockerignore` |
| Works locally, fails in CI | `:latest` drift, unpinned deps, host-specific mount | Pin tags/digests; build from clean checkout |
| Container exits 137 | OOM-killed (limit or host) | `docker inspect` OOMKilled flag; `docker stats` |
| Exit 127/126 | Command not found / not executable (CRLF entrypoint!) | `file entrypoint.sh`; shebang; exec bit in git |

## Production boundary

Compose on a single host is fine for small deployments with backups,
monitoring, and a restart policy — and is not an orchestrator: no rolling
deploys across hosts, no self-healing placement, no secret rotation
machinery. Multi-host or high-availability needs Kubernetes/ECS/Swarm-class
tooling. Whatever the platform, the image contract stays the same: pinned,
non-root, healthchecked, configured by environment, logging to stdout,
stateless except for declared volumes.

## Verification gate

- `docker compose config` reviewed; only intended ports published
  (loopback-bound where local-only).
- `docker compose exec <svc> id` shows non-root; `cap_drop`/`read_only`
  applied or waived with reason.
- Image scan (Trivy/Grype/Docker Scout) with no unwaived criticals;
  `docker history` shows no secret-bearing layers.
- Fresh-clone test: `down -v`, build, up — stack healthy from scratch.
- Data survives `compose down` + `up`; backup/restore of named volumes
  actually rehearsed once.
