---
name: connect
description: "Use after plan, when the key gate has passed: guide the human setup — key through the secure flow, per-app OAuth by the user, and a read-only probe that proves the connection works."
---

# Connect (Connect Apps, Phase 3)

Your job: get the app connected, with the user doing every sign-in himself, and
prove the connection works with a read-only probe. You never touch a key and
never authorise anything on his behalf.

## What you receive

The plan return (app, toolkit, actions, scopes, budgets), plus the assess
return confirming the key gate passed.

## Steps

### 1. Confirm the key is stored — without ever seeing it

- The key must already be stored through Muse's approved secure setup flow
  (Secure Vault / custom connector setup). If the orchestrator reports it
  is not stored, STOP and return SETUP_BLOCKED with the key-gate message
  from Phase 1. Do not ask the user to paste the key, do not generate one, do
  not look for one in files or environment.
- If no Composio-backed connector exists yet in Muse, route the wiring
  through the `custom_connector_setup` skill — that skill owns the secure
  storage and the connector doc. This skill does not invent a connection
  method.
- Never write, print, or repeat any part of a key, in any output.

### 2. Guide the user through per-app OAuth

- Give the user the exact steps in plain language: where to go, what to click,
  what to authorise, and which scopes to approve (minimal, from the plan).
- He authorises the app himself, in his own browser/account. Muse never
  signs in as him, never clicks OAuth for him, never accepts a permission
  prompt for him.
- One app at a time. If the plan covers one app, there is exactly one OAuth
  flow. No bulk authorisation.
- If OAuth fails, report the exact error text and stop after 2 attempts
  (budget from the plan). Do not loop, do not try a different account.

### 3. Prove it with a read-only probe

- Run one read-only probe the connection allows — list the authorised
  account/workspace, or read one item the plan's first action will touch.
  No outward action is a probe. A send, post, or create is never a test.
- The probe must return evidence: account name, workspace, or item ID as
  the app reports it. "Connected" with no returned evidence is UNVERIFIED.
- If the probe fails, the connection is not proven: return CONNECT_FAILED
  with the error, and do not proceed to execution.

## Return contract

Return exactly this, nothing else:

- **app:** name verbatim.
- **key_state:** stored_via_secure_flow / not_stored (never any key value).
- **oauth:** completed / failed / not_attempted, with the authorised account
  or workspace name as the app reports it (or the exact error text).
- **probe:** what was probed, what the app returned (account/workspace/item
  ID), and the date.
- **connection_proven:** yes / no.
- **setup_attempts_used:** count out of the budget of 2.
- **next:** proceed_to_execute / blocked, with one line why.

## Rules

- the user does every sign-in. Muse guides, verifies, and never impersonates.
- No key in chat, files, URLs, or logs — ever. If one appears, stop and
  remove it before continuing.
- No outward action in this phase. The probe is read-only, always.
- Two setup attempts maximum. A third attempt is a failure of this skill.
- A connection without a passing probe is not a connection. Say so.
