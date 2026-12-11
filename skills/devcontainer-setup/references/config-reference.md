# Devcontainer Config Reference

Companion to the design phase. All values here are defaults to confirm
against the recon report — a recon finding always overrides a default
below.

## Language matrix

| Language | Detect from | Runtime install | Extensions | Settings | Post-create step |
|---|---|---|---|---|---|
| Python | `pyproject.toml`, `requirements.txt`, `setup.py`, `*.py` | Dockerfile + `uv`; `uv python install <version> --default` | `ms-python.python`, `ms-python.vscode-pylance`, `charliermarsh.ruff` | `python.defaultInterpreterPath`: `.venv/bin/python`; `[python]` formatter `charliermarsh.ruff`, organise imports on save | `uv sync` (only if `pyproject.toml` exists) |
| Node / TypeScript | `package.json`, `tsconfig.json` | Dockerfile + `fnm`, Node 22 default | `dbaeumer.vscode-eslint`, `esbenp.prettier-vscode` | default formatter `esbenp.prettier-vscode`; fix-all ESLint on save | Lockfile decides: `pnpm-lock.yaml` → `pnpm install --frozen-lockfile`; `yarn.lock` → `yarn install --frozen-lockfile`; `package-lock.json` → `npm ci`; no lockfile → `npm install` |
| Rust | `Cargo.toml` | Feature `ghcr.io/devcontainers/features/rust:1` | `rust-lang.rust-analyzer`, `tamasfe.even-better-toml` | `[rust]` formatter `rust-lang.rust-analyzer` | `cargo build --locked` if `Cargo.lock` exists, else `cargo build` |
| Go | `go.mod`, `go.sum` | Feature `ghcr.io/devcontainers/features/go:1` (explicit version) | `golang.go` | `[go]` formatter `golang.go`; `go.useLanguageServer: true` | `go mod download` |

Multi-language: merge extensions and settings from every detected
language; chain post-create steps with `&&` in the order
Python → Node → Rust → Go.

## Base devcontainer.json shape

- `name`: the recon human-readable name.
- `build.dockerfile`: `Dockerfile`; `build.args`: `TZ` from
  `${localEnv:TZ:UTC}` plus pinned tool versions.
- `features`: GitHub CLI feature, plus Rust / Go features when detected.
- `runArgs`: `NET_ADMIN` / `NET_RAW` only when the design opts in for
  firewall-based network isolation. Never `SYS_ADMIN`.
- `customizations.vscode`: extensions (always include the agent's VS Code
  extension when the design uses one) and settings (zsh as default
  terminal, trim trailing whitespace, insert final newline).
- `remoteUser`: `vscode`.
- `mounts` (always present): history volume
  (`<slug>-bashhistory-${devcontainerId}` → `/commandhistory`), agent
  config volume (`<slug>-config-${devcontainerId}` →
  `/home/vscode/.claude`), GitHub CLI auth volume
  (`<slug>-gh-${devcontainerId}` → `/home/vscode/.config/gh`),
  `~/.gitconfig` bind-mounted read-only, `.devcontainer/` bind-mounted
  read-only. Language volumes where the design calls for them (cargo cache, Go module cache)
  using the same `<slug>-<purpose>-${devcontainerId}` pattern.
- `containerEnv`: `NODE_OPTIONS=--max-old-space-size=4096`,
  `UV_LINK_MODE=copy`, npm hardening (`NPM_CONFIG_IGNORE_SCRIPTS=true`,
  `NPM_CONFIG_MINIMUM_RELEASE_AGE=1440` — a 24-hour delay on new package
  releases), `PYTHONDONTWRITEBYTECODE=1`.
- `remoteEnv`: tokens only as `${localEnv:<NAME>:}` references to host
  variables — never a literal value.
- `initializeCommand`: ensure `~/.gitconfig` exists on the host.
- `workspaceMount` / `workspaceFolder`: `/workspace`.
- `postCreateCommand`: the chained command from the design.

## Dockerfile best practices (applied in design)

- Order layers by change frequency: rarely-changing first, project setup last.
- Combine related `RUN` commands; clean the package cache in the same layer.
- Pin versions with digests for base images (`FROM …@sha256:…`); never use
  the `latest` tag.
- Switch to the non-root user last; do root operations first.
- Use `COPY` over `ADD`; use `.dockerignore` to keep build context small.
- Pipe safety: `SHELL ["/bin/bash", "-o", "pipefail", "-c"]` so a failed
  download is not masked by a succeeding consumer.
- Use `ENV` for paths and versions; always use absolute `WORKDIR` paths.
- Architecture support: `TARGETARCH` build arg for arch-specific downloads
  (amd64 / arm64).

## Features vs Dockerfile — the rule

Use a feature for a standard tool it provides out of the box, with updates
following feature version bumps. Use the Dockerfile for a specific version,
custom configuration, optimised combined layers, or when no maintained
feature exists. Python is the worked example: Dockerfile + `uv` because
`uv` installs Python binaries instantly (no source compile), provides
dependency management, and gives more control than the Python feature.
