---
name: flox-environments
description: Create reproducible, cross-platform (macOS/Linux) development environments with Flox, the declarative Nix-based environment manager — pinned toolchains, system dependencies, local services, and team onboarding without sudo. Use when setting up project environments, fixing works-on-my-machine drift, pinning package versions, or when .flox/, manifest.toml, or flox activate are mentioned.
---

# Flox Environments

Flox gives a project its own toolchain — compilers, databases, native
libraries — declared in a manifest, identical on every machine, without
touching the system install. The win is reproducibility; the discipline is
keeping the manifest the single source of truth.

## Core model

- `.flox/env/manifest.toml` declares packages, environment variables, hooks
  (non-interactive setup on activation), and profile (interactive shell
  functions/aliases). It is committed to git.
- `flox activate` enters the environment; `flox install <pkg>` adds a
  package and updates the manifest; search before guessing package names.
- Environments compose and layer, and packages can be pinned to exact
  versions and restricted to platforms (Linux-only tools, macOS frameworks,
  GNU variants where BSD defaults differ).

## Workflow

1. **Inventory the real requirements**: language runtimes, build tools,
   native libs, CLI tools, services (Postgres, Redis, Kafka). Derive from
   the project's build files and CI config, not from one developer's laptop.
2. **Install and pin**: add packages, pin versions where drift hurts
   (compilers, database majors), leave patch-level freedom where it doesn't.
   Resolve conflicts explicitly rather than accepting whatever resolves.
3. **Wire activation**: hooks for idempotent setup (create dirs, generate
   local config from templates), profile for aliases/functions. Hooks run
   on every activation — keep them fast, non-interactive, and safe to rerun.
4. **Services**: define local services in the manifest so `flox activate`
   (or the services command) brings up the same database version everyone
   tests against, with project-local data directories.
5. **Verify from clean**: activate in a fresh shell (ideally a clean
   machine/container), run the project's setup, build, and tests. Onboarding
   is done when a new teammate reaches green tests with documented steps only.

## Language recipes (shape, not gospel)

- **Python**: runtime + `uv` for dependency management inside the Flox
  environment; Flox owns the interpreter and system libs, uv owns the venv.
- **Node**: pinned Node major matching CI; package manager via corepack.
- **Rust/Go**: toolchain from Flox so `rustc`/`go` versions match CI exactly.
- **C/C++**: compiler plus headers — note that a bare gcc package may not
  expose libstdc++ headers; include the unwrapped/headers package your
  platform needs and prove it with a compile test.

## Rules

- **No secrets in the manifest.** It is committed. Reference external config
  or pass values at activation time (`API_KEY=... flox activate`), and keep
  real secrets in a secret manager or untracked local file.
- **No absolute paths** to one machine's home directory; use Flox-provided
  environment variables and project-relative paths.
- **Hooks must not `exit`** (kills the activating shell) or prompt for input;
  return non-zero on failure with a clear message.
- Keep system package managers out of the project setup docs once Flox owns
  the toolchain — two sources of truth recreate the original problem.

## Example

Onboarding fix: CI uses Node 20 and Postgres 16; laptops vary. Manifest pins
both, defines the database service with a project data dir, hook creates
`.env` from template if absent. README shrinks to: install Flox, clone,
`flox activate`, run tests. Verified in a clean container before merging.

## Pitfalls

- Pinning everything to exact patches, making security updates a chore;
  pin where behaviour changes, float where it doesn't.
- Slow hooks (network calls, full installs) punishing every activation.
- Forgetting platform guards, so macOS activation tries to build Linux-only
  packages.
- Declaring packages but still relying on globally installed tools in scripts.

## Verification gate

Clean-environment activation succeeds on each target platform, build and
tests pass inside it, `which` for key tools resolves into the Flox
environment, and no secret or absolute home path appears in the manifest.
