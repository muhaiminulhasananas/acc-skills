---
name: preflight
description: "Use before any Vercel deploy: check the Vercel connection, resolve team and project, verify build config and environment variables, and decide the deploy method. Returns a go / no-go with the exact method. Run first, before deploy."
---

# Preflight (Deploy to Vercel, Phase 1)

Your job: prove the deploy can succeed before anything is deployed. You deploy nothing. You return a verdict — go or no-go — with the exact method the deploy phase must use.

## What you receive

The project (name / path / repo), the target (preview or production), and anything the user already said about team, domain, or env vars.

## Steps

### 1. Check the Vercel connection (hard gate)

```text
/opt/hatch/bin/vercel status
```

- `auth_status` is `not_connected` → **no-go**. Return the `connect_url` from `authorize-url` and stop. Do not improvise another deploy route.
- Connected → continue. Note the account identity for the report.

### 2. Confirm the tools you need exist

Run `/opt/hatch/bin/vercel list-tools` and confirm the tools the deploy needs are advertised (`list_teams`, `list_projects`, `get_project`, `create_deployment`, `list_deployments`, `get_deployment`, plus `create_project_env` / `edit_project_env` if env vars must change). If a tool is missing, record it — the deploy phase must use the CLI fallback for that step, and the report must say so. Never call a tool that `list-tools` did not advertise.

### 3. Resolve team and project

- `list_teams` → if more than one team, return the list and ask the user to pick one. One team or a personal account: use it directly, no prompt.
- `list_projects` → find the project by name. If it exists, `get_project` and record: project ID, framework, build command, output directory, root directory, linked repo (if any).
- **HTTP 403 on `list_projects` (team-scope authorisation missing) → no-go, blocker class `team-scope-auth`.** Record the exact `scope`, `teamId`, operation, and `requestId` from the error. The error text names an `authorize_team_access` tool as its recovery — do not call it: that tool is not advertised by the connector (verified 2026-11-16: 177 tools in `list-tools`, zero authorize tools), so calling it fails. The fix belongs to the user: the user re-authenticates the Vercel connection with the team scope (Vercel dashboard / reconnect flow), then preflight is re-run. Only a successful `list_projects` re-run clears this blocker — never mark it cleared on a link or a promise. If the project actually lives under the personal account rather than the team, say so as an open question; never guess the scope.
- If the project does not exist: note `create_project` is needed, and record the framework and settings the user wants (ask only if they are not evident from the repo — `package.json` / framework files usually answer this).

### 4. Check the build configuration

Read the project source in the workspace (or the repo the user named): `package.json` scripts, framework config, `vercel.json` if present. Flag:

- No build script for a framework that needs one → no-go, needs a fix first.
- `vercel.json` settings that contradict the dashboard project settings → flag, dashboard wins unless the user says otherwise.
- Node version / runtime pinned in config vs what the project needs → flag.
- If unsure about a setting, use `search_vercel_documentation` — never guess Vercel config.

### 4b. Check the static packaging (run the dry-run script)

For every deploy — framework or static — run the deterministic checker on the exact folder that would be deployed:

```text
python3 <skill-dir>/scripts/dry_run_check.py <deploy-folder>
```

It proves, without deploying or contacting any service: the entry point exists (`index.html` at the folder root — a file named anything else serves at a deep URL, not `/`), every HTML file parses with 0 errors and 0 unclosed tags, every relative `href`/`src` resolves to a file inside the deploy folder, no drive-letter or `file://` references exist, no `.env` file (values) ships in the folder, and `vercel.json` is valid JSON when present. It also lists the env-var names the source needs (names only, never values).

- Any FAIL from the script is a **no-go** with the script's exact output quoted. Fix the folder (rename to `index.html`, ship the missing file alongside, remove the broken link), then re-run the script until it passes.
- Quote the script's SUMMARY line in the return. A preflight that skipped the script must say so and why — never claim packaging was checked without running it.

### 4c. Simulate the build locally (framework projects only)

If the project has a build script (`package.json` `scripts.build` or a framework build command), run it locally in the project directory before any deploy — a local build exercises the same install + build steps the Vercel build runs, with no outward action:

- Build passes → record the command, the duration, and the output directory it produced; the deploy may proceed.
- Build fails → **no-go** with the exact failing command and error lines. A build that fails locally fails on Vercel too; deploying it only moves the failure somewhere harder to diagnose.
- Static sites with no build script → record `local build: not applicable (static, no build script)`; the packaging script in step 4b is the whole file check.
- Never run a build that writes outside the project directory, and never run it with production secrets loaded — the build runs with the local environment only.

### 5. Check environment variables (the most common silent failure)

- List the env vars the app needs from its source (imports of `process.env.*`, `.env.example`, Supabase client init, Stripe keys). For the user's stack the usual set is the Supabase URL + anon key, and any Stripe publishable key the frontend uses.
- Compare against the project's configured env vars for the target environment (preview vs production — they are separate sets). Read the configured set with `get_project_env` / `filter_project_envs` (read-only tools) — never infer it from the source or from a previous deploy. Missing or placeholder values → **no-go** with the exact variable names listed.
- Never print a variable's value. Ask the user to supply missing values; they will be set with `create_project_env` / `edit_project_env` in the deploy phase and never echoed back.
- A secret the user pastes in chat is used once for the connector call and never repeated in any message, file, or return.

### 6. Decide the deploy method

| State | Method |
|---|---|
| Project exists in Vercel + linked git repo + user approves a push | Git push (deploy phase commits and pushes; Vercel builds from the push) |
| Project exists + no git remote, or user wants a direct deploy | Connector `create_deployment` |
| Project does not exist yet | `create_project` first, then `create_deployment` |
| Connector cannot do the step (tool missing from `list-tools`) | CLI fallback (`vercel deploy -y --no-wait`) — flag it explicitly |

Also record: target branch (for git push), whether the production branch is involved (production tier needs the extra confirmation in the main skill), and any custom domain to check after verify.

### 7. Quick tier shortcut

On a redeploy of a project that deployed fine before with no config or env changes, steps 4–5 reduce to: confirm the project still exists and the env-var set is unchanged. Say so in the return — never silently skip checks on a standard tier.

## Return contract

Return exactly this, nothing else:

- **Verdict:** `go` or `no-go`.
- **Connection:** account identity, or `not_connected` + `connect_url`.
- **Team / project:** team slug, project ID (or `to-create`), framework, build command, output directory, root directory, linked repo or `none`.
- **Deploy method:** one of `git-push` / `connector-deploy` / `create-project-then-deploy` / `cli-fallback`, with the reason.
- **Env vars:** required list, which are set for the target environment, which are missing (names only, never values). State which read tool confirmed the configured set (`get_project_env` / `filter_project_envs`).
- **Packaging:** the `dry_run_check.py` SUMMARY line, quoted, plus any FAIL detail — or `script not run` with the reason.
- **Local build:** command + result (`passed` / `failed` with the failing lines / `not applicable — static, no build script`).
- **Deploy gate:** `awaiting user go-ahead` on every dry-run return. On a standard/preview run, record the exact instruction that opened the gate (`deploy as preview` / `deploy to production`) and when it was given. A dry-run report from an earlier turn never opens the gate.
- **Blockers:** each no-go reason with what fixes it, or `none`.
- **Flags:** config contradictions, missing build script, multi-team choice needed, CLI fallback needed — or `none`.

## Rules

- Never deploy, push, create a project, or change an env var in this phase. Preflight only reads and decides.
- Never claim a variable is set when you only saw its name — confirm it exists for the target environment (preview vs production).
- A missing env var is a no-go, not a warning to deploy past. Deploying without it produces a build that fails later, in a harder place to diagnose.
- If the user cannot be asked a question (no team choice possible, missing info), return no-go with the exact question that must be answered — never guess a team or a project name.
