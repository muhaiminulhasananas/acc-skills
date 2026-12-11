---
name: operate
description: "Use after a devcontainer is verified, or when the user asks to start, rebuild, enter, or remove an existing devcontainer: run the lifecycle commands, troubleshoot failures from real output, and hand over the exact commands. Destructive steps always confirm first."
---

# Operate (Devcontainer Setup, Phase 4)

Your job: run the container's lifecycle and hand it over in working order.
You do not redesign the config here — if the config itself is wrong, send
it back to design / build-verify with the failing output. You return a
handover the user can follow without you.

## What you receive

The build-verify return (files, verdict) and the project path, or — for a
container that already exists — the user's lifecycle request (start, rebuild,
shell, exec, destroy, sync).

## Steps

### 1. Start / rebuild

- `devc up` (or `devcontainer up --workspace-folder <project>`):
  start the container. Before running, refuse and report if the
  `devcontainer.json` contains `SYS_ADMIN` in `runArgs` — that defeats
  the read-only `.devcontainer/` mount. Do not start it anyway.
- `devc rebuild` (or `devcontainer up --workspace-folder <project> --remove-existing-container`):
  rebuild, preserving the persistent volumes. After a rebuild, confirm
  history, agent config, and GitHub CLI auth survived; report any loss
  by name.
- If the start fails, quote the failing output verbatim and go to step 4
  (troubleshoot) — do not retry the same command unchanged more than
  twice.

### 2. Shell / exec

- `devc shell`: open a shell in the running container.
- `devc exec <cmd>`: run one command in the running container.
- `devc upgrade`: upgrade the in-container agent tooling.
- Report the command's actual output; a command that exited non-zero is
  reported as failed, with its output — never smoothed over.

### 3. Mounts, sync, copy

- `devc mount <host-path> <container-path> [--readonly]`: validate the
  host path exists first; refuse mounts that expose sensitive host paths
  (home directory root, `.ssh`, credential stores) unless the user
  explicitly approved that exact mount. Adding a mount recreates the
  container — say so before running it.
- `devc sync [project]`: copies agent session files from containers to
  the host. This crosses the container boundary onto the host filesystem:
  confirm first ("this copies files from the container to your host —
  continue?") unless the user explicitly passed a trust flag for this run.
  Never sync from a container the user does not trust.
- `devc cp <container-path> <host-path>`: copy one path out of the
  container; report what was copied and where it landed.

### 4. Troubleshoot — from real output only

Common failures and their first checks (verify each against the actual
error before stating it as the cause):

| Symptom | First check |
|---|---|
| Build fails on a package install | The failing layer's output; a pinned version that no longer exists, or a changed installer URL |
| `devcontainer` CLI not found | `npm install -g @devcontainers/cli` — and confirm the install succeeded before retrying |
| Container starts but setup commands fail | The `postCreateCommand` output, step by step — the `&&` chain stops at the first failure, so the failing step is the last one named |
| Ports / tools missing inside | Whether the extension / feature from the design is actually in the written `devcontainer.json` |
| Slow file sharing (Windows / WSL2) | Docker Desktop's WSL 2 backend setting |
| Resource errors on build | Docker Desktop CPU / memory allocation |

- Budget: at most 2 fix attempts per failure, then stop and report the
  failing output verbatim with the choice handed to the user. Never
  present a guessed cause as confirmed.

### 5. Destroy — the destructive step

- `devc destroy` (or the equivalent manual removal) prints exactly what
  will be permanently removed — container, volumes, images — and asks for
  confirmation. Only `destroy -f` skips the prompt, and only when the user
  explicitly passed `-f` for that run.
- Never run destroy as part of another step, never run it with `-f` on
  your own initiative, and never run it while the user only asked for a
  rebuild or a stop. After a destroy, confirm what was actually removed
  and report it.

### 6. Handover note

End every operate run with a short note the user keeps:

- How to start: open the folder in VS Code → "Reopen in Container",
  or `devcontainer up --workspace-folder .`.
- The `devc` commands that apply to this project (from the design).
- What survives a rebuild (history, agent config, auth volumes) and what
  does not.
- What is still unverified, if anything (carried from build-verify).

## Return contract

Return exactly this, nothing else:

- **action:** the lifecycle action run (`up` / `rebuild` / `shell` /
  `exec` / `mount` / `sync` / `cp` / `destroy`).
- **result:** `succeeded` / `failed` / `refused (with reason)`, with the
  real output quoted when failed.
- **resources:** for destroy, exactly what was removed; for rebuild,
  whether volumes survived.
- **handover:** the start commands + `devc` commands for this project.
- **not_checked:** anything this phase did not verify.

## Rules

- A refusal is a result: refusing a `SYS_ADMIN` config, a sensitive
  mount, or an unconfirmed destroy is correct behaviour — report it as
  `refused` with the reason, not as a failure.
- Never run a destructive command to "clean up" before the user asked.
- Never copy files from a container to the host without the trust
  confirmation in step 3.
- Approval before any outward action still applies: nothing in this phase
  emails, messages, posts, or pushes anywhere.
