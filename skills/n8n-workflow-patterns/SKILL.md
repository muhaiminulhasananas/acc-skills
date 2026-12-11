---
name: n8n-workflow-patterns
description: "Proven n8n workflow patterns as reusable templates — webhook receive-process-respond, scheduled sync, HTTP API integration, database sync and ETL, AI agent workflows, batch processing, fan-out/fan-in, human-in-the-loop approval, and error handling with a dead-letter queue. Use when building, designing, or fixing an n8n workflow, choosing a workflow pattern, or turning an automation idea into an importable workflow. Do NOT use for a one-off Zapier automation when no n8n instance exists, for n8n MCP tool calls, or for validating a finished workflow — those belong to the Zapier route, n8n-mcp-tools-expert, and n8n-validation-expert."
---

# n8n Workflow Patterns (Muse)

Proven workflow architectures as reusable templates — pick the pattern, design it into a node skeleton, harden it, verify it, then deliver importable workflow JSON. Built from the `n8n-workflow-patterns` skill in czlonkowski/n8n-skills (6,651 stars, read in full 2026-11-16: SKILL.md plus all five pattern files — webhook_processing, http_api_integration, database_operations, ai_agent_workflow, scheduled_tasks — and its README; 3,375 lines), rewritten as a Muse-native skill. No line is copied from the original.

## The honest prerequisite — read this first

There is **no n8n connector and no n8n MCP server in Muse**. This skill authors workflows; it does not run n8n, host it, or connect any account. Two routes out of every job:

- **Route A — n8n instance exists.** The user has a running n8n instance (self-hosted or n8n Cloud). This skill delivers an importable workflow JSON file the user imports, plus the exact credentials and settings they must fill in themselves. If the user supplies their instance URL and API key for that run only, the workflow can also be pushed through n8n's own REST API — the key is never stored, never written into a file, never pasted into chat history as a value.
- **Route B — no n8n instance.** Say so plainly, in the first reply, and offer the Zapier route instead: Zapier is the connected automation app here, and most webhook / scheduled / API patterns in this skill have a direct Zapier equivalent (trigger → action → filter → paths). Never pretend an n8n workflow ran when it did not.

Decide the route in Phase 1 (select) — never assume one. A pattern delivered for the wrong route is wasted work.

## When to use

- The user asks to build, design, or fix an n8n workflow, or to automate a process with n8n.
- The user asks which pattern fits, how to structure a workflow, or how to handle webhooks, schedules, API calls, database sync, AI agents, big batches, parallel branches, approvals, or failures.
- The user wants a reusable template: "give me the webhook pattern I can reuse for every Stripe event", "the scheduled-sync shape for ShopExample orders".
- The user asks to speed up a slow workflow or a large-item-count run (batchSize, fan-out, per-item vs all-items).

## When NOT to use

- A one-off automation with no n8n instance and no wish to set one up — use the Zapier route (Route B) instead of building n8n JSON.
- Working through n8n's MCP tools (searching nodes, creating a workflow on a live instance, inspecting executions) — that is **n8n-mcp-tools-expert**, and it needs its own prerequisite gate.
- Validating a finished workflow or fixing a validation error — that is **n8n-validation-expert**.
- Writing expressions (`$json.body.email`, `$fromAI`, JMESPath) — that is **n8n-expression-syntax**.
- Deep AI-agent design (tool choice, system prompts, memory, RAG) — this skill covers where the agent sits in the architecture only. The original points that depth at a separate `n8n-agents` skill, which does not exist in Muse; this skill does not duplicate it and says so instead of pretending the depth is here.

## The 8 core patterns + error handling

| # | Pattern | Spine | Use when |
|---|---|---|---|
| 1 | Webhook → process → respond | Webhook → Validate → Transform → Respond/Notify | An external system pushes an event: form, Stripe payment, GitHub push, chat command |
| 2 | Scheduled sync | Schedule → Fetch → Process → Deliver → Log | Recurring work: daily reports, periodic sync, cleanup, monitoring |
| 3 | HTTP API integration | Trigger → HTTP Request → Transform → Action → Error Handler | Fetching from REST APIs, syncing with third parties, data pipelines |
| 4 | Database operations | Schedule → Query → Transform → Write → Verify | Syncing databases, ETL, scheduled queries, backups |
| 5 | AI agent workflow | Trigger → AI Agent (model + tools + memory) → Output | Conversational AI, AI with tool access, multi-step reasoning |
| 6 | Batch processing | Prepare → SplitInBatches → Process per batch → Accumulate → Aggregate | Large datasets, API page limits, nested loops (categories × pages) |
| 7 | Fan-out / fan-in | Trigger → Split/parallel branches → Merge or Aggregate → Output | Independent work that can run in parallel and must rejoin |
| 8 | Human-in-the-loop | Trigger → Prepare → Wait for approval → Approved path / Rejected path | Anything irreversible or money-moving: refunds, payouts, publishing, deleting |

**Error handling is cross-cutting, not optional:** every pattern gets an error path — Error Trigger workflow → log → notify → dead-letter queue (DLQ) for failed items, with a bounded retry budget. See Phase 3 (harden). A workflow with no error path is unfinished.

Full node skeletons, settings, and gotchas for each pattern live in `references/pattern-catalog.md`. The main skill never re-lists them; the design phase reads the catalog entry it needs.

## Phases — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Select | `skills/select/SKILL.md` | Route A/B decision, pattern selection by decision tree, scope and effort tier, what is still unknown |
| 2. Design | `skills/design/SKILL.md` | Turn the chosen pattern into a node skeleton + data contract + the workflow JSON file |
| 3. Harden | `skills/harden/SKILL.md` | Error paths, DLQ, retries with a budget, idempotency, HMAC/auth, human gates, secrets rules |
| 4. Verify | `skills/verify/SKILL.md` | Connection check, test with safe data, validation gate, silent-bug checklist — never claim what was not run |
| 5. Deliver | `skills/deliver/SKILL.md` | Importable JSON, import steps, Zapier translation on Route B, handoff doc, what was not checked |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

## Effort tiers — scale to the job

| Tier | When | What ships |
|---|---|---|
| quick | One pattern, one trigger, under 6 nodes, no money moving | All 5 phases compressed into one pass; verification is the checklist only, no test execution required |
| standard | The default: a real automation, 6–12 nodes, or a side effect | All 5 phases, test with sample data, full return contract |
| deep | Money, deletions, customer data, or 11+ nodes | All 5 phases + a dry-run review with the user before activation, DLQ tested with a forced failure |

Never run a deep tier on a quick question. Never present a quick tier as a verified workflow.

## Worked examples

**Example 1 — ShopExample, Stripe payment webhook (standard tier).** A Stripe payment succeeds; ShopExample must mark the order paid in Supabase and confirm to the customer. Select picks Pattern 1 (webhook → process → respond) on Route A. Design: Webhook (Stripe Trigger or Webhook + HMAC verify) → IF signature valid → HTTP Request / Supabase upsert order → Respond 200. Harden: idempotency key = Stripe event ID (a retried event must not double-mark or double-notify), Error Trigger → DLQ, respond 200 only after the write, 401 on a bad signature. Verify: test with a Stripe test-mode event, confirm the order row, confirm a replayed event changes nothing. Deliver: importable JSON + import steps. If the user has no n8n instance, Route B: the same shape as a Zap (Stripe trigger → filter → Supabase/database action → notify), delivered as Zapier steps instead.

**Example 2 — Daily ShopExample sales report (quick tier).** Schedule 8am Asia/Dhaka → fetch yesterday's orders → Summarize totals per zone → email/Slack the report → log the run. Pattern 2. Timezone is set on the workflow, not assumed — Asia/Dhaka, never the server default.

**Example 3 — New-order fan-out (deep tier).** One new order must fan out to rider dispatch, inventory decrement, and customer notification in parallel, then rejoin for a single confirmation. Pattern 7: Split Out / parallel branches → Aggregate (not Merge `combineAll` — see the catalog gotcha) → confirmation. Harden: each branch has its own error output into the DLQ; a failed inventory branch must not block the rider branch, and the confirmation must say which branches succeeded.

## Rules that never bend

- **Route first, pattern second.** No workflow JSON is authored before the Route A/B decision is recorded.
- **Secrets never go in text fields.** Credentials live in n8n's credential store, never in node parameters, IF conditions, or workflow JSON. A webhook secret is verified with HMAC over the raw body, never by comparing a token in an IF node.
- **Idempotency on every webhook that writes.** A retried delivery must be a no-op the second time. If the pattern cannot name its idempotency key, it is not ready.
- **Validation passing is necessary, not sufficient.** A workflow can validate clean and still drop items, wire a Merge wrong, or send the wrong response. Verify the connections and test with real-shaped data — see Phase 4.
- **Real side effects fire during a test.** Writes commit, messages send, APIs are called. Confirm with the user before any test with a user-visible side effect, or test against safe data first.
- **Approval before any outward action.** Activating a workflow, sending a message or email, charging, refunding, deleting — all need the user's explicit approval for that run.
- **Never claim what was not run or seen.** No "tested and working" without an execution to point at. A workflow delivered without a test run is labelled untested, with the exact test the user should run.
- **Native nodes first.** Filter, IF, Switch, Edit Fields, Summarize, Aggregate, Merge, Remove Duplicates, Sort, Limit before Code. A Code node needs a one-line `Why Code:` note.
- **Token discipline.** Fixed budgets per phase (see each sub-skill). Never pad work, never retry endlessly — a bounded retry budget with an explicit stop, then report and stop.
- **Bengali delivery for study/exam work.** Workflow explanations for the user's HSC work are in Bengali; workflow JSON, node names, and expressions stay in English exactly as n8n expects them.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase; phases run in order.
- `muse.read` / `muse.write` / `muse.exec` — author and inspect workflow JSON under `~/workspace/`; validate JSON with `python3 -m json.tool`.
- `browser.search` / `browser.open` — check n8n node docs or a provider's webhook docs when the catalog does not cover a case; copy URLs verbatim, never guess them.
- Zapier connector — the Route B execution path; read its connector doc before proposing Zapier steps.
- `n8n-mcp-tools-expert`, `n8n-validation-expert`, `n8n-expression-syntax`, `n8n-skills` — sibling skills; hand off to them for their jobs instead of duplicating them.

## Return contract

Every run returns, in this shape:

```
Pattern: <name + number>
Route: A (n8n instance) / B (Zapier) + why
Workflow file: <path to importable JSON, or "none — Route B">
Nodes: <count> — <one-line spine>
Idempotency key: <what it is, or "n/a — read-only workflow">
Error path: <Error Trigger → DLQ → notify, with retry budget>
Test status: tested <what ran, what it proved> / UNTESTED <exact test to run>
Not checked: <what was not verified>
Activation: needs user approval / activated <when, by whom>
```

## What the original lacked (fixed here)

- The original assumes Claude Code's n8n MCP tools (`search_nodes`, `validate_workflow`, `n8n_create_workflow`) and sibling Claude skills exist. In Muse they do not — this skill gates on a real instance and offers the Zapier route.
- The original has no human-in-the-loop pattern and no fan-out/fan-in pattern — both are first-class here.
- Error handling is scattered across the original's five files; here it is one hardening phase with a DLQ and a bounded retry budget.
- The original has no idempotency rule, no return contract, no budgets, and no "never claim what wasn't run" rule — all added.
- The original's usage statistics (e.g. "Webhook — 35%") are its own reported figures, not verified facts; this skill does not repeat them as fact.
- The original is one flat SKILL.md plus five reference docs; this skill is phased (select → design → harden → verify → deliver), one agent per phase.
