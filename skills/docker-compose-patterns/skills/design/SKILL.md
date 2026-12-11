---
name: design
description: "Use when starting a docker-compose-patterns run, before writing any YAML: scope the stack, map services, data, networks, ports and secrets, and produce the service map and plan the compose phase writes from."
---

# Design (Docker Compose Patterns, Phase 1)

Your job: turn the user's request into a concrete stack plan. You write no YAML and start no containers. You return a plan the compose phase writes from.

## What you receive

The user's request as asked, plus any context the orchestrator has (the project layout, existing `compose.yaml` if any, the app's stack — for example a ShopExample Next.js app with Postgres and Redis, or a ExampleApp backend).

## Steps

### 1. Check what already exists

- Read the project directory with `muse.read` / `muse.exec` (`ls`, and read any existing `compose.yaml`, `compose.override.yaml`, `.env.example`, `Dockerfile`). Record what exists so the plan builds on it instead of duplicating it.
- Run `muse.memory_search` on the project topic first — the user's own records (ShopExample's stack, Vercel + Supabase choices) outrank a web guess. Note anything already known so later phases do not re-decide it.

### 2. Capture WHO and WHY

- **WHO:** who the stack is for and the relevant context — local dev on the user's machine, a preview sandbox, a rehearsal for a migration.
- **WHY:** what the stack will be used for — developing a feature, testing an integration, demonstrating the app. Record it in one line and carry it into the compose brief.

### 3. Ask the clarifying questions (only if needed)

- If the request is underspecified — which services, which database, which ports, what must persist — ask 2–3 clarifying questions and wait for the answers. Never design a vague stack.
- If the request is already concrete, skip this. Do not ask questions the context you were given already answers.

### 4. Draw the service map

List every service with: role, image (or build context) with a pinned version, what it depends on and why, what data it owns, which ports it publishes, and which network(s) it joins. Rules:

- One service per process. A web server, a worker, and a scheduler are three services, never one container doing three jobs.
- Infrastructure services (database, cache, broker) are separate services with their own health checks.
- A service that must be ready before a dependent starts gets a health check and a `service_EXAMPLE` dependency — record that here so the compose phase does not have to guess.
- One-shot work (migrations, seeding) is a separate one-shot service with `service_EXAMPLE_successfully`, never a step hidden inside the app's startup command.

### 5. Decide data, networks, and secrets

- **Data:** for each service, named volume (persists), bind mount (dev source sync only), or tmpfs (ephemeral scratch). Database data always gets a named volume.
- **Networks:** default network unless isolation is genuinely needed. When it is, name the groups (for example `frontend` / `backend`) and record which service joins which.
- **Ports:** publish only what the host needs. Datastore ports bind to loopback (`127.0.0.1:5432:5432`) unless remote access is explicitly required.
- **Secrets:** no secret is ever written into the plan as a value. Record the variable name, where it lives (`.env`, Docker secret), and a dummy fallback for local dev (`${DB_PASSWORD:-postgres}`). Confirm `.env` is in `.gitignore`; if it is not, flag it as a fix for the compose phase.

### 6. Decide the lifecycle shape

- Is this a permanent local dev stack, an ephemeral sandbox, or both? Record which services belong to which profile (`--profile seed`, `--profile tools`) and what teardown is allowed to destroy. Anything `down -v` would delete gets named here, so the approval gate in the main skill has something concrete to point at.

## Return contract

Return exactly this, nothing else:

- **request:** verbatim or lightly normalised.
- **why:** one line — what the stack is for.
- **already_known:** what the user's own context already answered (or "nothing").
- **existing_files:** what Compose-related files already exist in the project (or "none").
- **service_map[]:** each with `name`, `role`, `image` (pinned tag or build context), `depends_on` (service + condition), `volumes`, `networks`, `ports`, `healthcheck` (tool + timings, or "none — stateless").
- **data_plan:** named volumes, bind mounts, tmpfs mounts, and what survives `down` vs `down -v`.
- **network_plan:** default or named networks with membership.
- **secrets_plan:** variable names, sources, dummy fallbacks; `.gitignore` status of `.env`.
- **lifecycle:** dev stack vs sandbox, profiles, teardown rules.
- **out_of_scope:** anything the request does not ask for, so later phases do not drift into it.

## Rules

- A plan with an unpinned image tag is not a plan — pin every tag here.
- A dependency without a readiness condition is a guess — record the condition or record why the dependent can tolerate an unready dependency.
- Never write a real secret value into the plan. Variable names only.
