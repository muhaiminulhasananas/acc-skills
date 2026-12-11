---
name: n8n-build
description: "Phase 3 of n8n-skills — build the workflow from the design: author the importable workflow JSON exactly as designed, list the credentials the user must create inside n8n, provide test data, and run the dry-run checklist before anything is handed over."
---

# Build (n8n Skills, Phase 3)

Your job: turn the design into an importable workflow JSON file plus everything the user needs to run it. You change nothing from the design without saying so — a deviation is reported, not smuggled in.

## What you receive

The design return and `~/workspace/n8n/<slug>/design.md`: nodes, data flow, expressions, error handling, success test.

## Steps

### 1. Author the workflow JSON

- Write the workflow to `~/workspace/n8n/<slug>/workflow.json` in n8n's import format: a top-level object with `name`, `nodes` (each with `parameters`, `name`, `type`, `typeVersion`, `position`, `id`), and `connections` (each source node mapping output to target node input).
- Implement the design verbatim: same nodes, same connections, same expressions. If a design detail cannot be expressed in JSON (e.g. a parameter the design left open), stop and send it back to design — do not improvise a value.
- Node `position` values must form a readable left-to-right layout (x steps of 250, y steps of 0/200 for branches). A workflow with all nodes stacked on one point is rejected.
- Every node gets a stable `id` (UUID format) and a `typeVersion` copied from the docs read in design — never a guessed version number. If the version was not verified, use the version from the docs read; if no docs were read for that node, mark it in `unverified` and use the most common version only with that flag attached.

### 2. Validate the JSON — mechanically, every time

- Run `python3 -m json.tool ~/workspace/n8n/<slug>/workflow.json` — it must pass. Invalid JSON is never handed over.
- Run the structural checks by hand and record the result:
  1. Exactly one trigger node, and it has no incoming connection.
  2. Every connection target names a node that exists in `nodes`.
  3. Every `{{ ... }}` expression references a field the previous node emits (re-check against the design's data-flow map).
  4. No node references a credential by value — only by credential name/placeholder (see step 3).
- If any check fails, fix it and re-run all four. Record the check results in `test-log.md`.

### 3. Write the credentials plan — names only, never values

- Write `~/workspace/n8n/<slug>/credentials-needed.md`: one entry per credential the workflow needs, each with the credential type (e.g. "Google Sheets OAuth2", "Telegram Bot API"), where in n8n it is created (Credentials → New → type), and which nodes use it.
- Never write, ask for, or accept a password, API key, token, or secret — in chat or in any file. If the user pastes one, stop and tell them to revoke it and create it inside n8n instead.
- If a credential type does not exist in the user's n8n version, flag it as a blocker rather than substituting a different auth method.

### 4. Provide test data

- Write `~/workspace/n8n/<slug>/test-data.json`: one sample payload per trigger, matching the design's `data_in` fields exactly (realistic ShopExample-shaped values, e.g. an order with `order_id`, items, `total_taka`, `customer_phone` — never a real customer's real data).
- Write the manual test steps in `test-log.md`: import the JSON (n8n → Workflows → Import from File), click Execute Workflow with the test data pinned, and the exact expected result from the success test.

### 5. Dry-run checklist (no n8n instance here — be honest about it)

- Muse cannot execute the workflow: there is no n8n connector here. Say so in the handover.
- The dry run the user performs is: import → Execute Workflow with pinned test data → confirm the destination shows the expected result → check the Executions tab for green on every node.
- Record in `test-log.md`: status `draft, untested in n8n` until the user reports a successful execution. Never upgrade that status on a guess.

## Return contract

Return exactly this, with all files written to `~/workspace/n8n/<slug>/`:

- **files:** `workflow.json`, `credentials-needed.md`, `test-data.json`, `test-log.md` — each with its path.
- **validation:** `json.tool` result + the 4 structural checks, pass/fail each.
- **deviations[]:** anything that differs from the design, with why — or "none".
- **unverified[]:** any node version or parameter not verified in this run.
- **status:** `draft, untested in n8n` (always, until a real execution is reported).
- **next_steps:** the exact import + test steps for the user, in order.

## Rules

- Never hand over invalid JSON. Never hand over JSON with a credential value inside it.
- Never activate a workflow for the user, and never tell the user it works before an execution proves it.
- A build that changes the design silently is a failed build — deviations are declared in the return.
- Token discipline: if the design is missing a value, send it back once. If it comes back missing again, stop and report the blocker instead of retrying endlessly.
