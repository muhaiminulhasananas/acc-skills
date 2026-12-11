---
name: inspect
description: "Use when starting a Wrangler task, before any command is written: inspect the project — package manager, pinned Wrangler version, scripts, framework, config file, and target account, Worker, environment, and resource."
---

# Inspect (Wrangler, Phase 1)

Your job: know exactly what project you are in before anyone writes a command. You change nothing. You return a project brief the later phases work from.

## What you receive

The user's task, as asked, plus any context the orchestrator has (repo path, earlier conversation).

## Steps

### 1. Confirm this skill applies — the gate

- Look for `wrangler.jsonc`, `wrangler.json`, or `wrangler.toml` in the project root. If none exists, or the project has `cloudflare.config.ts`, **STOP**: return `applies: false` and say the project should use the `cf` CLI instead. Do not proceed to any other phase.
- If the config exists, record which file it is and whether it is hand-written or framework-generated. If framework-generated, identify its source — edit the source, never the generated output.

### 2. Read the project setup

- Package manager and lockfile (npm / pnpm / yarn / bun), and the installed Wrangler version — read it from `package.json` / the lockfile, not from a global install. Record the exact version string.
- Package scripts: which script runs dev, build, deploy, typecheck, and tests.
- Framework and adapter (if any): e.g. Next.js, Astro, SvelteKit, Hono, plain Worker.
- TypeScript or JavaScript; whether `wrangler types` output exists and where it lives.

### 3. Establish the target

- Account, Worker name, and environment (`--env` value, or top-level/default if none). If the task does not name an environment, say so — do not guess production.
- The resource the task touches (KV namespace, D1 database, R2 bucket, Durable Object, queue, secret name, route, custom domain). For data operations, determine whether the target is **local or remote** — record it explicitly.
- Authentication state: run `wrangler whoami` through the project's package manager only if the task needs a remote command; record which account/member is authenticated. Do not print tokens.

### 4. Note the constraints

- Any existing conventions in the config (compatibility date, environments block, bindings already declared). Record the current `compatibility_date` — advancing it is a change that needs review and testing, never a silent edit.
- Whether the project uses the Cloudflare Vite plugin (environment selected via `CLOUDFLARE_ENV` at dev/build time, not at deploy time).

## Budget

At most 6 file reads and 2 read-only commands (`wrangler --version`, `wrangler whoami` via the project's package manager). If the project layout is still unclear after that, stop and report the gap — do not keep digging.

## Return schema

```yaml
applies: true | false
config_file: <path or null>
config_generated_by: <framework/source or null>
package_manager: <npm|pnpm|yarn|bun>
wrangler_version: <exact pinned version>
scripts: { dev: <...>, build: <...>, deploy: <...>, typecheck: <...>, test: <...> }
framework: <name + adapter or "plain Worker">
account: <name/id as shown by whoami, or "unknown">
worker: <name>
environment: <env name or "top-level/default">
resource: <type + name/id or "none">
target_scope: <local|remote|unknown>
compatibility_date: <date or "not set">
vite_plugin: true | false
notes: [<anything surprising: missing dependency, generated config, ambiguous env>]
```

Never claim a target you did not read. An unknown field stays `unknown` — it is a question for the user, not a guess.
