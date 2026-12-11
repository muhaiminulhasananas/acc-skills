---
name: docs
description: "Use after inspecting a Wrangler project, before writing any command or config: retrieve the current docs, wrangler --help output, and config schema for the exact task — never write Wrangler syntax from memory."
---

# Docs (Wrangler, Phase 2)

Your job: fetch the current, authoritative source for exactly what the task needs. You write no commands and change nothing. You return the retrieved evidence the apply phase will use.

## What you receive

The inspect phase's project brief (pinned Wrangler version, config file, target) plus the user's task.

## Steps

### 1. Start local — the project's own truth

- Run `wrangler --help` and `wrangler <command> --help` through the project's package manager for the command involved. Local help reflects the pinned version; docs reflect the latest.
- For config or binding edits, read the installed `wrangler/config-schema.json` (usually under `node_modules`). Use it to check whether a documented field exists in the project's version.
- If local help or schema contradicts the docs, **local wins** for this project — and the version gap goes in your return as a finding, not silently resolved.

### 2. Fetch the docs page for the exact task — one page, not the whole reference

Follow links to the specific command or product involved; avoid loading the entire reference. If a page has moved, rediscover it through the [Wrangler command index](https://developers.cloudflare.com/workers/wrangler/commands/index.md) or Cloudflare docs search.

| Task | Source |
| --- | --- |
| Discover commands and flags, including resource management, deployments, rollback, diagnostics | Project-local help + [command reference](https://developers.cloudflare.com/workers/wrangler/commands/index.md) |
| Edit config or add a binding | Installed schema + [configuration reference](https://developers.cloudflare.com/workers/wrangler/configuration/index.md) |
| Deploy a framework application | [Framework guides](https://developers.cloudflare.com/workers/framework-guides/index.md) — the guide for the project's existing framework and adapter |
| Migrate an application to Workers when requested | [Pages to Workers](https://developers.cloudflare.com/workers/static-assets/migration-guides/migrate-from-pages/index.md); [Vercel to Workers](https://developers.cloudflare.com/workers/static-assets/migration-guides/vercel-to-workers/index.md) |
| Configure staging or production | [Environments](https://developers.cloudflare.com/workers/wrangler/environments/index.md) |
| Set secrets locally, in CI, or on a deployed Worker | [Secrets](https://developers.cloudflare.com/workers/configuration/secrets/index.md) |
| Generate binding and runtime types | [TypeScript](https://developers.cloudflare.com/workers/languages/typescript/index.md) |
| Run locally or choose a testing approach | [Local development](https://developers.cloudflare.com/workers/local-development/index.md); [testing](https://developers.cloudflare.com/workers/testing/index.md) |
| Choose roles, scopes, or API token permissions | [Roles and permissions](https://developers.cloudflare.com/workers/authorization/index.md); [Workers roles and permissions](https://developers.cloudflare.com/workers/authorization/workers/index.md#wrangler) |
| Create or manage a branch or pull request environment | [Previews overview](https://developers.cloudflare.com/workers/previews/index.md); [get started](https://developers.cloudflare.com/workers/previews/get-started/index.md); [configuration](https://developers.cloudflare.com/workers/previews/configuration/index.md) |
| Decide whether Preview resources are isolated or shared | [Resources and isolation](https://developers.cloudflare.com/workers/previews/resources/index.md), including its current limitations |
| Configure Preview URLs, access, debugging, or CI | [Custom domains](https://developers.cloudflare.com/workers/previews/custom-domains/index.md); [test and debug](https://developers.cloudflare.com/workers/previews/test-and-debug/index.md); [examples](https://developers.cloudflare.com/workers/previews/examples/index.md) |
| Choose between Previews, Version URLs, and Wrangler environments | [Compare workflows](https://developers.cloudflare.com/workers/previews/compare-workflows/index.md) |
| Diagnose authentication or select an account | [General commands](https://developers.cloudflare.com/workers/wrangler/commands/general/index.md), including `whoami`; [authentication profiles](https://developers.cloudflare.com/workers/wrangler/profiles/index.md) |
| Deploy an unauthenticated prototype | [Claim deployments](https://developers.cloudflare.com/workers/platform/claim-deployments/index.md) for eligibility, expiry, and claim URL handling; use a permanent account for production or CI |

Use `browser.open` to fetch each page (copy URLs verbatim from this file or from tool results, never guess them). The Cloudflare MCP `docs` tool may be used instead if available.

### 3. Record version gaps explicitly

- If a required feature does not exist in the project's pinned version, record it as `needs_upgrade: <feature> requires Wrangler >= <version> (project has <version>)`. Do not upgrade; the orchestrator makes that dependency explicit and gets approval.
- If retrieval failed for any source, record it as a gap — state what was unavailable and what local evidence will be used instead. Never invent syntax to fill a gap.

## Budget

At most 3 local help/schema reads and 4 docs pages per task. If the exact page cannot be found after that, stop and report the gap.

## Return schema

```yaml
command_syntax: <exact command(s) with flags, as documented for the pinned version>
config_fields: [<field + value + source page, for each field the task needs>]
sources: [<URL + what was taken from it, one line each>]
version_gaps: [<feature + required version, or "none">]
retrieval_gaps: [<what could not be fetched, or "none">]
warnings: [<e.g. "secret put deploys immediately", "rollback does not roll back data">]
```

Every command and config field in your return must trace to one of the listed sources. An untraced line is not a finding — it is a guess, and it stays out.
