---
name: deploy
description: "Use after preflight returns go: execute the chosen Vercel deploy method — connector create_deployment, git push, or CLI fallback — and return the deployment ID, URL, and status. Deploys only what preflight approved. Run after preflight, before verify."
---

# Deploy (Deploy to Vercel, Phase 2)

Your job: run the deploy preflight approved, exactly as approved, and return the deployment ID, the URL, and its status. You do not declare anything live — that is the verify phase's job.

## What you receive

Preflight's return: verdict `go`, team slug, project ID (or `to-create`), deploy method, env-var status, target (preview/production), target branch.

## Steps

### 1. Re-check the verdict

- If preflight said `no-go`, stop immediately. Do not deploy.
- **Re-check the deploy gate.** If the run began as a dry-run, stop unless a fresh deploy instruction ("deploy as preview" / "deploy to production") arrived after the dry-run report. A dry-run report that says "ready" is not an approval, and a dry-run report from an earlier turn never opens the gate.
- If the target is production, confirm the user explicitly asked for production in this run. "Make it live" is not production — that is a preview URL. If production was not explicit, deploy preview and say so.

### 2. Set missing env vars first (only those preflight listed)

- Use `create_project_env` for a new variable, `edit_project_env` to change one, scoped to the target environment (preview vs production — separate sets).
- Values come from the user or from the connector's own records. Never echo a value back, never write one into a file or a return. A value the user pasted in chat is used once for this call and never repeated.

### 3. Create the project if preflight said `to-create`

- `create_project` with the framework, build command, output directory, and root directory preflight recorded. Confirm the created project ID before continuing.

### 4. Deploy by the approved method

**Connector deploy (`connector-deploy` / `create-project-then-deploy`):**
- Build arguments from the live `list-tools` schema. The current `create_deployment` puts the deployment definition under `requestBody` — verify this in the live schema for this run, do not trust a remembered shape.
- Record the deployment ID and the URL the call returns. A URL at this point is a *candidate* URL, not a live one.

**Git push (`git-push`):**
- Ask the user before pushing if that approval has not already been given in this run. Never push without explicit approval.
- Commit only the changes the user asked to deploy, with a clear message (`deploy: <description>`). Push to the target branch preflight recorded. Non-production branches get preview deployments; the production branch gets a production deployment.
- Find the deployment with `list_deployments` for the project — take the newest entry for the pushed commit, never the newest entry overall. Record its ID and URL.

**CLI fallback (`cli-fallback`):**
- Only when preflight recorded that the connector cannot do this step. Use `vercel deploy [path] -y --no-wait` (add `--prod` only for an explicitly approved production deploy, `--scope <team-slug>` when a team was selected). `--no-wait` returns the URL immediately instead of blocking on the build.
- Say plainly in the return that the CLI path was used — its auth state is separate from the connector's.

### 5. Do not wait on the build here

- Deploy returns as soon as the deployment exists and its ID + URL are recorded. Polling to READY and fetching the URL belong to the verify phase.
- Exception: if the deploy call itself errors, record the exact error and hand off to recover — do not retry in this phase.

## Failure handling in this phase

- A failed or timed-out write is checked before any retry: run `list_deployments` / `get_deployment` first, because the first attempt may have completed. Never deploy twice blindly.
- **Retry budget: max 2 deploy attempts total in this phase** (the first attempt plus one retry). A second failure goes to recover with the exact errors — never a third attempt here.

## Return contract

Return exactly this, nothing else:

- **Deployment:** deployment ID, URL (labelled *candidate — not yet verified*), status as returned, method used (`connector-deploy` / `git-push` / `cli-fallback`), team slug, project ID, target (preview/production).
- **Env vars set:** names only, never values — or `none`.
- **Project created:** project ID, or `already existed`.
- **Errors:** exact error text for any failed attempt, and what was checked before retrying — or `none`.
- **Attempts used:** 1 or 2 of the 2-attempt budget.

## Rules

- Deploy only what preflight approved: same project, same method, same target. A change of method or target is a new preflight, not an improvisation.
- Never deploy to production on an inferred ask. Never push without approval given in this run.
- Never report the URL as live. The words in your return are "deployment created", never "live" or "working".
- Never put a secret, token, or env-var value in the return, in chat, or in a file.
