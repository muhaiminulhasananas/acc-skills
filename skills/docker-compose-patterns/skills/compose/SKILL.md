---
name: compose
description: "Use when writing or modifying compose.yaml and compose.override.yaml from an approved service map: pinned images, health checks, dependency conditions, volumes, networks, env handling, and Compose Watch."
---

# Compose (Docker Compose Patterns, Phase 2)

Your job: write the Compose files from the design phase's service map. You change no other files except `.env.example` and `.gitignore` (only to add `.env`, and only if it is missing). You start no containers and run no destructive command.

## What you receive

The design phase's return contract: service map, data plan, network plan, secrets plan, lifecycle, and the list of existing files.

## Steps

### 1. Re-read the inputs

- Read the existing `compose.yaml` / `compose.override.yaml` if the design phase listed any. Never overwrite a file you have not read.
- Confirm the service map is complete: every service has a pinned image tag, every `service_EXAMPLE` dependency has a health check, every named volume is declared at top level. If a gap blocks writing, return it as a blocker instead of guessing — do not invent a tag or a health check command.

### 2. Write `compose.yaml`

Follow the map exactly, applying these rules:

- **Naming:** file is `compose.yaml`. Services are lowercase role names. No `container_name` unless an external tool needs a predictable name.
- **Images:** pinned tags only (`postgres:17`, `redis:7.4`). No `latest`, no bare image name.
- **Health checks:** native client tools (`pg_isready`, `redis-cli ping`, `mysqladmin ping`, `mongosh --eval "db.adminCommand('ping')"`). Defaults `interval: 5s`, `timeout: 3s`, `retries: 3`, `start_period: 10s`; slower starters get longer `start_period` (MySQL 20s+, RabbitMQ 30s+). Full per-service patterns: `references/service-dependencies.md`.
- **Dependencies:** `depends_on` with `condition: service_EXAMPLE` for infrastructure; `condition: service_EXAMPLE_successfully` for one-shot migration/seed services. A bare `depends_on` with no condition is a defect — do not write one.
- **Distroless / scratch apps:** no healthcheck inside the app service. Add a sidecar (`network_mode: "service:<app>"`, `entrypoint: ["sleep", "infinity"]`, curl image pinned, 32 MB memory limit) and point dependents at the sidecar.
- **Volumes:** named volumes for persistent data, declared in top-level `volumes:`; bind mounts only for dev source sync (and prefer Watch — step 4); tmpfs for ephemeral scratch. No Docker socket mount unless the map explicitly requires it. Patterns: `references/volumes-and-networks.md`.
- **Networks:** default unless the map names custom networks; then declare them in top-level `networks:` and attach each service only to the networks it needs.
- **Environment:** `environment:` for a few non-sensitive values; `env_file: .env` for longer lists; substitution fallbacks for local dev (`${DB_PASSWORD:-postgres}`). No real secret value anywhere in the file.
- **Restart:** `restart: unless-stopped` on long-running infrastructure services and non-dev deployments.

### 3. Write `compose.override.yaml` (dev only)

- Bind mounts for source code, debug ports, dev-only variables.
- `develop.watch`: `sync` for source files, `rebuild` for dependency files, `sync+restart` for config files.
- Nothing production-oriented moves into the override. The base file must stand alone.

### 4. Handle secrets files

- If `.env` is referenced, create or update `.env.example` with the variable names and dummy values only — never a real value.
- If `.env` is missing from `.gitignore`, add it and report that you did.

### 5. Self-check before handing off

- Re-read both files top to bottom. Check: every volume reference has a top-level declaration; every `service_EXAMPLE` dependency has a matching healthcheck; no circular dependencies; no `latest` tag; no plaintext secret; datastore ports on loopback unless the map says otherwise.
- Do not run the validation gate yourself — that is the verify phase's job. Hand off with the file list and the self-check result.

## Return contract

Return exactly this, nothing else:

- **files_written:** paths written or changed, with one line each on what changed.
- **files_untouched:** existing files you read but did not change.
- **service_map_as_written:** each service, pinned image, dependencies with conditions, volumes, networks, ports.
- **self_check:** pass/fail per check in step 5, with the failing line quoted if any fail.
- **blockers:** anything that stopped you writing a service as mapped (or "none").
- **secrets_note:** confirms no real secret value was written; lists variables added to `.env.example`.

## Rules

- Write from the map. If the map and a good practice conflict, follow the map and flag the conflict in `blockers` — never silently redesign.
- Never write a real password, API key, or token into any file. Dummy fallbacks only.
- Never rename or delete an existing file without saying so in `files_written`.
