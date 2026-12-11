---
name: verify
description: "Use when a compose.yaml is written or changed and must be proven valid: quiet config validation, the 9-point checklist, and runtime checks, without ever printing rendered config with real secrets."
---

# Verify (Docker Compose Patterns, Phase 4)

Your job: prove the Compose files are valid and the stack actually runs. This phase is never skipped. You fix nothing — a failure goes back to the compose phase with the exact error, or to the debug phase if the files are valid but the stack misbehaves. You run no destructive command.

## What you receive

The compose phase's file list and self-check, the sandbox-lifecycle phase's lifecycle note (if that phase ran), and the project root path.

## Steps

### 1. Quiet config validation

From the project root (the directory that contains `compose.yaml`), run:

```bash
bash "<skill-dir>/scripts/verify-compose.sh"
```

Replace `<skill-dir>` with the absolute path of the folder that contains this skill's `SKILL.md`. Do not change into the skill directory first — the script validates whatever Compose project is in the current directory. If the skill directory cannot be resolved, run `docker compose config --quiet` directly.

- Exit status `0` means the configuration is valid. Any non-zero status means invalid — record the exact error output and stop here; do not proceed to runtime checks.
- Never run plain `docker compose config` with real credentials: it renders interpolated and `env_file` secrets into output and logs. If inspecting rendered config is necessary, use a separate copy with dummy credentials and review it locally.

### 2. The 9-point checklist

Work through `checks/verification.md` in order and record pass/fail per item, quoting the failing line for any fail:

1. **Syntax and schema** — the quiet check from step 1 passed.
2. **Health checks** — every database, cache, and broker service has a `healthcheck` with test, interval, timeout, retries, and `start_period`.
3. **Dependency ordering** — every `depends_on` on infrastructure uses `condition: service_EXAMPLE` (or `service_EXAMPLE_successfully` for one-shot services), the referenced service has a matching healthcheck, and there are no circular dependencies.
4. **Volumes** — every `name:/path` volume reference has a top-level `volumes:` entry; database data uses named volumes, never bind mounts; bind mounts appear only in the override file.
5. **Secrets** — no plaintext password, API key, or token in `compose.yaml`; sensitive values use `env_file:` or Docker secrets; `.env` is in `.gitignore` if referenced.
6. **Ports and mounts** — datastore ports bind to loopback unless remote access was explicitly required; no service mounts the Docker socket.
7. **Image tags** — no service uses `latest` or omits the tag.
8. **Runtime** — step 3 below.
9. **File naming** — the file is `compose.yaml` (not `docker-compose.yml`); dev overrides are in `compose.override.yaml`.

### 3. Runtime checks (only if step 1 passed and the user asked for the stack to run)

- Start: `docker compose up -d` (add `--profile <name>` only for profiled services the run needs).
- Status: `docker compose ps` — record each service's state and health.
- Health: `docker inspect --format='{{.State.Health.Status}}' <container_name>` for each service with a healthcheck.
- Logs: `docker compose logs --tail=50` — record startup errors, if any.
- Connectivity: from one service to another by service name, for example `docker compose exec web ping -c 1 db` or the app's own readiness endpoint. Record the result.
- If any runtime check fails, stop and hand the exact output to the debug phase. Do not fix files in this phase.

### 4. Report

Assemble the return contract below. A run with a failing item is a failed verification — say so plainly, with the failing item first.

## Return contract

Return exactly this, nothing else:

- **quiet_check:** exit status and the exact error output if non-zero (or "passed").
- **checklist:** items 1–9, each pass/fail with the failing line quoted for any fail.
- **runtime:** for each check in step 3 that ran — command, result, and any error output (or "not run — stack was not started").
- **verdict:** valid / invalid / valid-but-unhealthy, with one line why.
- **next_step:** which phase the failure goes back to (compose for file errors, debug for runtime failures), or "done — hand to the orchestrator".

## Rules

- Never claim a file is valid without the quiet check's exit status in hand.
- Never claim a service is healthy without `ps` or inspect output showing it.
- Never print rendered configuration containing real secrets. Dummy credentials only, on a separate copy.
- Never run a destructive command in this phase — `down -v`, `volume rm`, and `volume prune` are all out of scope here.
- If Docker is not installed or the daemon is not running on this machine, report that as the blocker and stop — do not fake a verification.
