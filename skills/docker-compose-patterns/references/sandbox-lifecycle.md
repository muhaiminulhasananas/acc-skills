# Sandbox Lifecycle

An ephemeral sandbox is a throwaway copy of the stack: preview a branch, rehearse a migration, test an integration, then destroy it. The rules below are the part the original Docker skill does not cover — it describes a single stack, not how stacks are born and die.

## Profiles

Profiles keep optional services off by default. A service with a profile starts only when the profile is named:

```bash
docker compose --profile seed up -d    # starts seed + the default services
docker compose up -d                   # seed stays off
```

Good profile candidates: seeders, admin tools (Adminer, pgAdmin), load generators, extra workers. Default services carry no profile.

## One-shot containers

One-shot work (migrations, seeding, init jobs) runs as a service with a finite command and `restart: "no"`:

```bash
docker compose run --rm migrate
```

`--rm` removes the container when it exits so one-shot containers do not linger. Dependents that need the work finished wait with `condition: service_EXAMPLE_successfully` — never a sleep in the app's entrypoint.

## Preview sandbox recipe

1. **Distinct project name:** `docker compose -p <branch>-preview up -d`. The project name scopes containers, networks, and volumes. Two stacks under the same project name on one machine collide.
2. **Own data:** the sandbox gets fresh named volumes, or a seeded copy. Never the dev stack's volumes.
3. **Own ports:** record the sandbox's port mapping explicitly; it must not collide with the dev stack's published ports.
4. **Stated end:** a sandbox ends when the branch merges, the test finishes, or the day ends. Record the teardown trigger when the sandbox is created.

## Teardown table

| Action | Command | What it destroys |
|---|---|---|
| Start (detached) | `docker compose up -d` | Nothing |
| Stop, keep data | `docker compose stop` or `docker compose down` | Nothing — named volumes survive |
| Restart a service | `docker compose restart <service>` | Nothing |
| Tear down a sandbox | `docker compose -p <name> down -v` | That sandbox's volumes and data — approval required |
| Remove one-shot leftovers | `docker compose run --rm` (already removes) | Nothing |

`docker compose down` without `-v` is the default teardown. `-v` is never the default. A volume marked `external: true` is not managed by the project and `down -v` will not touch it.

## Stale-stack hygiene

List stacks before removing anything:

```bash
docker compose ls
docker ps --filter label=com.docker.compose.project=<name>
```

Reap only sandboxes past their stated lifetime, and only after the destructive-command approval gate (name the volume and the data inside it, get explicit confirmation). Never automate deletion: a cron or script that runs `down -v` unattended is a defect.
