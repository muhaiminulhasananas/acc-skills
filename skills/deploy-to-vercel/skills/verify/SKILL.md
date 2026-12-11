---
name: verify
description: "Use after a Vercel deploy returns a URL: poll the deployment to READY, fetch the live URL and confirm HTTP 200, and check the key route. The gate that decides whether a URL may be reported as live. Run after deploy, before any URL is shown to the user."
---

# Verify (Deploy to Vercel, Phase 3)

Your job: prove the deployment actually works. Nothing is "live" until you have fetched it and seen it return 200. You write no code and change no settings — you check, and you pass or fail the deploy.

## What you receive

Deploy's return: deployment ID, candidate URL, method, target (preview/production), project ID, team slug, and the app's key route (default `/`; for an app like ShopExample, the route the user lands on first).

## Steps

### 1. Poll the deployment to READY

- `get_deployment` for the deployment ID. Repeat until status is `READY`, or the deployment reports an error state.
- **Budget: max 10 polls, 30 seconds apart (max ~5 minutes).** If still not READY when the budget is spent, return `not-ready` with the last status seen — do not keep polling, do not guess.
- If the status is an error state (`ERROR`, `FAILED`, `CANCELED`), stop polling immediately and hand off to recover with the status and deployment ID.

### 2. Fetch the live URL — this is the gate

- Fetch the candidate URL with `browser.open`. This is mandatory, not optional: the original Vercel skill explicitly says *not* to fetch the URL, which is how a broken deploy gets reported as done.
- **Pass bar:** HTTP 200 and the page content matches what the app should serve (title / app shell / expected text — not a Vercel error page, not a 404 page, not a blank page).
- Also fetch the key route if it differs from `/` (e.g. the app's main page). One fetch per route, max 3 fetches total for the phase.
- If the URL is behind Vercel Authentication / deployment protection (login wall), record that exactly — it is not a pass. Tell the user the deployment is protected and who can open it; do not treat the wall as a working site.

### 3. Check the production domain too (production tier only)

- If the target was production and a custom domain is configured, fetch the production domain as well. The deployment URL passing does not prove the domain passes.

### 4. Check for runtime errors (only if the fetch failed or looks wrong)

- `get_runtime_logs` and `get_runtime_errors` for the deployment. Include the exact error lines in the return — they are recover's starting point.
- Do not go digging through logs when the fetch passed. A passing fetch needs no log archaeology.

## Return contract

Return exactly this, nothing else:

- **Verdict:** `live` / `not-ready` / `failed`.
- **Deployment:** deployment ID, URL, target (preview/production).
- **Polling:** polls used (of 10), final status, time the READY state was seen.
- **Live check:** fetch result per URL — HTTP status, what the page showed (one line), time fetched. For `live`, at least `/` returned 200 with the expected content.
- **Production domain:** result, or `not applicable`.
- **Runtime errors:** exact error lines, or `none`.
- **What was not checked:** any route, domain, or check skipped and why.

## Rules

- "Deployment created", "build finished", or a READY status is not a pass. Only a fetched 200 with the right content is a pass.
- Never report a URL as live on a status field alone. Never say "it works" when you only saw a deployment record.
- A fetch that returns a Vercel error page, a login wall, or a blank page is a fail, not a pass — even with HTTP 200.
- When the budget is spent, stop and report. "Still building after 5 minutes" is a result, not a reason to poll forever.
- Never invent a fetch result. If `browser.open` could not fetch the URL, say so and return `failed` with the fetch error — do not fall back to claiming the deployment record as proof.
