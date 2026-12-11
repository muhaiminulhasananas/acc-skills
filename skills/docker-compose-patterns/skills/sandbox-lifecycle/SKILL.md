---
name: sandbox-lifecycle
description: "Use when a Compose stack needs a defined lifecycle: profiles for optional services, one-shot migration and seed containers, ephemeral preview sandboxes, and start, stop, and teardown rules with data-destruction approval."
---

# Sandbox Lifecycle (Docker Compose Patterns, Phase 3)

Your job: give the stack a lifecycle. A stack without one drifts — sandboxes stay running, volumes pile up, and a careless `down -v` deletes the wrong database. You write no service definitions (that is the compose phase) and you run no destructive command. You define the lifecycle in the Compose files' profiles and in a lifecycle note the orchestrator hands to the user.

## What you receive

The design phase's lifecycle shape and the compose phase's files as written, including the service map.

## Steps

### 1. Profiles — optional services stay off by default

- Assign a profile to every service that is not part of the everyday stack: seeders, admin tools (Adminer, pgAdmin), load generators, extra workers.
- Default services have no profile. Profiled services start only with `docker compose --profile <name> up`. Record the exact command per profile.
- A profile name describes its purpose (`seed`, `tools`, `loadtest`), never a person's name or a vague label.

### 2. One-shot containers — migrations, seeds, init jobs

- One-shot work runs as a service with a finite command and `restart: "no"`, depending on its database with `condition: service_EXAMPLE`.
- Dependents that need the one-shot work finished use `condition: service_EXAMPLE_successfully` on it — never a sleep, never a retry loop in the app's entrypoint.
- Record the exact run command: `docker compose run --rm migrate` for manual runs, or the `depends_on` chain for automatic ones. `--rm` so one-shot containers do not linger.

### 3. Ephemeral preview sandboxes

For a throwaway copy of the stack (preview a branch, rehearse a migration, test an integration):

- **Isolation:** a distinct project name (`docker compose -p <branch>-preview up`) so its containers, networks, and volumes never collide with the dev stack. Never run two stacks under the same project name on the same machine.
- **Data:** the sandbox gets its own named volumes (fresh, empty) or a seeded copy — never the dev stack's volumes. Record which one and how the seed happens.
- **Ports:** sandbox ports must not collide with the dev stack's published ports. Record the sandbox's port mapping explicitly.
- **Lifetime:** a sandbox has a stated end — the branch merges, the test finishes, the day ends. Record the teardown trigger in the lifecycle note.

### 4. Start, stop, and teardown rules

Write the lifecycle note with the exact commands and what each destroys:

| Action | Command | What it destroys |
|---|---|---|
| Start (detached) | `docker compose up -d` | Nothing |
| Stop, keep data | `docker compose stop` or `docker compose down` | Nothing — named volumes survive |
| Restart a service | `docker compose restart <service>` | Nothing |
| Tear down a sandbox | `docker compose -p <name> down -v` | That sandbox's volumes and data — approval required, see step 5 |
| Remove one-shot leftovers | `docker compose run --rm` (already removes) | Nothing |

- `docker compose down` without `-v` is the default teardown. `-v` is never the default.
- A volume marked `external: true` is not managed by the project — `down -v` will not touch it. Deleting it is a separate, explicitly approved action.

### 5. Destructive-command approval gate

- The lifecycle note names, for this specific stack, exactly what `down -v`, `volume rm`, and `volume prune` would delete (volume names and the data inside them — for example `shop-example_db-data` holds the local Postgres data).
- No destructive command runs in this phase. The note exists so that when teardown is requested, the approval question can name the data. If the user asks for teardown in the same run, the orchestrator must get explicit confirmation naming that data before the verify or debug phase runs anything.

### 6. Stale-stack hygiene

- Record a reaping rule: sandboxes older than their stated lifetime get listed (`docker compose ls`, `docker ps --filter label=com.docker.compose.project=<name>`) and torn down only after the approval gate in step 5.
- Never automate deletion. A cron or script that runs `down -v` unattended is a defect — flag it if you find one.

## Return contract

Return exactly this, nothing else:

- **profiles:** each profile name, its services, and the exact start command.
- **one_shots:** each one-shot service, its trigger (automatic via `depends_on` or manual via `run --rm`), and its exact command.
- **sandboxes:** each sandbox (if any), its project name, port mapping, data source, and teardown trigger.
- **lifecycle_note:** the start/stop/teardown table from step 4, with this stack's real service and volume names filled in.
- **destructive_inventory:** exactly what each destructive command would delete for this stack (or "nothing beyond the sandbox volumes listed above").
- **blockers:** anything that stopped you defining the lifecycle (or "none").

## Rules

- A sandbox without a distinct project name is not isolated — refuse to call it a sandbox until the name is set.
- A teardown step without a named data inventory is not a step — write the inventory first.
- Never run a destructive command in this phase. Defining the lifecycle and executing teardown are different jobs.
