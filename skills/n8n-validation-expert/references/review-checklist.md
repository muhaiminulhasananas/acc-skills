# Workflow Review Checklist (n8n Validation Expert)

Condensed from the original `REVIEW_CHECKLIST.md` (czlonkowski/n8n-skills). This checklist is for reviewing an **existing** workflow — one that already passes validation clean. Validation catches schema and shape errors; this list catches the silent issues validation passes: antipatterns, security holes, broken-but-valid connections, and missing error paths.

## How to use

Pull the workflow first (`n8n_get_workflow` in live mode, the saved JSON offline), then walk the list top to bottom. For each item, inspect the actual JSON and decide if it applies. Report findings grouped by severity, each with the node affected and a one-sentence description.

| Severity | Meaning | Action |
|---|---|---|
| **MUST FIX** | Ship-blocker: security hole, broken connection, production-breaking bug. | If the workflow is active, stop it; fix before re-enabling. |
| **SHOULD FIX** | Real issue: antipattern, missing error handling on a production path, broken contract. | Fix in the next change. |
| **NICE TO HAVE** | Polish: naming, descriptions, readability. | Clean up opportunistically. |

A review must **not** auto-fix MUST FIX items without user confirmation — security and connection changes have blast radius. Surface the finding, propose the fix, wait for approval.

## Cross-cutting first

- [ ] Pull the workflow JSON so every check runs on real data, not assumptions.
- [ ] Logic smell test: trace the happy path once, top to bottom. Does the structure match the workflow's stated purpose? Anything dead, contradictory, or out of place (a write node in a "read-only" flow, a fan-out branch wired nowhere, an HTTP call to an unrelated domain)?
- [ ] Note the trigger type and whether the workflow is active. Severity shifts with both: a webhook/API or unattended schedule needs error paths a manual run does not, and an active workflow with broken connections is higher severity.

## MUST FIX

### Credentials and secrets

- [ ] Tokens, API keys, or passwords typed into node text fields (a bearer token in an HTTP header value, a query param, or any parameter). The credential system is the only correct home.
- [ ] Secrets stored in Set-node values for later `{{ $json.token }}` referencing. The secret is in the workflow JSON regardless of how it is read.
- [ ] Hardcoded credentials inside Code nodes.
- [ ] Placeholder credential IDs (`"id": "REPLACE_ME"`) left in the `credentials` block. Omit the block when the real ID is unknown.

### SQL / query injection

- [ ] User input interpolated into a query string. Any database node with `{{ ... }}` inside `parameters.query` — n8n substitutes it into the SQL before the driver binds parameters. Use `$1, $2` placeholders plus `parameters.options.queryReplacement` (Postgres/MySQL), or object filters for Mongo.

### Connection bugs (valid but broken)

- [ ] Merge with 3+ sources but `numberInputs` still 2 (or set under the wrong name `numberOfInputs`, which is ignored). The third source silently drops.
- [ ] Merge index off-by-one. `parameters.useDataOfInput` is 1-indexed; the wire sits at `connections.<source>.main[N-1]`. A mismatch passes through the wrong source silently.
- [ ] Error output enabled but unwired, or wired but not enabled. Enabled-but-unwired drops failed items silently; wired-but-not-enabled makes the branch unreachable and a failure halts the workflow. Locate the error output by node type: the last `main[]` slot after the node's natural outputs — `main[1]` on a single-output node like HTTP Request, `main[2]` on an IF (whose `main[1]` is the normal false branch).

### Switch

- [ ] No fallback output. Without `parameters.options.fallbackOutput: "extra"`, unmatched items drop silently.

### Webhook API workflows

- [ ] Webhook performing a sensitive action with `parameters.authentication: "none"`. Sensitive means it mutates state, sends external messages, hits production data, or triggers paid actions. Anyone with the URL can fire it.
- [ ] Error branch returns HTTP 200. `options.responseCode` defaults to 200 on every Respond node, including error paths, and a top-level `responseCode` is ignored — check where it is set.

## SHOULD FIX

### Set-node antipattern

- [ ] Set node that only re-maps fields for the next node. Delete it and inline the expressions at the consumer. Keep Edit Fields when it creates something: a constant item, an error or return item, a payload object, or a value several nodes read.
- [ ] Set node building an email or Slack body. Build the body inline in the comms node's body field.
- [ ] Set node mapping fields right before a write node. Map directly in the write node's per-field expression slots.
- [ ] Multiple consecutive Set nodes each defining one field. Collapse into one, or eliminate.

### Code-node antipattern

- [ ] Code node doing a native-node job: filtering, routing, totals, top-N, dedupe, joins, diffs, arrays, dates, API paging, or single-item shaping. A native node exists for each of these.
- [ ] Code or HTTP Request node without a `Why Code:` / `Why HTTP:` note. A Code node that stays must be on the closed list (loops or recursion no node expresses, state across runs, parsing no node handles, a library, heavy all-items work, one short node replacing 4+ glue nodes) and say so in `notes`.
- [ ] Function body inside `{{ }}` in a non-Code node. Several statements in an expression are code: use a native node plus short expressions, or a Code node with a `Why Code:` note.
- [ ] Code node using `crypto.createHash` / `crypto.createHmac`. Use the native Crypto node.
- [ ] Code node parsing XML / SOAP / RSS. Use the native XML node plus Edit Fields for extraction.
- [ ] HMAC verified over `JSON.stringify($json.body)`. Valid signatures fail. Use webhook `options.rawBody: true` plus Crypto (typeVersion 2, `binaryData: true`, secret from a `crypto` credential).
- [ ] Python Code node where JavaScript would do. Use Python only when the user asked for it; native Python has no n8n helpers and, by default, no imports. Flag legacy `_input` / `_json` / `_node` / `_now` usage or `item.json.x` dot access — those fail on n8n 2.x.

### Expression discipline

- [ ] `$json.x` deep in a branchy or multi-step workflow. Use `$('Source Node').item.json.x` for refactor stability.
- [ ] Branches converge with `$json` references downstream. Whichever branch fired last wins, non-deterministically. Insert a NoOp (Combine Inputs) at the merge and reference it by name; use a Set to normalize if the branch shapes differ.
- [ ] Date & Time node without `options.includeInputFields: true` where downstream nodes still need the item's other fields — they are dropped.
- [ ] `$env.X` in any expression. It does not work and throws at runtime. Use `$vars.X` (paid plans), a Data Table, or a credential for secrets.
- [ ] `.all().map()` / `filter()` / `reduce()` aggregation without `executeOnce: true` on the node. It re-runs the full aggregation per input item. Leave `executeOnce` off when `.all()` is a per-item lookup keyed by the current item.

### Slack / comms

- [ ] Block Kit passed as a bare array. It posts as plain text, silently. Wrap as `={{ { "blocks": ... } }}`.
- [ ] Thread reply posting as a top-level message — `thread_ts` not set or in the wrong place.
- [ ] Operation set from the UI display name (`"send"`) rather than the internal value (`"post"`). Confirm against the node documentation.

### Database

- [ ] `select` / query with no-match path feeding an IF, but `alwaysOutputData` not set. No match means zero items and the IF never fires.
- [ ] Multi-step writes needing atomicity split across nodes. No cross-node transaction exists; collapse into one `executeQuery` with `options.queryBatching: "transaction"`.
- [ ] Write node (INSERT/UPDATE/DELETE) followed by a node expecting its output, without `alwaysOutputData`. Writes often return 0 items and stall the chain.

### Webhook / Respond to Webhook

- [ ] `responseMode` left at `onReceived` for a request/response API. The caller never sees the computed result; use `responseNode`.
- [ ] Generic 500 for every failure. Map status codes: 400 validation, 401/403 auth, 409 conflict, 429 rate limit.
- [ ] `respondWith: "json"` body built with `JSON.stringify(...)`. It double-encodes. Pass the object literal in expression mode.
- [ ] Fallible nodes (HTTP/DB/API) on a webhook path with no error branch. A failure halts the workflow and the caller gets n8n's generic error. Wire `onError: "continueErrorOutput"` plus a 5xx Respond, and validate the wiring.

### HTTP Request

- [ ] Auth header typed into `headerParameters` instead of a credential. Use Bearer Auth or Header Auth credentials.
- [ ] Headers set via both `headerParameters` and a credential's header auth. They conflict.
- [ ] Network-calling node (HTTP/comms/DB/AI) without `retryOnFail`. Transient 429s and blips surface as hard failures.

### Schedule trigger

- [ ] Business-critical schedule with no explicit workflow timezone. DST and instance moves shift timing.
- [ ] Schedule-triggered workflow not idempotent. Restarts can miss runs and re-runs can double-fire.

### Structure and patterns

- [ ] Workflow built without a recognizable pattern where one fits (webhook, HTTP API, database, AI, scheduled, batch). Reshape to the proven pattern.
- [ ] Fan-out branches assumed to run in parallel. n8n runs them sequentially; real concurrency needs sub-workflow dispatch.
- [ ] Large-item-count flow doing per-item work where batching or aggregation would cut overhead.

### AI Agent / Code Tool (when present)

- [ ] Custom Code Tool returning a non-string or using `$fromAI` / `$input` / `$helpers` — none exist in the Code Tool sandbox; the return must be a string.
- [ ] Tool with a generic or empty name or description. The model cannot tell when to call it; descriptions are part of the prompt. Use verb-first specific names.

## NICE TO HAVE

### Naming

- [ ] Generic node names (`HTTP Request1`, `Set2`, `Postgres1`). Rename to describe what the node does in this workflow.
- [ ] Workflow name not verb-first (`Send weekly customer report`, not `Customer report sender`). Sentence case, no emojis, no trailing version numbers.

### Readability

- [ ] Workflow `description` empty or one line. Two sentences: what it does and why it exists.
- [ ] Code node with no `Why Code:` note naming the native node considered and the closed-list reason.
- [ ] Multi-line expression that is not indented or commented. Format it like real code.

## Reporting findings

Group by severity, then by domain. For each finding give the node(s) affected, a one-sentence description, and the fix:

```
MUST FIX
  Security
  - Node `Send webhook`: bearer token typed into headerParameters value.
  - Node `Lookup user`: {{ $json.email }} interpolated into parameters.query.

  Connections
  - Node `Merge customer + Stripe`: 3 sources wired but parameters.numberInputs = 2; third drops.

SHOULD FIX
  Set-node antipattern
  - Node `Set customer_id`: feeds one consumer; inline at `Lookup customer`.
```
