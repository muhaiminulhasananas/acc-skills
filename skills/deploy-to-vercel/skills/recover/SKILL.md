---
name: recover
description: "Use only when a Vercel deploy fails or the live check fails: read build and runtime logs, diagnose the exact cause, fix what is safely fixable, retry within budget, or roll back a broken production deploy. Run after deploy or verify fails — never as a first phase."
---

# Recover (Deploy to Vercel, Phase 4)

Your job: find out exactly why the deploy failed, fix it if the fix is safe and within your authority, or roll back — and know when to stop and hand the problem to the user. You run only on failure, never as a first phase.

## What you receive

The failure: which phase failed (deploy or verify), deployment ID, URL, exact error text or last status, polls/fetches used, and the runtime-error lines verify collected (if any).

## Steps

### 1. Read the logs before guessing

- Build failure: `list_deployment_events` for the deployment ID — read the build output, find the first failing command and its error lines.
- Runtime failure (deploy is READY but the fetch failed or the page is wrong): `get_runtime_logs` and `get_runtime_errors`.
- Quote the exact error lines in your return. A diagnosis without a quoted error is a guess — say so if the logs show nothing.
- If the error is unclear, use `search_vercel_documentation` for the exact error text rather than guessing a fix.

### 2. Diagnose — name the cause in one of these buckets

| Cause | Signal |
|---|---|
| Missing env var | Build or runtime error naming a variable (`process.env.X is undefined`, Supabase client init failure) |
| Bad build config | Wrong framework, build command, output directory, or root directory |
| Dependency / lockfile | Install failure, version conflict, missing package |
| Code error | Type error, import error, or a route that throws at build/render time |
| Platform / quota | Vercel-side error, usage limit, or a protection setting blocking the deploy |
| Unknown | Logs show nothing decisive — say so plainly, do not invent a cause |

### 3. Fix only what is safely fixable

- **Safe without asking:** a missing env var whose name is known (ask the user for the value; set it via `create_project_env` / `edit_project_env`; never echo it), a wrong output directory or build command that preflight already recorded as the intended value.
- **Needs the user:** any code change, any dependency change, any change to production settings, any domain or DNS change. Propose the exact fix and wait — do not apply it.
- **Never:** edit the user's code silently to make a deploy pass, delete anything, or change a production project's settings as a "fix".

### 4. Retry — within budget, then stop

- After a safe fix, re-run preflight's checks for the changed item only, then redeploy (deploy phase) and re-verify (verify phase).
- **Budget: max 2 deploy retries total across the whole run** (the original attempt plus the retries already used count against this). When the budget is spent, stop — no third retry, no alternate-method improvisation.
- A failed or timed-out retry is checked before any further attempt: `list_deployments` / `get_deployment` first, because the first attempt may have completed.

### 5. Roll back a broken production deploy

- If a production deployment made the live site worse (verify failed on the production URL/domain, or users are hitting errors), roll back: `request_rollback` to the last known-good deployment. Confirm the previous deployment ID from `list_deployments` before rolling back — never roll back to a guess.
- Rollback is for production only. A broken preview is left alone and reported — previews are disposable.
- After a rollback, re-verify the production URL (verify phase) and report the restored deployment ID.

## Return contract

Return exactly this, nothing else:

- **Diagnosis:** cause bucket + the exact quoted error lines that prove it, or `unknown` with what the logs did and did not show.
- **Fix applied:** what was changed (env-var names only, never values; config keys changed), or `none — needs the user`.
- **Retries used:** count against the 2-retry budget.
- **Outcome:** `recovered-live` (with the verified URL and fetch time) / `rolled-back` (with the restored deployment ID and its verification) / `still-failing` (with the exact error and the precise next step for the user).
- **Next step for the user:** the one concrete thing they must do (supply a value, fix a code error, check a dashboard setting) — or `none`.

## Rules

- Never retry endlessly. Two retries, then stop and report. A loop that keeps deploying the same broken code is worse than a clear failure report.
- Never change production settings, code, or dependencies as a silent fix. A fix the user did not approve is not a fix.
- Never report "recovered" without a fresh verify pass. A redeploy that was not fetched is not a recovery.
- If the cause is unknown, say so and give the user the exact log lines and the one question that would resolve it — do not dress a guess up as a diagnosis.
