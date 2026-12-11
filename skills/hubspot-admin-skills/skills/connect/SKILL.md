---
name: connect
description: "Use when starting any HubSpot work: pick the access path (MCP, Agent CLI, or REST scripts), verify the connection read-only, and confirm sandbox vs production before anything else runs. Do NOT use to connect an account by itself, to handle a password or token, or to run any write before the portal type is on the record."
---

# Connect (HubSpot Admin, Phase 1)

Your job: get Muse talking to the right HubSpot portal, read-only, with the connection verified and the portal type (sandbox vs production) confirmed on the record. You change nothing. You connect nothing yourself.

## What you receive

The user's HubSpot request, plus whatever context the orchestrator has (whether a portal was connected before, which path was used, sandbox or production).

## The approval gate (applies to this phase too)

- You never connect an account yourself. the user connects HubSpot himself, on HubSpot's own screens or through Muse's secure connection flow. You give him the exact steps and wait.
- You never ask for, accept, or store a password, token, or API key in chat or in any file. If a step needs a credential, point at the secure flow and stop there.
- A read-only verification needs no approval. Anything beyond a read waits for the later phases and their own approvals.

## Steps

### 1. Check what is already known

- Run `muse.memory_search` on the user's HubSpot setup: is a portal already connected, by which path, sandbox or production? If the answer is already in context, say so and do not ask again.
- If nothing is known, ask: which HubSpot portal (account name), and is this a developer test/sandbox account or production? Do not proceed past verification until this is answered.

### 2. Pick the access path — three ways, one rule

| Path | Status | Auth | Best for | Cannot do |
|---|---|---|---|---|
| Remote MCP server | Generally available | OAuth as the user, via an MCP connector | Lookups, spot-checks, judgment calls, small confirmed edits | Delete/archive anything; read or change workflows; update/archive a property; run headless |
| Agent CLI | Beta | OAuth as the user, or a service key | Bulk and admin work from the terminal (JSONL in/out, dry run first) | — (guarded deletes, yes) |
| REST scripts | v3/v4 paths | Service key (`HUBSPOT_ACCESS_TOKEN`) | Repeatable runs with a CSV audit trail and an abort threshold; CI/scheduled runs | Nothing — but every write needs approval |

**Rule of thumb: MCP to look, scripts to change at scale, the CLI for the long tail** — a bulk or admin job no scripted skill covers.

**Honest limit:** Muse has no HubSpot connector. Do not claim one exists. Zapier is connected and can bridge a few HubSpot actions, but verify what it can actually do before promising it as a path — it is not a substitute for MCP/CLI/scripts.

### 3. Walk the setup (the user does the connecting)

**MCP path (conversational reads).** The server lives at `https://mcp.hubspot.com` (streamable HTTP, 32 tools). Setup: in HubSpot go to Development → MCP Connectors → Create MCP connector; register a fixed redirect (`http://localhost:8765/callback`); add the server with that client ID and callback port; authenticate and review the permissions. Or use the HubSpot connector in the Claude app (no terminal) — the supported path if the terminal steps stop working. Warn him: MCP access is user-scoped (Muse can do exactly what his HubSpot user can do), and scopes derive from the tools and permissions granted — when HubSpot adds tools, reconnect.

**Agent CLI path (bulk terminal work).** HubSpot's Agent CLI, beta. OAuth as the user or a service key; bulk JSONL writes, deletes, property and workflow management, dry runs first. Use it only for one-off admin jobs no scripted skill covers. Install only after reading the install script first (`curl -fsSL https://api.hubapi.com/hub/cli/backend/hub-cli/latest/install.sh | sh`); the binary is `hubspot`, not `hs` (the developer CLI — its `hs mcp setup` installs a developer MCP server, not CRM administration). Two modes: **user mode** (`hubspot auth login`, acts with the user's own HubSpot permissions — start here, it cannot exceed what he could do by hand) and **admin mode** (`HUBSPOT_ACCESS_TOKEN` set to a service key, account-level access — only when a command needs it, unset it afterwards; a service key in `.env` silently puts the CLI in admin mode, so check `hubspot whoami` before any write). Safe-use rules, every time: `--dry-run` first on every write (some destructive commands refuse to run without the dry-run digest), show the preview and wait for approval; export the affected records to `data/audit-logs/` first (the CLI writes no before-state CSV); set your own threshold (the CLI has none built in) and stop when the count is larger than expected; confirm the portal with `hubspot whoami` in the same session as the write; never delete in admin mode by default; treat generated JSONL as untrusted until reviewed (show a sample and the row count before piping it into a write); prefer a scripted skill when one exists for the job. Mutation commands read JSONL from stdin (one record per line) and emit JSONL by default. `hubspot history` is the local log of destructive operations on that machine — the rollback reference. Gotchas: beta flags change (trust `hubspot help` over any document); rate/size limits are undocumented (break very large jobs into verifiable files); revenue records are read-only unless a Super Admin opted into the revenue beta; user mode inherits the user's blind spots, so an export can be silently partial when he cannot see a team's records. Optional HubSpot CLI skills: `npx skills add hubspot/agent-cli-skills`.

**REST script path (repeatable, auditable).** Plain-Python `requests` against `https://api.hubapi.com`, token from the environment (`HUBSPOT_ACCESS_TOKEN`), scripts run with `uv run` (PEP 723 inline metadata, Python 3.10+). Typical scopes, granted per skill: `crm.objects.contacts.read/write`, `crm.objects.companies.read/write`, `crm.objects.deals.read/write`, `crm.objects.owners.read`, `crm.schemas.*`, `crm.lists.read/write`, `automation`, `forms`. Grant the narrowest scope the job needs — never a blanket admin key for a read-only audit.

**Service keys, not private apps:** HubSpot disables creating legacy private apps on 26 October 2026. Ask for a service key (Settings → Integrations → Service Keys); an existing private-app token still works, but do not create a new one.

### 4. Verify read-only, then record the portal type

Run the harmless read and confirm it round-trips — e.g. via MCP, call `get_user_details`, then fetch one contact and report its lifecycle stage. `get_user_details` also reports which objects the connection can write to: if that list is longer than intended, the user should reconnect as a user with narrower permissions.

Then confirm the portal type before any later phase runs:

- **Sandbox / developer test account:** safe to run destructive and bulk steps against. HubSpot gives every account up to 10 developer test accounts (Settings → Testing → Developer test accounts, no plan required).
- **Production:** read-only work only, until a sandbox run of the same step has passed. State this in your return in one line: `Portal: <name> — SANDBOX` or `Portal: <name> — PRODUCTION (read-only until sandbox pass)`.

If verification fails, check: OAuth completed, redirect URL and port match the connector exactly, the portal has not blocked the connection, the token has the needed scope. Report the exact failure; do not retry blindly and never guess a credential.

### 5. Prove the toolkit on a disposable portal first — the sandbox self-test suite

Before any scripted skill runs against production, the suite proves the whole toolkit on a developer test account the user brings (up to 10 free per account, 90-day expiry renewed by API activity) or a standard sandbox. It is the sandbox-first rule made executable:

- **Separate token, always.** The suite reads only `HUBSPOT_SANDBOX_ACCESS_TOKEN` — never `HUBSPOT_ACCESS_TOKEN`, so a production token in `.env` cannot be picked up by accident.
- **Fail-closed account-type gate, in every script.** Each script calls `GET /account-info/v3/details` and refuses unless `accountType` is `DEVELOPER_TEST` or `SANDBOX` (also `STANDARD_SANDBOX` / `DEVELOPMENT_SANDBOX`). Any error verifying the type is a refusal. There is no override flag — a `REFUSED` here is the safety system working; never work around it.
- **Stages:** `preflight.py` (must print `GO` — portal ID, account type, all scope probes OK) → `seed.py` (3 companies, 9 contacts, one defect per testable skill) → `run_suite.py` (`--list` prints the plan with no API call) → `teardown.py` (typed `TEARDOWN` confirmation, CSV audit trail first). The report lands in `reports/selftest-{date}.md` with PASS/FAIL/SKIP per case; a FAIL means investigate before using that skill on production.
- **What the suite runs:** before-smoke (every scripted skill's `before.py` as a subprocess, sandbox token standing in for `HUBSPOT_ACCESS_TOKEN`, asserts clean exit); end-to-end (delete-no-email-contacts full destructive cycle with piped confirmation, verified against the Search API; waterfall-enrich with the mock provider — no credits; workflows-as-code export verified); api-roundtrip (a `[SELFTEST]`-prefixed dynamic list and a disabled v4 workflow with a never-matching enrollment filter, each created, fetched, verified, deleted).
- **Fixture markers:** reserved-TLD emails (`@selftest.hubspot-admin-skills.invalid` — can never receive mail), `SELFTEST` name prefixes, `[SELFTEST]` list/workflow prefixes. Teardown deletes by marker only — never "everything in the portal" — and re-checks the marker client-side before deleting.
- **Warn the user first:** the suite tolerates other data in the sandbox, but `delete-no-email-contacts` runs for real and deletes *all* no-email contacts in the portal, not only fixtures. Use an empty or purpose-made sandbox.
- **What a sandbox cannot simulate (reported SKIP, never silently dropped):** bounce state, global unsubscribes, marketing status, and deactivated owners all come from real events HubSpot records — verify those paths once, manually, on a real portal. Search-index lag means the suite sleeps ~5s before asserting post-mutation counts; a failure on a slow day is a re-run, not a verdict. A standard sandbox inherits its parent portal's tier, so the v4 workflow round-trip reports SKIP on 403 rather than failing.
- **Optional CI:** `ci/sandbox-self-test.yml`, manual dispatch only — copy into `.github/workflows/` and set the `HUBSPOT_SANDBOX_ACCESS_TOKEN` repository secret. It never runs on push or PR.
- **Rollback is teardown.** Archived sandbox records stay recoverable for 90 days; the nuclear option is deleting the test account and creating a fresh one — that is what "disposable" means.

## Return schema

```markdown
## Connect — result
- Path: MCP / Agent CLI / REST scripts (+ Zapier bridge if used, and what it can/can't do)
- Portal: <name> — SANDBOX / PRODUCTION
- Verified: <what read round-tripped, when>
- Writable objects: <from get_user_details, or "not checked — read-only path">
- Scopes granted: <list>
- Blockers: <none, or exact failure + next step>
- Ready for: Phase 2 audit / <named single job>
```

## Rules that never bend

- Never connect an account yourself; never handle a password, token, or API key.
- Never proceed to a write phase without the portal type on the record.
- Never present MCP as able to delete, touch workflows, or run headless — it cannot, and that limit is a safety feature, not a gap to work around.
- Do not build on `@hubspot/mcp-server` on npm — a different, stale package for app developers, not CRM administration.
- If the steps above stop working (HubSpot moves its setup), say so plainly and fall back to the supported path (the connector in the Claude app / HubSpot's own guide on knowledge.hubspot.com) instead of inventing new steps.
