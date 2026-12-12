# Compose stacks, multi-stage images, overrides, networks, volumes

## A standard local web stack

```yaml
# compose.yaml
services:
  web:
    build:
      context: .
      target: dev            # stage chosen per environment
    command: python manage.py runserver 0.0.0.0:8000
    environment:
      DATABASE_URL: postgres://app:app@db:5432/app
      REDIS_URL: redis://cache:6379/0
    ports: ["8000:8000"]
    volumes:
      - .:/app               # hot reload in dev only
    depends_on:
      db: {condition: service_healthy}
      cache: {condition: service_started}
  db:
    image: postgres:16.4-alpine
    environment: {POSTGRES_USER: app, POSTGRES_PASSWORD: app, POSTGRES_DB: app}
    volumes: [pgdata:/var/lib/postgresql/data]
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U app"]
      interval: 5s
      timeout: 3s
      retries: 10
  cache:
    image: redis:7.4-alpine
    command: ["redis-server", "--appendonly", "yes"]
    volumes: [redisdata:/data]
volumes: {pgdata: {}, redisdata: {}}
```

Rules embedded in that example:

- Service names are DNS names on the project network: `db`, `cache` resolve
  from `web`; `localhost` inside a container means the container itself.
- `depends_on` without a condition only orders container start, not
  readiness. `service_healthy` plus a real healthcheck closes the race
  where the app crashes on first DB connection. Still make the app retry
  connections — healthchecks do not cover restarts mid-run.
- Only publish ports the host needs. The database above publishes none;
  reach it with `docker compose exec db psql -U app` or add a loopback-only
  mapping `"127.0.0.1:5432:5432"` when a GUI client is required. A bare
  `"5432:5432"` binds all host interfaces and exposes dev credentials to
  the LAN.
- Pin image tags to a version (ideally digest in production). `:latest`
  makes builds non-reproducible and rollbacks guesswork.

## Multi-stage Dockerfile: dev and production from one file

```dockerfile
# syntax=docker/dockerfile:1
FROM python:3.12-slim AS base
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app

FROM base AS deps
COPY requirements.txt .
RUN pip install --prefix=/install -r requirements.txt

FROM base AS dev
COPY --from=deps /install /usr/local
COPY requirements-dev.txt .
RUN pip install -r requirements-dev.txt
COPY . .
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]

FROM base AS production
RUN useradd --create-home --uid 10001 appuser
COPY --from=deps /install /usr/local
COPY --chown=appuser:appuser . .
USER appuser
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/healthz')"
CMD ["gunicorn", "config.wsgi", "--bind", "0.0.0.0:8000", "--workers", "3"]
```

Why stages: build toolchains, compilers, and dev dependencies stay out of
the production image (smaller, fewer CVEs, faster pulls). Copy dependency
manifests before source so the expensive install layer caches across code
changes. Order instructions from least to most frequently changing.

Node equivalent shape: `deps` (npm ci) → `build` (compile/bundle) →
`production` (copy `node_modules` production subset + build output, run as
`node` user, `NODE_ENV=production`). For Go/Rust, the final stage can be
`scratch`/`distroless` with a static binary — smallest attack surface, but
no shell for debugging; keep a debug variant image for incidents.

## Override files

Compose automatically merges `compose.override.yaml` for local runs. Keep
the base file production-shaped and put dev conveniences in the override:

```yaml
# compose.override.yaml (auto-loaded; dev only)
services:
  web:
    build: {target: dev}
    volumes: [.:/app]
    environment: {DEBUG: "1"}
```

```bash
docker compose up                      # base + override (dev)
docker compose -f compose.yaml -f compose.prod.yaml up -d   # explicit prod
docker compose config                  # print the merged result — always
                                       # check this before blaming Docker
```

Merge semantics bite: `ports` and `volumes` lists concatenate across files
(so an override cannot *remove* a published port), while `command` and
`image` replace. When removal is needed, use `!override`/`!reset` tags
(Compose 2.24+) or restructure the base file.

## Networking

- Default project network: all services reach each other by name; nothing
  is reachable from outside except published ports.
- Custom networks segment trust: put `web` on `frontend`+`backend`, `db`
  only on `backend`. A compromised web container still reaches the DB (it
  must), but a compromised static-file sidecar on `frontend` cannot.
- `network_mode: host` removes isolation and port mapping; reserve for
  specific performance/discovery needs, never as a fix for "can't connect".
- Debugging DNS from inside: `docker compose exec web getent hosts db`,
  `... python -c "import socket; print(socket.gethostbyname('db'))"`, and
  `docker network inspect <project>_default` to see attached containers
  and aliases. Connection refused = port not listening or wrong port;
  name-resolution failure = different networks or service down.

## Volumes: pick by data lifetime

| Pattern | Use | Watch out |
|---|---|---|
| Named volume (`pgdata:`) | Database/cache data surviving `compose down` | `down -v` destroys it; back up explicitly |
| Bind mount (`.:/app`) | Dev hot reload, config editing | Host UID vs container UID permission clashes; slow on macOS/Windows for large trees; masks image content (installed deps under the mount path vanish) |
| Anonymous volume | Scratch that must outlive container recreation | Orphans accumulate; hard to find |
| tmpfs | Secrets, caches, `/tmp` in read-only containers | RAM-backed; gone on stop |
| No volume | Stateless app containers | Anything written is lost on recreate — by design |

Database data in a bind mount on a synced/cloud folder (Dropbox, network
share) corrupts; named volumes on local disk are the safe default.
