---
name: design
description: "Use after recon, before any files are written: turn the recon report into a complete devcontainer design — base image, features-versus-Dockerfile split, language configuration, volumes, security model, and the post-create command chain. Returns a design the build phase writes verbatim."
---

# Design (Devcontainer Setup, Phase 2)

Your job: turn the recon report into a complete, writable design. You write
no files and run no builds. You return a design the orchestrator hands to
build-verify, which writes it verbatim — so the design must be complete
enough that nothing is invented at write time.

## What you receive

The recon return (fit, project name/slug, stack with evidence, existing
config, prerequisites). If fit was `wrong-tool` and no explicit user ask
overrides it, stop here and say so — there is nothing to design.

## Steps

### 1. Base image — pinned, minimal, trusted

- Start from a Microsoft devcontainer base image (Ubuntu-based) pinned by
  digest, not by tag: `mcr.microsoft.com/devcontainers/base:ubuntu-<ver>@sha256:<digest>`.
  Never use `latest`. Record the exact digest in the design; if you cannot
  confirm a current digest from the project's own records or the official
  docs, write the tag plus `DIGEST-TO-CONFIRM` and flag it as unverified
  instead of inventing a digest.
- Non-root `vscode` user for everything after system setup. Root only for
  the package-install layers, then switch.
- Order Dockerfile layers by change frequency: base and system packages
  first, frequently-changing project setup last. Combine related `RUN`
  commands, clean the package cache in the same layer
  (`rm -rf /var/lib/apt/lists/*`), use `COPY` over `ADD`, set absolute
  `WORKDIR` paths. See `references/config-reference.md`.

### 2. Features vs Dockerfile — decide per tool, and say why

| Use a devcontainer feature when | Use the Dockerfile when |
|---|---|
| Installing a standard tool (GitHub CLI, a language runtime) that the feature provides out of the box | A specific version is required, or custom configuration is needed |
| You want updates to follow feature version bumps | Several tools must be combined into optimised layers, or no maintained feature exists |

- Python: Dockerfile + `uv` (fast binary Python installs, plus dependency
  management) rather than the Python feature. Record the Python version
  from recon; default 3.13 only if recon found no constraint — and say it
  is a default.
- Node/TypeScript: `fnm` (Fast Node Manager) in the Dockerfile, Node 22
  unless recon says otherwise. Record the version.
- Rust / Go: devcontainer features
  (`ghcr.io/devcontainers/features/rust:1`,
  `ghcr.io/devcontainers/features/go:1` with an explicit version).
- Every choice in the design names its reason in one line. A choice with
  no reason is a guess — leave it out and mark it open.

### 3. Language configuration — merge, don't overwrite

For each detected language, specify the exact additions (see
`references/config-reference.md` for the full matrix):

- **VS Code extensions** to add to `customizations.vscode.extensions`
  (Python: `ms-python.python`, `ms-python.vscode-pylance`,
  `charliermarsh.ruff`; Node: `dbaeumer.vscode-eslint`,
  `esbenp.prettier-vscode`; Rust: `rust-lang.rust-analyzer`,
  `tamasfe.even-better-toml`; Go: `golang.go`).
- **VS Code settings** (formatter per language, `python.defaultInterpreterPath`
  → `.venv/bin/python`, `go.useLanguageServer: true`, and so on).
- **Persistent volumes** per language need, using the pattern
  `source=<slug>-<purpose>-${devcontainerId},target=<container-path>,type=volume`
  (e.g. cargo cache, Go module cache). Always include the history and
  config volumes: command history, agent config, GitHub CLI auth.
- **Multi-language:** merge extensions and settings from all detected
  languages; chain the post-create commands with `&&` in the priority
  order Python → Node → Rust → Go. Never drop a language's setup step
  silently.

### 4. Post-create command chain

Build one chained command from the recon evidence, in this order:

1. The post-install setup script (`post_install.py` — shell/git/tooling
   config, ownership fixes).
2. Per-language setup: Python `uv sync` (only if `pyproject.toml`
   exists); Node install from the lockfile
   (`pnpm install --frozen-lockfile` / `yarn install --frozen-lockfile` /
   `npm ci` / `npm install` when there is no lockfile); Rust
   `cargo build --locked` if `Cargo.lock` exists, else `cargo build`;
   Go `go mod download`.
3. Every step joined with `&&` so a failure stops the chain loudly instead
   of being masked by a later success.

### 5. Security model — explicit, and stricter than the original

Decide and record each of these; none may be left implicit:

- **Permission mode: ask (default).** The original this skill is rebuilt
  from sets its agent to `bypassPermissions`. This design does NOT.
  Bypass is added only if the user explicitly asked for it — record the
  ask, or record `bypass: no`.
- **Token forwarding:** `remoteEnv` may forward `CLAUDE_CODE_OAUTH_TOKEN`
  / `ANTHROPIC_API_KEY` only from host environment variables the user
  already set. Never write a token value into any generated file, and
  never ask the user to paste one in chat. If no host token exists, the
  design says so and the container starts without it.
- **Mounts:** `.devcontainer/` mounted read-only inside the container;
  `~/.gitconfig` mounted read-only; workspace mounted as a bind mount.
  Every additional bind mount is listed with its host path and whether it
  is read-only — a mount that exposes a sensitive host path (home
  directory, SSH keys, credentials) must be flagged and needs explicit
  user approval.
- **Capabilities:** `SYS_ADMIN` is NEVER added (it would let a container
  process remount the read-only `.devcontainer/`). `NET_ADMIN` /
  `NET_RAW` are opt-in only, for firewall-based network isolation, and
  must be named with their purpose in the design.
- **Installers:** every network-fetched installer in the Dockerfile is
  listed with its URL and pinned version. Pipe-to-shell installers are
  flagged as such; prefer a package manager or a verified release asset.
  If an installer cannot be verified, the design says so instead of
  hiding it.

### 6. The `devc` helper and lifecycle (design the surface, don't write it yet)

- Specify the helper commands the generated `install.sh` must provide:
  `.` (install template + start), `up`, `rebuild`, `down`, `shell`,
  `exec <cmd>`, `upgrade`, `mount <host> <container>`,
  `sync` (copies agent session files from container to host — trust-gated:
  confirm first unless the user passed an explicit trust flag),
  `cp <container-path> <host-path>`, `destroy [-f]`.
- `destroy` must print exactly what will be removed (container, volumes,
  images) and confirm before deleting, unless the user explicitly passed
  `-f` for that run. `rebuild` must preserve the persistent volumes
  (auth, history, config).

## Return contract

Return exactly this, nothing else:

- **base_image:** full pinned reference (or tag + `DIGEST-TO-CONFIRM`).
- **features[]:** each feature with version and why a feature, not the Dockerfile.
- **dockerfile_additions[]:** each with its tool, pinned version, installer
  URL if any, and whether it is pipe-to-shell.
- **extensions[] / settings{}:** merged across all detected languages.
- **mounts[]:** each with source, target, type, readonly yes/no.
- **container_env{} / remote_env{}:** every variable, with its source
  (host env only for tokens).
- **post_create_command:** the full chained command.
- **security:** permission mode, capabilities granted (and their purpose),
  capabilities refused (`SYS_ADMIN`), sensitive mounts flagged.
- **devc_commands[]:** the helper surface from step 6.
- **open_items[]:** anything left undecided (e.g. unconfirmed digest),
  or "none".
- **not_designed:** anything the request does not ask for.

## Rules

- A design that invents a version, digest, or extension ID is worse than
  an open item: mark it open and let build-verify confirm it or stop.
- Never design a config that writes a secret into a file, grants
  `SYS_ADMIN`, or defaults to bypass permissions. If the user asks for one
  of those, record the ask verbatim and the risk in the same return — do
  not silently comply.
- The design must be writable verbatim: if build-verify would have to guess
  anything, the design is incomplete — say what is missing.
