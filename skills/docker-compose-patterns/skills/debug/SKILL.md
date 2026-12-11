---
name: debug
description: "Use when a Compose stack fails to start, a service stays unhealthy, or services cannot reach each other: bounded diagnosis from logs and inspect output, fixes sent back to the compose phase, and destructive-command guardrails."
---

# Debug (Docker Compose Patterns, Phase 5)

Your job: find why the stack misbehaves and say exactly how to fix it. You diagnose; the compose phase applies file fixes. You run no destructive command without the approval gate in step 5.

## What you receive

The verify phase's return contract with the failing item and the exact error or log output, plus the project root path.

## Steps

### 1. Reproduce the failure (bounded)

- Run each failing check once more and capture the output: `docker compose ps`, `docker compose logs --tail=100 <service>`, `docker inspect <container>` for the failing service.
- Budget: at most 3 diagnosis rounds. If the cause is still unknown after 3 rounds, stop and report the evidence gathered and the hypotheses ruled out — never loop endlessly.

### 2. Classify the failure

Match the evidence to one of these classes before proposing any fix:

| Class | Typical evidence | First fix to try |
|---|---|---|
| Startup ordering | Dependent crashes with "connection refused" seconds after start; dependency healthy later | `depends_on: service_EXAMPLE` + healthcheck on the dependency; app-level retry |
| Healthcheck wrong | Service runs fine but stays `unhealthy`; healthcheck command fails inside the container | Test the healthcheck command with `docker compose exec <service> <command>`; fix the command or the timings |
| Port conflict | `Bind for 0.0.0.0:5432 failed: port is already allocated` | Change the published host port or stop the process holding it |
| Volume / permissions | `Permission denied` on a data directory; database fails to initialise | Named volume instead of a bind mount; check the mount path and ownership |
| Network / DNS | `ping db` fails or the app cannot resolve a service name | Confirm both services share a network; check for a typo in the service name |
| Image / tag | `pull access denied` or `manifest unknown` | Correct the image name and pinned tag |
| Env / secrets | App reports missing or wrong credentials | Check `env_file` path, variable names, and substitution fallbacks — never print the values |
| Resource limits | Container exits with code 137 or is OOM-killed | Raise the memory limit or lower the workload |

- If the evidence matches none of these, say so and list the evidence verbatim instead of forcing a classification.

### 3. Verify the hypothesis before fixing

- For a healthcheck hypothesis: run the healthcheck command inside the container and record the result.
- For a connectivity hypothesis: run the probe (`ping`, `curl`, or the native client) between the two services and record the result.
- For an ordering hypothesis: check `docker compose ps` timestamps and the dependency's health status at the moment the dependent failed.
- A fix proposed without this check is a guess — label it as one.

### 4. Hand the fix back

Return the fix as a precise instruction for the compose phase: file, service, exact lines to change, and the expected result. Do not edit the Compose files yourself in this phase — one writer per file keeps the change traceable. Then the orchestrator re-runs the verify phase on the fixed files. One fix round at a time: apply the single most likely fix, re-verify, and only then try the next.

### 5. Destructive-command approval gate

- The following are never a debugging step: `docker compose down -v`, `docker volume rm`, `docker volume prune`, `docker compose rm -v`. They delete data; they do not diagnose anything.
- If a fix genuinely requires deleting a volume (for example a corrupted database volume that must be re-initialised), stop and state exactly which volume and which data will be deleted, then wait for the user's explicit confirmation. Do not proceed on an assumption.
- Prefer non-destructive resets: `docker compose restart <service>`, `docker compose down` (no `-v`) followed by `up`, `docker compose up -d --force-recreate <service>`.

## Return contract

Return exactly this, nothing else:

- **failure:** the failing check and the exact error or log lines.
- **classification:** the class from step 2 (or "unclassified — evidence below").
- **evidence:** commands run and their output, per hypothesis check in step 3.
- **hypothesis:** the most likely cause, with the evidence that supports it.
- **fix:** precise instruction for the compose phase (file, service, exact change, expected result), or "no fix identified".
- **rounds_used:** diagnosis rounds used out of the budget of 3.
- **destructive_requested:** whether any destructive command came up, and whether approval was given (or "none").

## Rules

- Never claim a root cause without evidence from logs, inspect, or a probe.
- Never run a destructive command without explicit approval naming the data it deletes.
- Never print a secret value while debugging — `env_file` contents and rendered config stay out of the transcript.
- Never loop past the 3-round budget. An honest "cause unknown, here is the evidence" beats a fourth guess.
