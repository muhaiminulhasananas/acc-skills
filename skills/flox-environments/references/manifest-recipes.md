# Flox Manifest Recipes — detail expansion

Companion to the main skill. Flox builds reproducible, cross-platform
(macOS/Linux) development environments from one declarative TOML manifest,
on Nix, with a catalogue of 150,000+ packages — no containers or VMs.
Prerequisite: Flox installed (see flox.dev install docs for macOS, Linux,
Docker). Activate this skill for environment problems even when Flox is not
named: system-level packages beside language dependencies, reproducibility
across teammates/CI/fresh laptops, several tools coexisting (Python +
PostgreSQL + Redis + Node), cross-platform config, agents needing
project-scoped tools without sudo. Boundaries: a single language runtime
with no system deps may be served by nvm/pyenv/rustup alone; full OS
isolation wants containers. Flox is the declarative middle.

## 1. Core paths and variables

- `.flox/env/manifest.toml` — the environment definition; commit it (commit
  the `.flox/` directory).
- `$FLOX_ENV` — runtime path of installed packages, `/usr`-like (`bin/`,
  `lib/`, `include/`).
- `$FLOX_ENV_CACHE` — persistent local storage for caches, venvs, service
  data; survives rebuilds; not committed.
- `$FLOX_ENV_PROJECT` — project root, where `.flox/` lives.

## 2. Essential commands

```bash
flox init                    # create a new environment
flox search <package>        # search (--all for broader, case-sensitive)
flox show <package>          # available versions
flox install <package>       # add a package (updates the manifest)
flox list                    # installed packages; flox list -c = raw manifest
flox activate                # enter the environment (subshell)
flox activate -- <cmd>       # run one command inside, no subshell
flox activate --start-services
flox edit                    # edit manifest interactively
flox edit -f <file>          # apply an edited manifest file
flox push                    # publish to FloxHub
flox activate -r owner/env   # activate a remote FloxHub environment
```

## 3. Manifest structure

```toml
[install]
ripgrep.pkg-path = "ripgrep"
jq.pkg-path = "jq"

[vars]
DATABASE_URL = "postgresql://localhost:5432/myapp"   # non-secret defaults only

[hook]
on-activate = """
  echo "Environment ready"
"""

[profile]
common = """
  alias dev="npm run dev"
"""

[services]
postgres.command = "postgres -D $FLOX_ENV_CACHE/pgdata -k $FLOX_ENV_CACHE"

[options]
systems = ["x86_64-linux", "aarch64-linux", "x86_64-darwin", "aarch64-darwin"]
```

## 4. Package patterns

Basic: `nodejs.pkg-path = "nodejs"`, `python.pkg-path = "python311"`,
`rustup.pkg-path = "rustup"` — the left side is your local name, `pkg-path`
is the catalogue path. Version pinning: `nodejs.version = "^20.0"` (semver
range, latest 20.x) or exact `postgres.version = "16.2"`; pin where drift
changes behaviour (compiler, database major), float patch levels elsewhere.
Platform restriction with `systems`: Linux-only tools (`valgrind` on
`x86_64-linux`/`aarch64-linux`), macOS frameworks
(`darwin.apple_sdk.frameworks.Security` on the darwin pair), GNU tools on
macOS where BSD defaults differ (`coreutils` on darwin). File conflicts
(two packages shipping the same binary): `priority`, lower wins — e.g. gcc
`priority = 3` beats clang `priority = 5`. Version resolution together:
`pkg-group` — python and `python311Packages.pip` in group `python-stack`
resolve as a unit; compilers/libraries/build groups likewise in C/C++.

## 5. Language recipes

Python + uv: install `python311` and `uv`; vars `UV_CACHE_DIR` and
`PIP_CACHE_DIR` under `$FLOX_ENV_CACHE`; hook creates the venv in the cache
if missing (`uv venv "$venv" --python python3`), sources it if present, and
installs `requirements.txt` once behind a `.deps_installed` flag file.
Division of labour: Flox owns interpreter + system libs, uv owns the venv.
Node: pin `nodejs` `^20.0` (match CI); hook runs `npm install --silent` only
when `package.json` exists and `node_modules` does not. Rust: `rustup` +
`pkg-config` + `openssl`; vars `RUSTUP_HOME`/`CARGO_HOME` in the cache;
profile prepends `$CARGO_HOME/bin` to `PATH`. Go: `go`, `gopls`, `delve`;
`GOPATH`/`GOBIN` in the cache; profile prepends `$GOBIN`. C/C++: `gcc13` in
group `compilers`, plus `gcc-unwrapped` in group `libraries` — gcc alone
does not expose libstdc++ headers — `cmake` + `gnumake` in group `build`,
`gdb` restricted to Linux systems. Prove header exposure with a compile
test, not by assumption.

## 6. Hooks vs profile

Hooks (`[hook] on-activate`) run non-interactively on every activation:
fast, idempotent, guarded (existence checks, flag files). Profile
(`[profile] common`) is sourced into the interactive shell: aliases and
functions the user types (`dev() { npm run dev; }`, `test() { npm run test
-- "$@"; }`). Rule of thumb: happens automatically → hook; user should be
able to type it → profile. Hook functions are not available in the
interactive shell, and profile code must not do setup work. Database
bootstrap shape: hook runs `initdb -D "$FLOX_ENV_CACHE/pgdata" --no-locale
--encoding=UTF8` only when the data directory is absent.

## 7. Anti-patterns

- Absolute paths (`PROJECT_DIR = "/home/alice/..."`) — use
  `$FLOX_ENV_PROJECT` and the other Flox variables.
- `exit` in hooks — kills the activating shell; `return 1` with a message.
- Secrets in `[vars]` — the manifest is committed; pass at runtime
  (`API_KEY=... flox activate`), reference external config, or use a secret
  manager. Non-secret defaults (local DATABASE_URL shape) are fine.
- Slow unguarded hooks — reinstalling dependencies every activation; guard
  with flag files/directory checks and delete the flag to force refresh.
- User commands defined in hooks instead of profile (unavailable later).
- Two sources of truth: setup docs still telling people to brew/apt install
  what Flox now owns.

## 8. Full-stack worked example (shape)

Python API + PostgreSQL + Redis: install `python311`, `uv`,
`postgresql_16`, `redis`, `jq`, `curl`; vars for uv cache, `DATABASE_URL`
(localhost Postgres), `REDIS_URL = "redis://localhost:6379"`; hook does
initdb-if-absent, venv create/activate, one-time requirements install;
profile defines `serve()` (uvicorn reload on 0.0.0.0:8000) and `migrate()`
(alembic upgrade head); `[services]` defines postgres (data dir + socket in
the cache) and redis (`redis-server --port 6379 --daemonize no`);
`[options] systems` lists all four platforms. Run with
`flox activate --start-services`. Verify: services accept connections,
migrations apply, tests pass, and a second activation is fast because every
hook step is guarded.

## 9. Sharing and composition

Git-native: commit `.flox/`; teammates clone and `flox activate` — identical
environment, no setup script. FloxHub for reusable bases: `flox push`, then
anyone activates with `flox activate -r owner/env-name`. Composition via
`[include]`: `base.floxhub = "myorg/python-base"` with project-specific
`[install]` additions layered on top (e.g. `python311Packages.fastapi`).
Keep bases small and versioned in practice: a base change ripples to every
including project, so treat it like a library release.

## 10. Agent / vibe-coding workflow

Agents can add tools without sudo, system pollution, or sandbox fights:
installs are user-space and project-scoped, different projects hold
different versions, every change lands in `manifest.toml` (reversible,
reviewable, committed), and the result reproduces for humans. Pattern:
`flox search jq` to verify existence, `flox install jq`, or for finer
control dump the manifest (`flox list -c > tmp`), edit `[install]`, apply
with `flox edit -f tmp`; then run through the environment:
`flox activate -- jq '.results[]' data.json`. Agent discipline: search
before installing, pin what you add when behaviour matters, never put
secrets in the manifest, and report manifest changes like code changes.

## 11. Debugging

```bash
flox list -c                     # raw manifest — what is actually declared
flox activate -- which python    # which binary resolves (must be $FLOX_ENV)
flox activate -- env | grep FLOX # Flox variables in effect
flox search <package> --all      # broader search; search is case-sensitive
```

Common issues: package not found → case-sensitive search, try `--all` and
`flox show`; file conflicts → `priority` on the winner; hook failures →
`return` not `exit`, guard cache paths (`${FLOX_ENV_CACHE:-}`); stale
dependencies → delete `$FLOX_ENV_CACHE/.deps_installed`; wrong binary →
a global install shadows the environment, check `which` inside activation;
macOS trying to build Linux-only packages → missing `systems` guard.
Deeper lanes exist in the Flox plugin skills (general flox, floxify for
onboarding an existing repo by detecting runtimes/services/build tools,
flox-debug for catalogue resolution) — use them when available for CUDA/GPU,
builds/packaging, containers, or resolution mysteries.

## 12. Verification gate

- [ ] Manifest committed; no secrets, no absolute home paths.
- [ ] Versions pinned where drift hurts; platform guards on OS-specific
      packages; conflicts resolved with explicit priority/groups.
- [ ] Hooks fast, idempotent, non-interactive, `return` not `exit`;
      user commands in profile.
- [ ] Services defined with cache-local data dirs; start-services verified.
- [ ] Clean-shell (ideally clean-machine/container) activation on each target
      platform; build + tests green inside; `which` resolves into Flox.
- [ ] Onboarding docs reduced to install Flox → clone → activate → test.
