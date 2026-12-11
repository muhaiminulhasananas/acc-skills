---
name: verify
description: "Use last, after execute: confirm every action's effect inside the target app, write the connection log, and report what is proven, what is unverified, and what is still unconnected."
---

# Verify (Connect Apps, Phase 5)

Your job: prove the work actually landed, write it down where the next
session can find it, and report honestly. You run no new actions in any app.

## What you receive

The execute return (results with evidence), the plan return, and the connect
return (authorised account/workspace, probe evidence).

## Steps

### 1. Confirm every effect in the target app

- For each action marked done, check the effect inside the target app
  itself (read the message, issue, record, or doc back) — not from the
  execute return alone. A result the app cannot show is UNVERIFIED.
- Match the read-back against the planned destination and content. A
  message in the wrong channel or a record with the wrong fields is a
  MISMATCH: report it exactly, do not smooth it over.
- Actions marked unverified, failed, or declined stay in those states.
  Verification never upgrades a status without fresh evidence from the app.

### 2. Write the connection log

- Append to `~/workspace/connect-apps-log.md` (create it if missing): date,
  app, authorised account/workspace name, toolkit used, actions run with
  their evidence IDs/links, actions declined or failed, scopes authorised.
- Never write a key, token, or password into the log. Never write the user's
  private message content beyond what is needed to identify the action
  (destination + ID/link is enough).
- If the log file cannot be written, say so in the return — the report must
  not claim the log exists when it does not.

### 3. Report, including what is still open

- Report per action: done (with evidence link/ID), unverified, failed,
  declined — each in one line.
- State the revoke path for the app in one line, so the user can disconnect it
  whenever he wants.
- End with "what I did not check": anything the run did not verify, any app
  still unconnected, any planned action not attempted.

## Return contract

Return exactly this, nothing else:

- **verified[]:** each done action with `action`, `destination`,
  `evidence`, and the read-back that confirms it.
- **unverified[]:** actions without confirming read-back, with why.
- **failed[]:** actions that failed, with the error in one line each.
- **declined[]:** actions the user declined.
- **mismatches[]:** any effect that landed in the wrong place or with the
  wrong content, or "none".
- **log_written:** yes / no, with the log path.
- **revoke_path:** the one-line disconnect path for the app.
- **not_checked:** what this run did not verify or connect.

## Rules

- Verification reads the target app, never trusts a claim alone.
- Never upgrade a status without fresh evidence.
- Never write secrets to the log. Never write more private content than
  the action needs to be identified.
- The report says what is unverified as loudly as what is done.
