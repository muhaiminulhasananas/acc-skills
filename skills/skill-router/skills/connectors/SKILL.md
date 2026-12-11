---
name: skill-router-connectors
description: Phase 4 of skill-router — find which connected apps the task needs, check each connection is live, use it if connected, and show the user what to connect if it is not — while the rest of the work goes on.
---

# Connectors (Skill Router, Phase 4)

A task may need apps as well as skills — Gmail to send, Calendar to book, Drive to file. Check each connection before the work needs it.

## Inputs

- The task, and best-pick's pick (parts + chosen skills/combos).
- Connector docs: find them with `muse.connector_search`; read `/opt/hatch/connectors/<name>/CONNECTOR.md` (custom ones live under `~/workspace/custom-connectors/custom.<provider>/`).

## Steps

1. **Name the apps the task needs.** From the task's verbs and outputs: sending → Gmail; scheduling → Google Calendar; files → Google Drive / Docs / Sheets; code → GitHub; and so on. Only the apps the task actually needs — never a speculative list.
2. **Check each one.** Read its `CONNECTOR.md` and run its status check, exactly as the doc says. Record `connected` or `not connected` per app. Never assume a connection is live because it was live last week — a doc does not grant access, and a status check is the only proof.
3. **Connected → use it directly.** No asking, no announcement. The skill that needs the app runs against it as its own instructions say.
4. **Not connected → show, don't connect.** The user connects apps himself — that is his standing rule, and this router never signs in as him. Tell him, in one short message: which app, why the task needs it, and the connect link. Then keep going (step 5).
5. **Do the unblocked work first.** While the connection is missing, run every part of the plan that does not depend on it — research, drafting, local files. The task is as finished as it can be before the connection, so the rest completes as soon as the app is connected.
6. **Never promise the dependent part.** Until the connection is complete and healthy, the outcome that needs it is not promised — say what is waiting and why, plainly. When the user connects it, re-run the status check, then finish that part.

## Return contract

Return to the coordinator, in a few lines:

- `apps:` one line per app — name, what the task needs it for, `connected` / `not connected`.
- `connect:` for each unconnected app — the exact message to show the user (app + why + connect link).
- `unblocked:` which parts of the plan can proceed now.
- `waiting:` which parts wait on a connection, and on which app.

## Rules

- Never connect an app yourself, never ask for the user's password or sign in as them. Connections happen on the user's side, on the connect link.
- Never promise work that needs an unconnected app. A connection that is "about to happen" is still not connected.
- A missing connection is never a reason to stop the whole task — it is a reason to do the unblocked parts first.
- If no connector exists for an app the task needs, say so plainly — never invent a connection flow, settings page, or pairing screen.
- If the task needs no app at all, return `apps: none` and get out of the way.
- Before you promise work that depends on a connected service, read its current `CONNECTOR.md` and run its status check — a doc does not grant access.
