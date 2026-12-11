---
name: n8n-design
description: "Phase 2 of n8n-skills — design the workflow from the scope: pick the exact nodes, draw the data-flow map with field-level mapping, write the expressions, check node compatibility, and design error handling before anything is built."
---

# Design (n8n Skills, Phase 2)

Your job: turn the scope into a buildable design. You write no workflow JSON — you produce the node list, the data-flow map, and the expressions the build phase implements verbatim.

## What you receive

The scoping return: trigger, data in/out, destination, logic, failure cost, verdict (n8n), effort tier, success test.

## Steps

### 1. Read the references first

- Read `references/node-reference.md` for the core/trigger/app nodes.
- Read `references/patterns.md` and check whether a known pattern covers this workflow. If one does, start from it and record which pattern — never design from scratch what a proven pattern already solves.
- If a needed node is not in the references, look it up live on docs.n8n.io with `browser.search` then `browser.open` (copy the URL verbatim from the search result, never guess it). Record the source URL next to the node.

### 2. Pick the exact nodes — fewest that satisfy the scope

- One trigger node only, at the start. Triggers never appear mid-workflow.
- Prefer the highest-priority node for each job (see the priority tiers in `references/node-reference.md`): high usage means stable, documented, and community-supported.
- Every node gets: name, type (e.g. `n8n-nodes-base.webhook`), purpose in one line, and whether it needs credentials (yes/no + which credential type).
- Stop rule: if the node count passes 12, stop and say so — the workflow is probably two workflows, or the scope was too big. Split it and send the split back to scoping.

### 3. Draw the data-flow map — field level, not hand-waving

For every connection, write:

- **From → to:** node names.
- **Fields passed:** exact field names (e.g. `order_id`, `total_taka`, `customer_phone`).
- **Transform:** what changes between the nodes (rename, filter, calculate, split) and which node does it (Set, Code, IF, Merge, Split In Batches).
- **Shape check:** the receiving node must accept what the sending node emits. n8n passes arrays of items (`[{ json: {...} }]`); a node that expects one item and gets ten will run ten times. Record the expected item count at each step.

### 4. Write the expressions

- Write every expression the workflow needs, in full, using the cheat sheet in `references/expressions.md` (`{{ $json.field }}`, `{{ $('NodeName').item.json.field }}`, `{{ $now }}`, and so on).
- One expression per line, with the node and field it belongs to. No expression is "left to the build phase".
- Rule: an expression that references a field the previous node does not emit is a design error — catch it here by re-reading the data-flow map, not after the build.

### 5. Check compatibility

- Trigger/action mix: triggers only at the start.
- Input/output types: main connections carry items; AI nodes use sub-connections (`ai_languageModel`, `ai_tool`) that only connect to matching AI nodes — never wire an AI sub-connection to a regular node.
- Version check: if the docs show the node has a newer version with different parameters, record the version to use and why.

### 6. Design error handling — before the build, not after a failure

- Every workflow gets an error path: either an **Error Trigger** node (workflow-level, catches any node failure) or per-node **"Continue On Fail" / retry** settings on the nodes that call external services.
- Decide per external call: retry count (default 3, backoff), what happens after retries exhaust (log to Sheets / notify the user via Telegram / stop silently — never silently for high failure cost).
- Decide idempotency for high failure cost: how a double-run is detected and ignored (e.g. check Sheets for the order id before inserting). If no idempotency is possible, say so in the design so the verify phase can flag it.

### 7. Second review (deep tier only)

- On deep tier, re-read the design once as an adversary: one wrong field, one missing branch, one credential the user does not have. List what you checked and what you changed. A deep-tier design without this pass is incomplete.

## Return contract

Return exactly this, plus write it to `~/workspace/n8n/<slug>/design.md`:

- **nodes[]:** each with `name`, `type`, `purpose`, `credentials` (type or "none").
- **pattern:** the pattern used from `references/patterns.md`, or "none — custom".
- **data_flow[]:** each connection with `from`, `to`, `fields`, `transform`, `expected_items`.
- **expressions[]:** each with `node`, `field`, `expression`.
- **error_handling:** error path, retry settings per external call, idempotency rule or "none possible".
- **sources[]:** docs.n8n.io URLs actually read, per node looked up.
- **unverified[]:** any node parameter or behaviour not verified in this run — never hidden.
- **success_test:** carried forward from scoping, unchanged.

## Rules

- Never invent a node's parameters from memory. Unverified means unverified — list it, don't fill it in.
- Never design a workflow that needs a credential the user cannot create (e.g. an API key for a service they have no account on) without flagging it as a blocker.
- Keep node count minimal: every node must earn its place in one line. A node with no purpose line is deleted.
- No workflow JSON in this phase — that is the build phase's job.
