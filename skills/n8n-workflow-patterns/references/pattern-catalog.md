# Pattern Catalog — n8n Workflow Patterns

Reusable templates. The design phase reads exactly the entry it needs — never the whole catalog — and turns it into workflow JSON. Node types use the full form (`n8n-nodes-base.webhook`); `typeVersion` values must be read from the node source or the user's instance, never guessed. Credential IDs are always placeholders the user fills in (`<CREDENTIAL_ID>`) — never a real value, never a value from chat.

Conventions used in every template:

- **Spine** — the trigger → process → deliver path every pattern shares.
- **Skeleton** — nodes in order, with the settings that matter. Settings not listed take the node default.
- **Idempotency key** — what makes a redelivery a no-op. If the entry says "none", the workflow is read-only or the key is named in the entry.
- **Gotchas** — the silent failures the original documents, kept here because they are the difference between a workflow that validates and one that works.

---

## Pattern 1 — Webhook → process → respond

**When:** an external system pushes an event — form submission, Stripe payment, GitHub push, Slack slash command, chat message. The most common pattern.

**Spine:** `Webhook → Validate → Transform → Respond / Notify`

**Skeleton:**

```
1. Webhook (n8n-nodes-base.webhook)
   - httpMethod: POST, path: <short-slug>, responseMode: "responseNode"
   - authentication: headerAuth / basicAuth / jwtAuth with a credential — never a token compared in an IF node
   - options.rawBody: true  (needed for HMAC verification)
2. Crypto (n8n-nodes-base.crypto) — HMAC-SHA256 over the raw body, secret from a credential
   → IF header signature equals "sha256=" + computed → false branch: Respond to Webhook 401, stop
   (Skip step 2 only when the provider has a native trigger node — GitHub Trigger, Stripe Trigger — use that instead of hand-rolled HMAC.)
3. IF / Filter — validate the payload shape (required fields present, event type expected)
   → invalid: Respond to Webhook 400 with an error body, stop
4. Edit Fields (Set) — pick the fields downstream needs; name the step
5. Action node(s) — HTTP Request / database write / notify
6. Respond to Webhook (n8n-nodes-base.respondToWebhook)
   - statusCode 200, body { id, status: "success" } — respond AFTER the write, not before
```

**Response modes:** `onReceived` = immediate 200, workflow continues in the background (fire-and-forget, long-running work). `responseNode` / `lastNode` = wait for completion and send a custom response (caller needs the result). Pick before building — it changes the shape.

**Data fact:** webhook payload data lives under `$json.body` — `{{ $json.body.email }}`, not `{{ $json.email }}`. Headers under `$json.headers`, URL params under `$json.params`, query under `$json.query`.

**Idempotency key:** the provider's event/delivery ID (Stripe `event.id`, GitHub `X-GitHub-Delivery` header). Store processed IDs (database / static data) and skip duplicates before any write.

**Gotchas:**
- Responding 200 before the write means the caller thinks it succeeded when it did not.
- Query-string tokens leak into logs — prefer a header.
- `JSON.stringify($json.body)` changes the bytes — HMAC must run over the raw body.
- A test execution fires real side effects — test with provider test-mode events or safe data first.

**Example (ShopExample):** Stripe payment webhook → verify signature → upsert order as paid in Supabase → Respond 200 → notify customer. Idempotency key: Stripe event ID.

---

## Pattern 2 — Scheduled sync

**When:** recurring work — daily reports, periodic sync, cleanup, monitoring, backups.

**Spine:** `Schedule → Fetch → Process → Deliver → Log`

**Skeleton:**

```
1. Schedule Trigger (n8n-nodes-base.scheduleTrigger)
   - Set the WORKFLOW timezone explicitly (Asia/Dhaka for the user) — never the server default
   - Interval, days/hours, or cron mode for complex schedules
2. Data source — HTTP Request / database query / service node
3. Transform — Filter / Summarize / Edit Fields (native first)
4. Deliver — Email / Slack / write-back
5. Log — write a run record (started, items processed, errors) so a silent failure is visible
```

**Timezone gotcha:** a schedule that runs at "9am" on the wrong timezone is a silent wrong-time bug. Set it on the workflow, and say the timezone in the handoff.

**Idempotency key:** the sync window (e.g. "orders for 2026-11-15") — a rerun of the same window must upsert, never duplicate. Use upserts or a processed-window record.

**Gotchas:**
- A scheduled workflow that finds nothing must still log "0 items" — silence and failure look identical otherwise.
- Retries belong on the fetch (Pattern 3's retry budget), not on the schedule — a schedule retry re-runs the whole window.
- Daylight saving: cron in a DST-observing timezone shifts; Asia/Dhaka has no DST, which is one less failure mode.

**Example (ShopExample):** daily 8am Asia/Dhaka → fetch yesterday's orders → Summarize totals per zone → email the report → log the run.

---

## Pattern 3 — HTTP API integration

**When:** fetching from REST APIs, syncing with third parties, building data pipelines.

**Spine:** `Trigger → HTTP Request → Transform → Action → Error Handler`

**Skeleton:**

```
1. Trigger — Manual (testing), Schedule, or Webhook
2. HTTP Request (n8n-nodes-base.httpRequest)
   - URL from an environment variable / expression — never hardcoded per-environment URLs
   - Auth from the credentials system (Bearer, API key header, Basic, OAuth2) — never in parameters
   - Pagination: use the node's pagination option (page-number, offset, cursor, next-URL) with a page cap — not a hand-rolled loop, unless the API cannot express the sweep
3. IF — status 200–299? → false branch: error path
4. Transform — extract nested data, flatten arrays, combine responses (native nodes first; a single {{ $jmespath($json, "…") }} reads one nested field without extra nodes)
5. Action — database write / notify / next API call
6. Error Handler — see Pattern 9 (error handling)
```

**Rate limiting (three layers, in order):** Wait between requests → retries with backoff (`retryOnFail: true`, `maxTries: 3`, `waitBetweenTries: 2000`; exponential backoff `2 ** $runIndex` seconds via a Wait node on the error output) → respect `Retry-After` / `x-ratelimit-reset` headers (Wait until that timestamp). Never hammer a 429 — a 429 means stop and wait.

**Idempotency key:** the upstream object's ID + the target's upsert key. A GET is safe to retry; a POST that creates must carry an idempotency key header when the API supports one, or be guarded by a "does it already exist" check.

**Gotchas:**
- Credentials in parameters instead of the credentials section is the most common auth failure.
- A large response processed item-by-item blocks the run — batch it (Pattern 6).
- Parallel requests speed up independent fetches; sequential calls are the default and usually fine.
- Cache responses that do not change often instead of re-fetching every run.

**Example (ShopExample):** fetch live rider locations from the dispatch API every 5 minutes → transform → upsert into Supabase → dashboard reads Supabase, never the API directly.

---

## Pattern 4 — Database operations

**When:** syncing databases, ETL, scheduled queries, backups, validation and cleanup.

**Spine:** `Schedule → Query → Transform → Write → Verify`

**Skeleton:**

```
1. Trigger — Schedule (most common) or Webhook
2. Database read — Postgres / MySQL / MongoDB node, SELECT with LIMIT (never unbounded)
   - Parameterized queries only — never string-concatenated SQL (injection)
   - Least-privilege database user (read-only where the workflow only reads)
3. Transform — schema mapping, type conversion, aggregation
4. Database write — INSERT / UPDATE / UPSERT (INSERT ... ON CONFLICT for Postgres)
   - Batch writes, not one write per item, where the node supports it
   - Set alwaysOutputData on write nodes when downstream needs the result
5. Verify — read back the row count / a sample row; compare against what was written
```

**Transactions:** multi-step writes that must all succeed or all fail go in one transaction (BEGIN / COMMIT / ROLLBACK) or use atomic single-statement operations. On any error, roll back — a half-synced database is worse than an unsynced one.

**Batching:** paginated queries (LIMIT + OFFSET) or cursor-based pagination for large tables; SplitInBatches (Pattern 6) for large writes.

**Idempotency key:** the source row's primary key + the target's upsert key. Syncs are upserts, never blind inserts.

**Gotchas:**
- Unbounded SELECT on a growing table gets slower every run until it times out — always LIMIT, always page.
- Write nodes that return no items starve downstream nodes — set `alwaysOutputData`.
- Numbers must be written as numbers, not strings, when the target has formula or numeric columns.

**Example (ShopExample):** every 15 minutes → Postgres: orders with status "new" → transform → MySQL/analytics store upsert → update sync timestamp → verify row counts match.

---

## Pattern 5 — AI agent workflow

**When:** conversational AI, an AI with tool access, multi-step reasoning, document Q&A.

**Spine:** `Trigger → AI Agent (model + tools + memory) → Process response → Output`

**Skeleton:**

```
1. Trigger — Chat Trigger, Webhook (chat message), Manual, or Schedule
2. AI Agent (langchain agent node)
   ├─ ai_languageModel — the chat model (REQUIRED, one node; a second may be a fallback)
   ├─ ai_tool — any node the agent can call, wired via the ai_tool port (HTTP Request, database, sub-workflow, Code)
   ├─ ai_memory — conversation context, keyed on a stable sessionKey from the trigger
   └─ ai_outputParser — only when downstream needs strict JSON
3. Process response — the answer is in {{ $json.output }} (not $json.text, not $json.response)
4. Output — Webhook Response / Slack / Email
```

**The one wiring fact:** sub-nodes connect to the agent via `ai_*` connection types, NOT `main`. A tool wired to `main` is invisible to the agent. Validation flags it as disconnected — read the `connections` object to confirm, don't trust a green validation alone.

**Fan-out of agents:** several agents feeding one report must NOT rejoin through Merge `combineAll` (cross-product, mishandles staggered arrivals, often yields 0 output). Each agent delivers its own output directly, or collect same-shaped items with an Aggregate node + a Code node for formatting.

**Safety rule (restated from the original — it matters):** any tool that fetches third-party content (HTTP Request, web search, scrapers) can return attacker-controlled text into the agent's context — indirect prompt injection. If the agent can both read the internet AND take an action the user cannot undo, a human review gate (Pattern 8) or read-only tool scopes must sit between them.

**Idempotency key:** the chat/session message ID for actions the agent triggers — a retried agent turn must not double-send or double-charge.

**What this skill does NOT cover:** tool design, `$fromAI` parameters, system-prompt writing, memory tuning, RAG chains, structured-output schemas. Those are agent-design depth, owned by the agent-design guidance — this skill covers where the agent sits in the architecture and says so instead of duplicating it.

**Example (ShopExample):** Webhook (customer chat message) → AI Agent → Chat Model + HTTP Request tool (order lookup) + Supabase tool (order status, read-only user) → Webhook Response. The lookup tool is read-only; anything that changes an order goes through Pattern 8 approval.

---

## Pattern 6 — Batch processing

**When:** large datasets, API page/batch limits, nested loops (N categories × M items per category).

**Spine:** `Prepare → SplitInBatches → Process per batch → Accumulate → Aggregate`

**Skeleton:**

```
Prepare Items → SplitInBatches → [main[1]: process one batch] → (loops back)
                                 [main[0]: done] → Limit 1 → Aggregate
```

**SplitInBatches outputs — the critical fact:** `main[0]` = **done**, fires ONCE after all batches complete. `main[1]` = **each batch**, fires per batch (the loop body). Always add a **Limit 1** node after the done output.

**Choosing batchSize (the cost lever):** a loop re-runs its whole body once per iteration, so total cost ≈ `⌈items / batchSize⌉ × (overhead + body)`. Pick the **largest batch the real constraint allows** (API page size, rate limit, memory). `batchSize: 1` is the expensive extreme — one full engine pass per item; use it only when you must act on a single item at a time (nested-loop control, or an API that takes exactly one ID). If you are looping only to "go over the items" with no external constraint, you don't need the loop: connect the source to the consumer — per-item execution handles it.

**Cross-iteration data:** after the loop, `$('Node Inside Loop').all()` returns ONLY the last batch's items. To accumulate across all iterations, use `$getWorkflowStaticData('global')` in a Code node inside the loop.

**Nested loops:** outer loop (batchSize 1, one category at a time) → inner loop (batchSize = API page size) → API call → inner done[0] connects back to the OUTER loop input, not to the aggregate. Outer done[0] feeds the final aggregate. Wiring the inner done to the aggregate is the classic silent bug.

**Pagination vs loop:** paging through one endpoint is the HTTP Request node's pagination option, not a loop. A loop is for sweeps the option cannot express (an API without multi-ID filtering, walked with `id_from` + date windows).

**Performance (measured model, from the original):** node-to-node hops re-copy all items, so on a hot path — thousands of items, transform work dominating — one All-Items Code node can beat a long chain. That is the closed "heavy all-items work" case: record it in a `Why Code:` note. Below that, native nodes win on readability. If Code stays, use "Run Once for All Items", not "Run Once for Each Item" (a full sandbox per item, multiplied by node count). Don't micro-optimize expressions — complexity is free; node and iteration count are what you pay for. And profile first: most production workflows are I/O-bound, where none of this matters. Below a few hundred items, none of it matters.

**Idempotency key:** batch ID + item ID, recorded per item as it is processed — a resumed run must skip already-processed items, not reprocess the batch.

**Example (ShopExample):** nightly product catalogue sync — 4 zones × paginated supplier API (1,000 per call) → outer loop per zone, inner loop per page → accumulate → aggregate → upsert.

---

## Pattern 7 — Fan-out / fan-in

**When:** independent work that can run in parallel and must rejoin — one order fanning out to dispatch, inventory, and notification; several agents feeding one report; several APIs queried at once.

**Spine:** `Trigger → Split / parallel branches → [Branch 1] [Branch 2] [Branch 3] → Rejoin → Output`

**Skeleton:**

```
Trigger → Split Out (one item per branch input) or direct parallel connections
   ├→ Branch A (e.g. rider dispatch) ─┐
   ├→ Branch B (e.g. inventory) ──────┼→ Aggregate (same-shaped items) → Format → Output
   └→ Branch C (e.g. notify) ─────────┘
```

**Rejoin rule:** use **Aggregate** for same-shaped items, never Merge `combineAll` for staggered parallel inputs — Merge does a cross-product and mishandles inputs arriving at different times (often yielding 0 output). Use Merge only for true joins where you control both inputs' shape and timing (combine by position/key, with the `useDataOfInput` slot verified — see Phase 4).

**Branch independence:** each branch gets its own error output into the DLQ (Pattern 9). A failed branch must not block the others, and the rejoined output must say which branches succeeded and which failed — a confirmation that hides a failed branch is a lie.

**When NOT to fan out:** branches that depend on each other's output are not parallel — they are sequential. Fanning out a sequential dependency produces race bugs.

**Idempotency key:** the fan-out job ID, shared by all branches — a retried job must not re-run a branch that already succeeded.

**Example (ShopExample):** new order → fan out to rider dispatch + inventory decrement + customer notification → Aggregate → single confirmation naming all three outcomes.

---

## Pattern 8 — Human-in-the-loop

**When:** anything irreversible or money-moving — refunds, payouts, publishing, deleting, approving a discount, releasing an order to a rider when stock is uncertain.

**Spine:** `Trigger → Prepare decision packet → Wait for approval → Approved path / Rejected path → Log the decision`

**Skeleton:**

```
1. Trigger → prepare the decision packet (what, why, amount, who is affected, what happens if approved)
2. Wait node (n8n-nodes-base.wait) — pause the execution until a human responds
   — or a form / chat message the human answers (Slack interactive message, email approval link, n8n Form Trigger)
3. IF approved?
   ├─ true  → the action node(s) — the ONLY path that can execute the irreversible step
   └─ false → log the rejection, notify the requester, stop
4. Log — who approved, when, what was approved (audit trail, not optional)
```

**Rules:**
- The irreversible step exists ONLY on the approved branch. Never on the main path, never before the Wait.
- The Wait has a timeout with a defined expiry path (expire = reject, never expire = approve).
- The decision packet contains everything the approver needs — an approver who has to go look something up will approve blind or not at all.
- Approval is per decision, per run. A standing "always approve" is not approval.
- The agent that fetches third-party content must never share an execution with an ungated destructive tool (see Pattern 5's safety rule).

**Idempotency key:** the approval request ID — a duplicate approval callback must not execute the action twice.

**Example (ShopExample):** refund request over Tk 1,000 → prepare packet (order, amount, reason, customer history) → Wait for the user's approval in Slack → approved: process refund via Stripe, log approver + time → rejected: notify customer, log.

---

## Pattern 9 — Error handling & dead-letter queue (cross-cutting)

**When:** always. Every pattern gets this. It is listed as a pattern because it has its own workflow shape, not because it is optional.

**Spine (main workflow):** `Main flow → [Success path] / [Error Trigger → Error handler workflow]`

**Spine (error handler workflow):**

```
Error Trigger (n8n-nodes-base.errorTrigger)
  → Edit Fields — normalize the error (workflow, node, item, message, time)
  → IF transient? (429 / 5xx / timeout)
      ├─ true  → Wait with backoff → retry the failed step (bounded — see below) → if it still fails, DLQ
      └─ false → DLQ directly
  → DLQ — write the failed item to a store (database table / sheet / file) with full context
  → Notify — Slack/email to the owner, with a link to the DLQ row and the execution
```

**Retry budget (fixed, never open-ended):** max 3 tries, exponential backoff (2s → 4s → 8s, or 5m → 15m for scheduled work), then DLQ and stop. A retry loop without a budget is an infinite loop with a delay. `retryOnFail: true` on the node is the first layer; the error workflow is the second.

**Validation early exit:** bad input fails fast with a 400 response (Pattern 1) instead of travelling downstream and failing mysteriously in a database node.

**Continue On Fail:** per-node setting for best-effort steps where a single item failing must not kill the run — pair it with an error output into the DLQ, or the failure is silently swallowed.

**Circuit breaker:** after N consecutive failures of a dependency, stop calling it for a cooldown period and fail fast to the DLQ instead of hammering a dead API.

**DLQ discipline:** every DLQ row has workflow, node, item payload, error message, time, and retry count. The DLQ is reviewed on a schedule (Pattern 2) — a DLQ nobody reads is a trash can, not a safety net. Reprocessing a DLQ row re-runs it through the normal path with the same idempotency key.

**Example (ShopExample):** any workflow error → Error Trigger → log → notify the user on Slack → failed order write lands in the DLQ table → daily 9am scheduled workflow lists unprocessed DLQ rows for review.
