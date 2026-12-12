# Bun runtime deep dive: version facts, commands, test options

## Detail checklist (all must be handled)

1. Bun = runtime + package manager + bundler/transpiler + test runner in
   one toolchain. Prefer for new JS/TS, install/run speed, single-toolchain
   setups, supported hosted Bun runtimes; prefer Node for maximum ecosystem
   compatibility, legacy Node-assuming tooling, known-broken dependencies.
2. Version baseline: guidance targets Bun 1.4.x; check `bun --version`
   before relying on flag names — CLI flags change between releases.
3. Runtime: Node-compatible, JavaScriptCore-based; 1.4 runtime implemented
   in Rust (migrated from Zig). Not 100% Node-compatible: some native
   addons, less-common `node:` internals, Node-internals-dependent packages
   can fail — verify before production dependence.
4. Lockfile: text `bun.lock` by default now; older binary `bun.lockb` still
   read for migration; commit the lockfile; frozen installs in CI/deploy.
5. Migration: `bun script.js` / `bun run script.js`, `bun install`,
   `bun run` for package scripts, `bun x` for npx-style one-offs; Node
   built-ins supported, Bun APIs preferred where they exist.
6. Package commands and their exact semantics (below), workspaces, audit
   caveats.
7. Built-in APIs before new dependencies (below), with lock-in weighed.
8. Hosting: pin runtime version where supported (e.g. Vercel
   `bunVersion: "1.4.x"` in `vercel.json`); build/install commands frozen.
9. Test runner options and their limits (below); TypeScript runs natively.

## Package management semantics

`bun add/remove/update [pkg]`, `bun outdated` for stale deps. `bun pm ls`
lists resolved versions from the lockfile (`--all` adds transitive) — it is
not an integrity check of installed contents. `bun audit` queries registry
advisories using lockfile names/versions without modifying `package.json`,
`bun.lock`, or `node_modules`; it sends package metadata, so review
destinations before running on private packages, and scoped registries
without an advisory endpoint are skipped without affecting exit code.
`bun audit fix` **does** upgrade/install — lockfile, packages, possibly
direct pins and lifecycle scripts change; review as a modifying install.
`bun dedupe` collapses duplicates; `bun prune` removes unreferenced
packages. Monorepos: root `workspaces` array (npm/yarn convention);
`bun run --filter <pkg-name> <script>` targets one workspace. Never let two
package managers alternately rewrite lockfiles in one repo.

## Built-in APIs

`Bun.file`/`Bun.write` file I/O, `bun:sqlite` embedded SQLite, `Bun.serve`
HTTP/WebSocket, `Bun.sql` SQL databases, `Bun.redis`, `Bun.S3Client`
S3-compatible storage. Example shape: `await Bun.file("package.json")
.json()`; `Bun.serve({ port: 3000, fetch(req) { return new Response("ok") } })`.
Adopt deliberately: Bun-only APIs end Node dual-running, which may be your
migration safety net.

## Run, env, test

```bash
bun install                 # creates/updates bun.lock
bun run dev                 # package script
bun run src/index.ts        # or: bun src/index.ts
bun run --env-file=.env dev
FOO=bar bun run script.ts
bun test; bun test --watch
```

Tests use a Jest-like API from `bun:test` (`expect`, `test`). CI options in
1.4 (verify in your version): `--changed[=<ref>]` affected tests,
`--isolate` fresh JS global per file in-process (cleans documented per-file
resources; **not** a process/security sandbox), `--parallel[=<n>]` worker
processes (enables isolate), `--shard=<n>/<count>` CI partitioning,
`--timings=<file>` prior durations for scheduling with `--update-timings`
recording them, e.g. `bun test --parallel --timings=./test-timings.json
--update-timings`. Check help/docs before choosing timing-file paths in
multi-shard workflows — shards writing one file race.

## Decision table and verification

| Signal | Lean |
|---|---|
| Native addon fails to load | Node, or isolate that service |
| Script-heavy repo, slow installs | Bun, measure before/after |
| Shared library consumed by Node apps | Node-compatible APIs only |
| Host pins Bun runtime version | Test on exactly that line |

Verify: version recorded; full tests + production build under Bun; frozen
install from clean checkout; audit-fix diffs reviewed; deploy smoke test on
the pinned runtime; Node fallback status explicitly known, not assumed.
References: bun.com blog/docs (1.4 notes, audit, SQL/Redis/S3), Vercel Bun
runtime docs — re-check at implementation time.
