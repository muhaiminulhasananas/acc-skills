---
name: docker-patterns
description: Docker and Docker Compose patterns for local development and production images — multi-stage builds, dev/prod overrides, networking, volumes, container security hardening, secrets handling, and debugging. Use when creating or reviewing Dockerfiles and Compose services.
---

# Docker Patterns

Containers package an app and its environment; they don't fix the app. Aim for small, pinned, non-root images that build reproducibly and a Compose setup a new teammate can start with one command.

## Images

- **Multi-stage builds:** dependencies → build → minimal runtime. Compilers, dev headers, and caches stay in earlier stages; the final image carries only the app and its runtime needs.
- **Pin versions** (`python:3.12-slim`, digest for critical bases). `:latest` makes builds unreproducible and rollbacks guesswork.
- **Layer order for cache:** copy dependency manifests and install before copying source, so code changes don't reinstall the world.
- **`.dockerignore`** for `.git`, virtualenvs, node_modules, secrets, test artifacts — smaller context, fewer accidental leaks.
- One process per container; process managers inside containers are a smell outside specific cases.

## Compose for development

- Services for app + database + cache/queue, named volumes for data that must survive `down`, bind mounts for source in dev only.
- Healthchecks on dependencies with `depends_on: condition: service_healthy` — "container started" is not "database ready".
- Override files: base `compose.yml` describes the real topology; `compose.override.yml` (auto-loaded, dev) adds mounts/debug ports; production uses an explicit file and explicit `-f` flags, never the dev override by accident.
- Only publish ports the host needs; service-to-service traffic stays on the Compose network, addressed by service name.

## Security hardening

- Run as a non-root user; drop capabilities (`cap_drop: [ALL]`, add back the few needed); `read_only: true` root filesystem with tmpfs for scratch where feasible; `no-new-privileges`.
- Secrets via environment injection or Docker secrets at runtime — never `ENV` in the Dockerfile, never committed in Compose files. Build-time secrets use BuildKit secret mounts so they don't persist in layers.
- Scan images for known vulnerabilities in CI; rebuild on base-image updates on a schedule, not only when app code changes.

## Volumes & data

Named volumes for databases, bind mounts for dev source, tmpfs for ephemeral scratch. Data that matters needs a backup story outside the volume — a volume is not a backup. Know which commands destroy data (`down -v`) and keep them out of runbooks' happy paths.

## Networking

Custom networks to segment (frontend can't reach the database directly if only the API should), service names as DNS, exposed vs published ports understood. Debug with `docker compose exec <svc> getent hosts <other>` and logs before redesigning.

## Debugging toolkit

`docker compose ps/logs -f/exec`, `docker inspect` for mounts/env/networks, image history for bloated layers, and running the image with an overridden entrypoint shell to inspect what's actually inside. Rebuild with `--no-cache` only to diagnose cache issues — as a habit it hides them.

## Production boundary

Compose suits single-host deployments and development. Multi-host production wants an orchestrator (Kubernetes, ECS, Swarm) for scheduling, rolling updates, and failure recovery — or a managed platform. Don't hand-roll orchestration in shell scripts around Compose and call it production.

## Verification gate

Image builds from clean cache · runs as non-root · app passes smoke test in the prod image (not just dev) · no secrets in image history · Compose up from scratch reaches healthy with one command · data survives container recreation.

## Pitfalls

Root by default · `:latest` · secrets in layers · giant single container · dev override leaking into prod · data only inside a container filesystem.

## Reference files

Load the reference that matches the sub-task; the main skill above is the map, these carry the depth.

- `references/compose-and-images.md`
- `references/security-debugging.md`
