---
name: docker-compose-patterns
description: "Use when creating, modifying, debugging, or tearing down a Docker Compose multi-container stack in compose.yaml — wiring services together, adding a database or cache, fixing startup ordering, setting up a dev override, or running an ephemeral sandbox stack. Covers service definitions, health checks, dependency ordering, volumes, networks, environment handling, Compose Watch, and sandbox lifecycle. Do NOT use for writing or optimizing a Dockerfile, or for production deployment to hosting."
compatibility: Requires Docker Compose v2 (compose.yaml format) and a working Docker daemon on the machine where the stack runs.
---

# Docker Compose Patterns (Muse)

Compose multi-container apps the reliable way: design the service map first, write a pinned and health-checked `compose.yaml`, verify it without ever printing secrets, and give every stack — dev, preview, or throwaway sandbox — a defined lifecycle with a safe teardown.

## When to use

- Creating a new `compose.yaml` for a project, or adding/modifying services in an existing one.
- Wiring an app to a database, cache, queue, or worker — including a local Supabase/Postgres + Redis stack behind a ShopExample or ExampleApp backend.
- Setting up development overrides (`compose.override.yaml`) or Compose Watch file sync.
- Debugging service startup ordering, readiness, or inter-service connectivity.
- Spinning up or tearing down an ephemeral sandbox stack (preview environment, one-off test run, migration rehearsal).

## When NOT to use

- The project has no Docker setup yet and the main need is an initial scaffold from scratch — say so and scaffold the Dockerfile and project layout first.
- The main task is writing or optimizing a `Dockerfile`, build caching, or image size — that is Dockerfile work, not Compose wiring.
- The main task is deploying to production hosting (Vercel, a VPS, a managed database) — Compose is for local and sandbox stacks; production deployment follows its own path.

## Phases — one subagent per phase

Dispatch one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents do not inherit context). Phases run in order; a phase's success report is never evidence on its own — verify the files on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Design | `skills/design/SKILL.md` | Scope the stack: services, data, networks, ports, secrets; produce the service map and the plan the compose phase writes from |
| 2. Compose | `skills/compose/SKILL.md` | Write `compose.yaml` + `compose.override.yaml`: pinned images, health checks, `depends_on` with conditions, volumes, networks, env handling, Compose Watch |
| 3. Sandbox lifecycle | `skills/sandbox-lifecycle/SKILL.md` | Define the stack's lifecycle: profiles, one-shot and migration containers, ephemeral preview sandboxes, start/stop/teardown rules |
| 4. Verify | `skills/verify/SKILL.md` | Validation gate: quiet config check, the 9-point checklist, runtime checks (`ps`, logs, connectivity) — never print rendered config with real secrets |
| 5. Debug | `skills/debug/SKILL.md` | Diagnose startup, ordering, and connectivity failures; bounded fix loop; destructive-command guardrails |

Skip phase 3 when the task is a permanent local dev stack with no sandbox need. Skip phase 5 when verification passes clean. Never skip phase 4.

## Core rules (the whole skill in one page)

### File naming

- Canonical filename is `compose.yaml`. `docker-compose.yml` and `docker-compose.yaml` are legacy names — rename on sight when touching a file.
- Development-only settings live in `compose.override.yaml`, which Compose loads automatically alongside `compose.yaml`.

### Service definitions

- Lowercase role names: `web`, `api`, `db`, `cache`, `worker`.
- Pin every image tag to a specific version. Never use `latest` and never omit the tag.
- `restart: unless-stopped` for long-running infrastructure services and non-development deployments.
- Add `container_name` only when an external tool needs a predictable name. Otherwise let Compose generate names.

### Dependency modeling

- `depends_on` with `condition: service_EXAMPLE` for any service that must be ready before a dependent starts. A bare `depends_on` guarantees container start only, never readiness.
- Every service referenced with a health condition must have a `healthcheck` defined.
- `condition: service_EXAMPLE_successfully` is for one-shot containers (migrations, seeders, init jobs) — see `references/service-dependencies.md`.
- `depends_on` governs initial startup ordering only. It does not re-trigger when a dependency restarts — the app needs its own retry/reconnect logic. Keep dependency graphs shallow.

### Health checks

- Every database, cache, and broker service gets a `healthcheck` using its native client when one exists (`pg_isready`, `redis-cli ping`, `mysqladmin ping`, `mongosh --eval "db.adminCommand('ping')"`).
- Defaults: `interval: 5s`, `timeout: 3s`, `retries: 3`, `start_period: 10s`. Slower starters get longer `start_period` (MySQL 20s+, RabbitMQ 30s+).
- Distroless or scratch images contain no shell, curl, or wget — never bake tools into them. Use a healthcheck sidecar sharing the app's network namespace (`network_mode: "service:api"`, kept alive with `entrypoint: ["sleep", "infinity"]`, 32 MB memory limit). Dependents wait on the sidecar, not on the app directly.

### Volumes

- Named volumes for data that must survive container recreation (database data, uploads). Declare every named volume in the top-level `volumes:` key.
- Bind mounts for development-time source syncing only — and prefer Compose Watch (`develop.watch`) over bind mounts. Never use bind mounts for database data.
- Never mount the Docker socket unless the service genuinely requires it.

### Networks

- The default network is enough for a single-application stack. Add custom networks only for isolation between service groups (for example a `frontend` network the database never joins).
- Services reach each other by service name as the hostname.

### Environment variables and secrets

- `environment:` for a few non-sensitive values. `env_file:` pointing at `.env` for longer lists.
- Never hardcode a password, API key, or token in `compose.yaml`. Use `env_file:` or Docker secrets, with substitution fallbacks for local dev (`${DB_PASSWORD:-postgres}`).
- `.env` belongs in `.gitignore`. Never paste a real secret into chat, a skill file, or a commit — token discipline holds here exactly as everywhere else.

### Development overrides and Compose Watch

- Bind mounts for source code, debug ports, and dev-only variables go in the override file. Production-oriented settings stay in the base file.
- `develop.watch`: `sync` for source files, `rebuild` for dependency files (`package.json`, `requirements.txt`), `sync+restart` for config files that need a process restart.

### Destructive commands — approval gate

The following delete data irreversibly. Before running any of them, state exactly which data will be deleted and get explicit confirmation from the user. Never run them as a side effect of debugging, restarting, or "cleaning up":

- `docker compose down -v` / `docker compose down --volumes` — deletes named volumes, including database data.
- `docker volume rm` / `docker volume prune` against a Compose project's volumes.
- `docker compose rm -v` — deletes anonymous volumes attached to removed containers.

To restart or reclaim containers and networks without touching data, use `docker compose down` (no `-v`) or `docker compose restart`. A volume marked `external: true` is not managed by the project — `down -v` will not touch it, and deleting it needs the same explicit confirmation as a standalone volume.

## Verification gate (phase 4, never skipped)

1. `bash "<skill-dir>/scripts/verify-compose.sh"` from the project root — quiet validation, no rendered config printed. See `scripts/verify-compose.sh`.
2. The 9-point checklist in `checks/verification.md` (runbook form): syntax, health checks, dependency ordering, volumes, secrets, ports and mounts, image tags, runtime checks, file naming.
3. Runtime: `docker compose ps`, `docker compose logs --tail=50`, and a connectivity probe between services.
4. Never run plain `docker compose config` with real credentials — it renders interpolated and `env_file` secrets into output and logs. Inspect rendered config only on a copy with dummy credentials.

## Return contract

Every run returns:

- **files:** paths written or changed (`compose.yaml`, `compose.override.yaml`, `.env.example` if created).
- **service_map:** each service, its image (pinned tag), its dependencies and conditions, its volumes and networks.
- **verification:** quiet-check exit status, checklist result per item (pass/fail), runtime check results.
- **lifecycle:** how to start, stop, and tear down the stack, and what data teardown destroys.
- **not_checked:** anything the run did not verify (for example Docker was not installed on this machine, or runtime checks were skipped because the stack was never started).

## Rules that never bend

- Never claim a Compose file is valid without running the quiet check. Never claim services are healthy without `docker compose ps` or an inspect showing it.
- Never print, log, or commit a rendered configuration containing real secrets. Dummy credentials only.
- Never run a destructive command without explicit approval naming the data it deletes.
- Never invent a Compose feature or flag — if unsure, check the Compose specification with `browser.search` before writing it into a file.
- Keep the stack local-first: Compose runs dev and sandbox stacks. Production deployment (Vercel, managed Postgres) is a separate decision, stated as such.
- Explain in the user's language: Bengali for study and exam-related work; plain direct language for project work. No passwords or tokens in chat or in files, ever.

## Worked example

**ShopExample local dev stack.** Design maps four services: `web` (Next.js app, pinned `node:22-alpine` build), `db` (Postgres 17, named volume `db-data`, `pg_isready` healthcheck), `cache` (Redis 7, `redis-cli ping` healthcheck), `worker` (same app image, waits on `db` healthy). Compose writes `compose.yaml` with `depends_on: service_EXAMPLE` for `db` and `cache`, plus `compose.override.yaml` with a bind mount for the app source and `develop.watch` sync. Sandbox-lifecycle defines a `seed` profile for one-off database seeding and a teardown rule: `docker compose down` keeps `db-data`; `down -v` destroys it and needs the user's explicit confirmation. Verify runs the quiet check, the 9-point checklist, then `docker compose up -d` + `ps` + a `web` → `db` connectivity probe, and reports the service map and lifecycle in the return contract.

**Preview sandbox for a branch.** Design scopes a throwaway copy: project name `shop-example-pr42-preview`, fresh volumes, host port 8081 (dev uses 3000). Sandbox-lifecycle records the teardown trigger (branch merges) and the destructive inventory (`shop-example-pr42-preview_db-data` holds the sandbox's Postgres data). Verify runs the quiet check and checklist, starts the sandbox, and confirms all services healthy. When the branch merges, teardown runs `docker compose -p shop-example-pr42-preview down -v` only after the user confirms the named data will be deleted. The dev stack is untouched throughout.

**Debugging an unhealthy database.** `docker compose ps` shows `db` as `unhealthy` while `web` crashes with "connection refused". Debug classifies it as a healthcheck failure, runs the healthcheck command inside the container with `docker compose exec db pg_isready -U postgres`, and finds the password variable name mismatched between `env_file` and the healthcheck. The fix goes back to the compose phase (one line: correct the variable name), verify re-runs the quiet check and the runtime checks, and the stack comes up healthy. No volume was deleted at any point.

## References

- `references/service-dependencies.md` — `depends_on` conditions, health check patterns per database, init containers, restart behaviour.
- `references/volumes-and-networks.md` — volume types and patterns, network isolation, external networks, aliases.
- `references/sandbox-lifecycle.md` — profiles, one-shot containers, ephemeral preview sandboxes, teardown rules.
- `checks/verification.md` — the 9-point verification runbook.
- `scripts/verify-compose.sh` — quiet validation wrapper around `docker compose config --quiet`.
