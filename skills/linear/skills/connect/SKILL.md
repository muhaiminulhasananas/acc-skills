---
name: linear-connect
description: "Linear phase 1 — check the Muse Linear connection, guide OAuth connect, and escalate the read-only grant to write scope when a write is needed. Use first on every Linear task before any read or write."
---

# Linear — Phase 1: Connect

Confirm Muse can actually reach the user's Linear workspace before any read
or write is attempted. A failed call later is almost always a connection or
scope problem that this phase would have caught.

## Method

1. Run `/opt/hatch/bin/linear status` and record the result verbatim:
   connected or `not_connected`, and whether the grant is read-only.
2. If `not_connected`:
   - Run `authorize-url` and share **only** the returned `connect_url`.
   - the user connects Linear himself in his browser. Never ask for a token,
     API key or password in chat, and never sign in as him.
   - Say plainly that the task pauses here and resumes when he returns.
   - Do the unblocked work meanwhile (draft issue text, plan the sprint,
     list what will be checked) — never promise the dependent part.
3. If connected but the task needs a write, check the exact permission
   before the write, not after it fails:
   - `/opt/hatch/bin/linear status --for-command <permission>` — e.g.
     `issues.create` for a new issue; `*.manage` when the call includes an
     `id` (an update). For a `save_*` tool, the presence of `id` selects
     the permission.
   - If the result says `scope_status: not_granted`, copy `scope_add_url`
     exactly onto its own line as
     `[Additional Linear access](<scope_add_url>)`, wait for consent, then
     retry once. Never construct a scope URL yourself.
4. Confirm access to the relevant workspace: the status result plus one
   cheap read (list teams) is enough. If a team or project the user named
   does not appear, stop and say so — do not proceed on a guessed workspace.
5. `disconnect` only when the user asks — it removes the stored connection.

## What the original got wrong (do not repeat)

The GitHub original's setup (`codex mcp add linear --url
https://mcp.linear.app/mcp`, `[features] rmcp_client = true` in
`config.toml`, `codex mcp login linear`) is Codex-only and does not exist in
Muse. Never quote those steps to the user. Muse's route is the connector
above; the MCP server URL is an implementation detail, not a setup step.

## Return schema

Return exactly this, no more:

```json
{
  "connected": true,
  "grant": "read-only | read-write",
  "write_scope_checked_for": ["issues.create"],
  "scope_escalation_needed": false,
  "workspace_confirmed": true,
  "blocked_by": null,
  "unblocked_work_done": "drafted 3 issue titles"
}
```

- `blocked_by`: `null`, or `not_connected` / `scope_not_granted` with the
  exact link already shared and what is waited on.
- Never report "connected" from OAuth status alone — it must be the `status`
  result for this task. A `status` that has not been run in this task is not
  evidence.
