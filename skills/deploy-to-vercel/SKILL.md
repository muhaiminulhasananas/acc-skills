---
name: deploy-to-vercel
description: "Use when the user asks to deploy, push live, ship a preview, or get a deployment link for an app or website on Vercel: runs a pre-deploy checklist, deploys through the Vercel connector, fetches the live URL to prove it returns 200, and rolls back on failure. Defaults to preview; production only on an explicit ask. Do NOT use for how-Vercel-works questions or non-Vercel hosts."
---

# Deploy to Vercel (Muse)

Deploy an app to Vercel from the conversation and hand back a live URL that has actually been checked — not a link the deploy command printed. Built from Vercel's own `deploy-to-vercel` skill (vercel-labs/agent-skills, v4.0.0), rebuilt for Muse: the original is a CLI script that never verifies the URL it returns; this version deploys through Muse's Vercel connector, gates on a real fetch of the live URL, and has a defined failure path with rollback.

## When to use

- The user asks to deploy, push live, ship, or "give me the link" for an app or site.
- The user asks for a preview deployment, a production deployment, or to redeploy after a fix.
- The user reports a Vercel deployment failed or the live site is down.

## When NOT to use

- The user only asks how Vercel works, what a deployment costs, or whether to use Vercel — answer directly, or use `search_vercel_documentation` for one fact.
- The app lives somewhere else (Netlify, a VPS, Replit) — this skill is Vercel-only.
- The user asked for a local build or a code change with no deploy — do that work first, then deploy only if asked.

## Standing rules

- **Preview by default.** Deploy as preview unless the user explicitly asks for production. Say which one you are doing before you start.
- **Never claim a URL is live until the verify phase fetched it and got HTTP 200.** A deployment ID, a build log saying "Ready", or a URL the deploy command printed is not proof.
- **Never put a secret in chat.** Environment variable values (Supabase keys, API keys, tokens) are set through the connector and never echoed back, pasted into messages, or written into skill files. If the user pastes a secret in chat, use it once for the connector call and never repeat it.
- **Approval before outward action.** Git push, production deploy, domain purchase, and any change to a live production project need the user's explicit approval for that run. A preview deploy of the project they named is covered by the deploy request itself.
- **Domains and purchases charge immediately and are non-refundable.** Get a quote first (`get_domain_price` / `get_purchase_quote`), show it, and wait for explicit approval. Never infer confirmation.
- **No token discipline shortcuts.** Never ask for a Vercel token, password, or API key in chat. The Vercel connector signs in through its own page; if it is not connected, share only the `connect_url` from `authorize-url`.
- **Budgets are hard stops.** Deploy retries: max 2. Status polls: max 10. Live-URL fetches: max 3. When a budget is spent, stop and report — never retry endlessly.

## The tools (Muse)

The Vercel connector is the primary path — read `/opt/hatch/connectors/vercel/CONNECTOR.md` first. Its CLI is `/opt/hatch/bin/vercel`:

```text
/opt/hatch/bin/vercel status
/opt/hatch/bin/vercel list-tools
/opt/hatch/bin/vercel call-tool --name <tool> --arguments-json '<JSON object>'
```

Always build arguments from the **live** `list-tools` schema for the run — Vercel adds and renames tools, and the connector doc's list is a guide, not a contract. The tools this skill relies on (confirm each exists in `list-tools` before calling it):

| Need | Tool |
|---|---|
| Connection state | `status` |
| Team / project resolution | `list_teams`, `list_projects`, `get_project` |
| Deploy | `create_deployment` (deployment definition under `requestBody`), `create_project` |
| Env vars | `create_project_env`, `edit_project_env` (writes); `get_project_env`, `filter_project_envs` (reads — preflight checks the configured set with these, never by guessing) |
| Status / logs | `list_deployments`, `get_deployment`, `list_deployment_events`, `get_runtime_logs`, `get_runtime_errors` |
| Rollback / promote | `request_rollback`, `request_promote` |
| Domains | `add_project_domain`, `assign_alias`, `get_domain_price`, `get_purchase_quote` |
| Docs, not guesses | `search_vercel_documentation` |

**Fallback only:** if the connector cannot do a step the deploy needs (e.g. deploying a local folder with no git remote and no connector path), use the Vercel CLI through `muse.exec` (`vercel deploy -y --no-wait`, `vercel inspect <url>`) — and say plainly in the report that the CLI path was used, because its auth state is separate from the connector's. Never install the CLI globally without asking; `npx vercel@latest` is the no-install route.

## Phases — one subagent per phase

Dispatch with `subagent.spawn`, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases run in order; each phase's return is verified before the next starts. A subagent's "success" report is never evidence on its own — check the connector output and the live URL yourself before telling the user it is live.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Preflight | `skills/preflight/SKILL.md` | Connection check, team/project resolution, build config, env-var checklist, git/link state — returns a go / no-go and the exact deploy method |
| 2. Deploy | `skills/deploy/SKILL.md` | Executes the chosen method (connector deploy, git push, or CLI fallback), returns deployment ID + URL + status |
| 3. Verify | `skills/verify/SKILL.md` | Polls to READY, fetches the live URL (must return 200), checks the key route — the gate that decides whether the URL may be reported |
| 4. Recover | `skills/recover/SKILL.md` | Only on failure: reads build/runtime logs, diagnoses, fixes what is safely fixable, rolls back if production broke — max 2 retries, then stop and report |

## Effort tiers — scale to the request

| Tier | When | Phases |
|---|---|---|
| dry-run | The user asks "is this ready to deploy?", "check before I deploy", or wants a pre-deploy review with no deploy request | Preflight (full: connection, team/project, build config, packaging script, local build simulation, env-var audit) → written deploy plan → **STOP at the deploy gate**. Phases 2–4 never run from a dry-run. |
| quick | Redeploy of a project that deployed fine before, nothing changed in config or env vars | Preflight (light: connection + project resolve only) → Deploy → Verify |
| standard | The default: first deploy of a project, or anything changed since the last deploy | All 4 phases; recover only on failure |
| production | User explicitly asked for production | Standard, plus: confirm the target branch and the env-var set for production in chat before deploying, and verify the production domain as well as the deployment URL |

Never run a production tier on a preview request. Never present a quick tier as a fully checked deploy — say which checks were skipped.

## The deploy gate

A dry-run proves everything except the deploy itself, and then it stops. The gate between "ready" and "deployed" is the user's explicit go-ahead for that run:

- **A dry-run never becomes a deploy on its own.** "Ready to deploy" in a dry-run report means the checks passed — it is not permission. Phase 2 starts only when the user says, for that run, "deploy as preview" or "deploy to production".
- **The deploy phase re-checks the gate.** If the run began as a dry-run, the deploy sub-skill stops unless a fresh deploy instruction arrived after the dry-run report. A dry-run report from an earlier turn is not a deploy approval.
- **The gate is written down.** Every dry-run report ends with a `Deploy gate:` line — `awaiting user go-ahead` — plus the exact words that would open it ("deploy as preview" / "deploy to production"). Every deploy report records which instruction opened the gate and when.
- **Production needs its own words.** "Deploy it" after a dry-run opens a preview deploy only. Production still needs the word "production" in the go-ahead, plus the production-tier confirmation in chat.

## Worked example

**ShopExample web app, first deploy.** User: "deploy ShopExample to Vercel". Preflight checks the Vercel connection, resolves the team and the ShopExample project (creates it if missing), reads the framework/build settings, and finds the Supabase URL and anon key are missing for production — returns no-go with the two missing names, and asks the user to supply the values (he pastes them once; they are set via `create_project_env` and never echoed). Deploy runs `create_deployment` as preview. Verify polls `get_deployment` to READY, fetches the live URL with `browser.open`, gets 200 on `/` and the app shell loads — the URL is reported with the time it was checked. If the build had failed on a missing env var, recover reads `list_deployment_events`, names the exact missing variable, and retries once after it is set.

**Dry-run on the ShopExample home screen (no deploy).** User: "check whether the ShopExample home screen is ready to deploy — do not deploy it". Preflight runs the full dry-run path: connection check (connected, account `example-team`), the packaging script `scripts/dry_run_check.py` on the deploy folder (catches that the file is `shop-example-home-screen.html`, not `index.html`, and that the `design-rationale.md` link breaks unless the `.md` ships alongside), env-var scan (none needed — static page, no JavaScript), and `list_projects` — which returns HTTP 403 for the `shop-example` team scope, a blocker the script cannot clear. The report returns NO-GO with the three blockers, the exact fix for each, and `Deploy gate: awaiting user go-ahead`. Nothing is deployed, no project is created, no auth state is changed. The 403 is recorded as a `team-scope-auth` blocker (see preflight step 3): the error text names an `authorize_team_access` tool that the connector does not advertise, so the fix is for the user to re-authenticate the Vercel connection with the team scope, after which preflight is re-run — only a successful `list_projects` re-run clears it.

**Quick redeploy after a fix.** User: "redeploy, I fixed the checkout bug". Preflight runs the light path — connection plus project resolve, env-var set unchanged — and returns go with method `git-push`. Deploy commits the fix and pushes to the preview branch with the user's approval; the newest deployment for that commit is recorded. Verify polls to READY and fetches the preview URL: 200 on `/` and the checkout page loads. The URL is reported with the fetch time. If the fetch had returned the Vercel error page instead, recover reads `get_runtime_errors`, quotes the failing route, and reports the exact error with no further deploy attempts until the code is fixed.

## Rules that never bend

- A URL is reported as live only after the verify phase fetched it and got 200. "Deployment created" is not "live".
- A failed or timed-out write is checked before any retry — the first attempt may have completed. Never deploy twice blindly.
- Production is never the default and never inferred from "make it live" — "live" means a preview URL unless the user said the word production.
- If the Vercel connection is missing, stop at preflight and share the connect link. Do not improvise another deploy route without telling the user.
- Say what was not checked. Every report ends with the deployment ID, the URL, the time it was verified, and what was skipped (if anything).
