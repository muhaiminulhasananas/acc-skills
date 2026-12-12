---
name: bun-runtime
description: Choose, adopt, or debug Bun as JavaScript/TypeScript runtime, package manager, bundler, and test runner — Node migration, lockfile and workspace handling, built-in APIs, CI testing options, and hosted deployment configuration. Use when evaluating Bun versus Node or fixing Bun-specific behaviour.
---

# Bun Runtime

Bun is one toolchain doing four jobs — runtime, package manager, bundler/transpiler, test runner — with speed as the headline. The engineering question is rarely "is it fast" but "where does its Node compatibility end for *this* dependency set".

## Choosing Bun vs Node

Prefer Bun for: new JS/TS projects, script-heavy repos where install/startup time hurts, single-toolchain setups, TypeScript run without a build step. Prefer Node for: maximum ecosystem compatibility, native addons or tooling that assumes Node internals, and environments where Bun isn't a supported runtime. Compatibility is high but not total — less-common `node:` internals and Node-specific package tricks can fail, so verify against your actual dependencies before committing production to it.

Check `bun --version` before trusting any flag name; the CLI evolves quickly and guidance ages. Treat version-specific claims (including in this skill) as hypotheses to confirm against the installed binary's `--help` and current docs.

## Migration path from Node

1. `bun install` in place of npm/yarn/pnpm install; review the generated lockfile. Current Bun writes text `bun.lock`; older `bun.lockb` (binary) is still read for migration — commit the lockfile either way, and use `bun install --frozen-lockfile` in CI/deploys for reproducibility.
2. `bun run <script>` for package scripts; `bun <file.ts>` / `bun run <file>` to execute directly; `bun x <pkg>` for one-off binaries.
3. Run the full test suite and a production build under Bun; triage failures into "our bug", "missing Node API", "native addon" before working around any of them.
4. Keep Node runnable until Bun has survived CI and a deploy — dual-running during migration is cheap insurance.

## Package management notes

- `bun add/remove/update`, `bun outdated`, `bun dedupe`, `bun prune` cover routine hygiene. `bun pm ls` lists resolved versions from the lockfile (add `--all` for transitive); it does not verify installed file integrity.
- `bun audit` checks registry advisories from lockfile name/versions without modifying anything — but it sends package metadata to the registry, so think before running it on private/scoped packages, and note scoped registries without an advisory endpoint are skipped silently. `bun audit fix` is a modifying install (lockfile, packages, possibly lifecycle scripts) — review it like one.
- Workspaces: root `workspaces` array in `package.json`, as with npm/yarn; run per-package scripts with `bun run --filter <name> <script>`.

## Built-in APIs worth reaching for

Before adding a dependency, check: `Bun.file`/`Bun.write` for file I/O, `Bun.serve` for HTTP/WebSocket servers, `bun:sqlite` for embedded SQLite, and Bun's SQL/Redis/S3 clients for those services. Prefer them where they fit — fewer dependencies, tuned performance — but weigh lock-in: code written against Bun-only APIs no longer runs on Node, which matters if dual-running is your safety net.

```ts
const data = await Bun.file("config.json").json();
Bun.serve({ port: 3000, fetch: () => new Response("ok") });
```

## Testing

`bun test` uses a Jest-like API (`bun:test`). Useful CI levers, version permitting: `--changed` for affected tests, `--isolate` for fresh globals per file (not a security/process sandbox), `--parallel` for worker processes (enables isolation), `--shard` to split across CI machines, and timing files to balance shards. Confirm flag availability in your version before wiring CI around them.

## Deployment

Where the host supports a Bun runtime (for example Vercel via `bunVersion` in `vercel.json`), pin the major/minor line you tested, build with `bun run build` or `bun build`, and install frozen. Re-verify after any runtime version bump — a minor Bun upgrade is a runtime change, not a patch.

## Verification gate

- [ ] `bun --version` recorded; flags used exist in that version
- [ ] Full tests + build pass under Bun; Node fallback status known
- [ ] Lockfile committed; CI installs frozen
- [ ] Bun-only APIs adopted deliberately, with lock-in noted

## Pitfalls

Assuming 100% Node compatibility; uncommitted or mixed lockfiles (two managers writing alternately); audit-fix treated as read-only; Bun-only APIs sprinkled through shared libraries; quoting install-speed claims without measuring your repo.

Deep dive: [references/deep-dive.md](references/deep-dive.md) — detail checklist, worked examples, decision tables, verification.
