---
name: wrangler
description: "Use when the user asks for Wrangler or a Worker task in a project that already has a wrangler.jsonc, wrangler.json, or wrangler.toml file — local dev, Previews, deployment, bindings, secrets, and resource management. Do NOT use for a new project or a project with no Wrangler config (use the cf CLI instead), and do NOT use as a default deployment path — the user's stack is Vercel + Supabase."
---

# Wrangler (Muse)

Build, run, and deploy Cloudflare Workers with the Wrangler CLI — one phase at a time, one dedicated agent per phase, with a deterministic method underneath.

**Honest stack note — read this first.** Wrangler and Cloudflare Workers are **outside the user's stack**. The user deploys on **Vercel + Supabase**; that is the default for every new project (ShopExample, ExampleApp web work, anything new). This skill is a **reference/design skill** for when Cloudflare work actually comes up — an existing Worker project, a migration question, a client or collaborator repo that already runs on Workers — not a reason to move anything to Workers. Never propose migrating a Vercel + Supabase project to Workers unasked, and never add Wrangler to a project that has no Wrangler config.

This skill is built from Cloudflare's own `wrangler` skill in `cloudflare/skills` (read in full 2026-11-16), rebuilt as a Muse-native multi-agent skill. What it keeps from the original: route new projects to `cf`, pin to the project's Wrangler version, retrieve current docs before writing any command, keep secrets out of chat/logs/arguments. What it adds: a phased method with fixed budgets and return schemas, verification gates, Muse's real tools, and the user's own context and safety rules.

## When to use

- The project has `wrangler.jsonc`, `wrangler.json`, or `wrangler.toml` (and no `cloudflare.config.ts`), and the user wants local dev, a deploy, a Preview, a binding, a secret, or troubleshooting.
- The user explicitly asks for Wrangler or a Worker task in such a project.
- The user asks whether something should move to Workers, or how a Vercel feature maps to Workers (research-only answer; no migration without explicit approval).

## When NOT to use

- A new project, a project with `cloudflare.config.ts`, or a project with no Cloudflare configuration — use the Cloudflare CLI (`cf`) instead; load the `cf-cli` skill if installed, or follow [Use cf with coding agents](https://developers.cloudflare.com/cf/agents/index.md). **Do not add Wrangler to those projects.**
- Any new deployment for the user's own projects — default is Vercel + Supabase.
- A single quick fact about Wrangler — answer with `browser.search` / `browser.open` directly, no phase dispatch.

## Phases — one subagent per phase

Dispatch one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the files and command output on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Inspect | `skills/inspect/SKILL.md` | Read the project: package manager, pinned Wrangler version, scripts, framework, config file, target account / Worker / environment / resource |
| 2. Docs | `skills/docs/SKILL.md` | Retrieve the current docs, `wrangler --help`, and config schema for the exact task — never write a command from memory |
| 3. Apply | `skills/apply/SKILL.md` | Make the change: config, bindings, secrets, environments, Previews, deploy — through the project's own scripts and pinned version |
| 4. Validate | `skills/validate/SKILL.md` | Regenerate types, dry-run, run the project's checks, verify the requested behaviour, report what changed and what is still unproven |

Small tasks (one command, e.g. `wrangler whoami` or `wrangler --help`) skip phases 2–4 and run directly after a quick inspect. Never run the full four phases for something one command answers.

## Worked examples

**Example 1 — deploy a Preview for a branch.** User: "Deploy a Preview of this Worker for my `checkout-fix` branch." Inspect finds `wrangler.jsonc`, Wrangler 4.140.0 pinned, top-level Worker `shop-api`, no `--env`. Docs retrieves the Previews configuration page and confirms the `previews` block placement and that Preview resources are isolated. Apply runs the Preview deploy through the project's deploy script and returns a Preview URL — and tells the user the URL is public unless access controls are configured. Validate hits the Preview URL, confirms the checkout endpoint responds on the branch code, and reports `verdict: done` with the URL and the docs used.

**Example 2 — add a KV binding and a secret.** User: "Add a KV namespace binding called `SESSIONS` and set the `SESSION_SECRET` for staging." Inspect finds the `staging` environment in `wrangler.toml` and the KV namespace id from the dashboard. Docs retrieves the configuration reference (binding syntax for the pinned version) and the secrets page. Apply adds the binding to the `staging` environment block only (not top-level, so production is untouched), then sets the secret via the interactive `wrangler secret put --env staging` flow — the value never appears in chat, arguments, or logs. Validate runs `wrangler types`, the project typecheck, and a `wrangler deploy --dry-run --env staging`, then reports what changed, the target (`staging`), and that the secret is set by behaviour (a staging request succeeds) without printing its value.

## Rules that never bend

- **Docs before commands.** CLI flags and config fields change; do not rely on memorized examples. Every command or config field must trace to the project's installed `wrangler --help`, `wrangler/config-schema.json`, or a Cloudflare docs page fetched for this task. If retrieval is unavailable, state the gap and use local evidence — never invent syntax.
- **The project's version, not the newest.** Run commands through the project's scripts or package manager so they use its local Wrangler. Do not silently upgrade Wrangler to match current docs. If a required feature needs an upgrade, make that dependency explicit and get approval first.
- **Know the target before any remote command.** Account, Worker, environment, and resource — and for data operations, whether the target is local or remote. A locally running Worker can still touch real resources; check the selected bindings before testing writes.
- **Secrets never appear in chat, command arguments, source code, or logs.** Use the documented interactive input or protected file/stdin mechanism. Local secret files must be git-ignored and are not automatically uploaded as deployed secrets. Never ask the user to paste a token or secret value into chat. The `wrangler login` OAuth flow does not support granular authorization; use an account-owned API token when granular access is required — and the user connects/signs in themselves.
- **Deploy-adjacent commands are deployments.** `wrangler secret put` / `secret delete` create a version and deploy immediately. Use the documented `wrangler versions secret` workflow when the change must be staged. Rollbacks do not roll back connected resources or their data — check the [rollback limitations](https://developers.cloudflare.com/workers/versions-and-deployments/rollbacks/index.md) first.
- **Previews are public by default.** Preview URLs are public unless access controls are configured — tell the user, then let them decide whether to protect them. Never allow writes to production resources from a Preview unless the user explicitly intends to share them.
- **No outward action without approval.** Deploying, deleting, or changing a remote resource is an outward action: confirm the exact target (account, Worker, environment) with the user first when the task did not already name it. Never deploy to production on an ambiguous target.
- **Never claim what wasn't run or seen.** A successful dry run checks build and packaging; it does not prove remote resources or runtime behaviour work. Report checks performed, and any unresolved validation gaps, separately.
- **Token discipline.** Fixed budgets per phase (see sub-skills). Never pad work, never fake results, never retry endlessly — an explicit stop condition ends the attempt and the report says what was tried.

## Return contract

Every run ends with: what changed (files, config, commands run), the target environment, checks performed and their results, docs used (with links), and unresolved validation gaps. If nothing was changed, say so plainly and say what was checked instead.

## Skill feedback

If the user reports this skill gave incorrect or outdated guidance, or is missing information, read `references/skill-feedback.md` — draft only, and post nothing until the user has seen the exact title and body and approved it.
