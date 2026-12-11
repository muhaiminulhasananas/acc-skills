---
name: agents-sdk
description: "Use when building, debugging, or reviewing stateful AI agents with the Cloudflare Agents SDK — Agent, AIChatAgent and McpAgent classes on Durable Objects, with persistent state, scheduling, workflows, MCP and streaming chat. Use it for creating a stateful agent, adding chat, scheduling, or RPC to a Workers app, or fixing an existing Agents SDK app that misbehaves. Do NOT use it for a plain stateless Worker or for Vercel-hosted code — the Agents SDK runs on Cloudflare Workers, not Vercel — and never use it to write SDK code from memory, since the SDK changes fast and this skill retrieves current docs first."
---

# Agents SDK (Muse)

Build stateful AI agents on Cloudflare Workers with the `agents` npm package.
One Durable Object instance = one agent instance, with SQLite-backed state
that survives restarts, eviction, and reconnects.

## The one rule this skill is built on

**Prefer retrieval over pre-training.** The Agents SDK changes fast — new
classes (`Think`), renamed packages, AI SDK v5/v6 migrations. Never write
Agents SDK code from memory alone. Before implementing anything, fetch the
current Cloudflare docs page for that exact topic from
`references/docs-index.md` with `browser.open`, and check the installed
`agents` / `@cloudflare/ai-chat` / `ai` versions in the project. If the docs
and your memory disagree, the docs win. If you cannot fetch the docs, say so
and stop — do not guess the API.

## When to use

- Build a new stateful agent: a chat agent, a per-user/per-order worker, a
  scheduled agent, an MCP server, an email-handling agent.
- Add state, scheduling, workflows, queues, RPC, or streaming chat to an
  existing Workers app.
- Debug an Agents SDK app: state not persisting, schedules not firing,
  streams dropping, RPC failing, deploys breaking.
- Review an Agents SDK codebase against current best practice.

## When NOT to use

- A plain stateless Worker or a simple API route — no agent needed.
- the user's usual stack is Vercel + Supabase. The Agents SDK runs on
  **Cloudflare Workers + Durable Objects, not Vercel**. If the user wants the
  agent on Vercel, say so plainly: either deploy the agent to Cloudflare and
  call it from Vercel over HTTP/WebSocket, or pick a different architecture.
  Do not pretend the `agents` package runs on Vercel.
- A native Android feature (ExampleApp is Kotlin on Android) — this skill
  is server-side only. A server agent can be a backend for the app, but it
  does not run inside the app.
- A quick one-line API question — fetch the one docs page directly instead
  of running all five phases.

## Stack fit — read before building

| the user's piece | Fit |
|---|---|
| ShopExample (delivery startup) | Good fit: one Durable Object per order/rider, live state synced to the customer app, scheduled reminders, queue for dispatch. The agent is the live order, not a database row. |
| ExampleApp (Android) | Server-side only: a chat/counsellor agent or a partner-alert agent can live on Cloudflare and be called from the app. Nothing here runs on the phone. |
| Vercel + Supabase | Different platform. Agents SDK = Cloudflare Workers. Bridge over HTTP/WebSocket, or keep the agent on Cloudflare and the web app on Vercel. |
| HSC Chemistry study (Bengali) | A chat agent can be a Bengali tutor with persisted conversation — but that is a product decision, not a study-pack task. Exam prep stays in Bengali, in files. |

## Capabilities at a glance

| Capability | API | Phase |
|---|---|---|
| Persistent state, auto-synced to clients | `this.state` / `this.setState()` + `validateStateChange` | implement |
| Direct SQLite for collections/history | `` this.sql`...` `` | implement |
| RPC over WebSocket | `@callable()` methods, streaming variant | implement |
| One-time / cron / interval tasks | `schedule()`, `scheduleEvery()` | implement |
| Sequential background work | `queue()` | implement |
| Durable multi-step work | `AgentWorkflow`, `runFiber()` / `stash()` | implement |
| Retry with backoff | `this.retry(fn, { maxAttempts })` | implement |
| Streaming chat with persistence | `AIChatAgent`, resumable streams | implement + client-integrate |
| MCP server | `createMcpHandler` / `McpAgent` | client-integrate |
| MCP client | MCP client API | client-integrate |
| Email in/out | Email routing + secure reply resolver | client-integrate |
| Webhooks, push notifications | Webhooks + Web Push / VAPID | client-integrate |
| Human-in-the-loop approvals | `needsApproval` / elicitation | client-integrate |
| Observability | `diagnostics_channel` events | verify-deploy |
| Code Mode (fewer tokens) | Generate code instead of tool calls | implement |
| Experimental | `Think`, voice STT/TTS, CDP browser tools | design (gate: only if the user explicitly asks) |

## Phases — one subagent per phase

Dispatch with `subagent.spawn`, brief = the sub-skill file path + full task
context (subagents don't inherit context). Sequential phases wait for the
previous handoff. A subagent's "success" report is never evidence on its own
— verify the files on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Design | `skills/design/SKILL.md` | Scope the agent, pick the agent type and state model, check stack fit, set budgets and stop conditions |
| 2. Scaffold | `skills/scaffold/SKILL.md` | Install, `wrangler.jsonc` bindings + migrations, env/secrets, minimal agent that deploys |
| 3. Implement | `skills/implement/SKILL.md` | Agent class, state + SQL, callable RPC, scheduling, queue, workflows, durable execution, chat, Code Mode |
| 4. Client + integrate | `skills/client-integrate/SKILL.md` | React client, MCP, email, webhooks, push, human-in-the-loop |
| 5. Verify + deploy | `skills/verify-deploy/SKILL.md` | Local dev, tests, observability, deploy, verification gates, handoff |

Small tasks skip phases: a debug task runs design (diagnose) → verify-deploy
only; a "which agent type?" question is design alone. Never run all five
phases on a one-question task.

## Fixed budgets

- Docs retrieval: at most 3 docs pages per topic, in `browser.open`, before
  writing code. If a page fails to load, note it and use the next source —
  never invent the API to fill the gap.
- Verification: every phase ends with its own gate (see each sub-skill). A
  gate that fails stops the run — the next phase does not start on a failed
  gate.
- Token discipline: Code Mode is the tool for token-constrained multi-tool
  work, not a reason to retry endlessly. If two implementation attempts fail
  the same gate, stop, report the exact error, and ask the user how to
  proceed instead of trying a third variation silently.

## Rules that never bend

- **Never claim what wasn't run or seen.** `wrangler dev` output, a deploy
  URL, a test result — report only what the tool actually returned.
- **Secrets stay out of chat and out of skill files.** API keys go in
  `wrangler secret put` / `.dev.vars` (never committed), never pasted in chat,
  never in code. No passwords or tokens in any file this skill writes.
- **Migrations are append-only.** Never edit an old migration tag — always
  add a new tag. Each agent class needs its own Durable Object binding +
  migration entry.
- **Do NOT enable `experimentalDecorators` in tsconfig** — it breaks
  `@callable`. (This is the original's best gotcha; keep it.)
- **Approval before any outward action.** Deploying, sending email, sending
  a push notification, calling a paid model, or exposing an MCP server
  publicly all need the user's explicit go-ahead first. Building locally
  does not.
- **Experimental features are gated.** `Think`, voice, and browser tools are
  experimental: use them only when the user explicitly asks, and label the
  result experimental.
- **State is not a database.** Synced state is for what clients need
  immediately; larger collections, history, and queries belong in SQL.
  Validate every state change in `validateStateChange` — reject invalid
  updates there, never silently fix them.
- **Bengali for study work.** If the agent being built is a study/exam
  helper, its user-facing strings and any handoff doc are in Bengali.

## Worked examples

**Example 1 — build: ShopExample live-order agent.** One Durable Object per
order (`/agents/order/order-4821`): state `{ status, rider, etaMinutes,
items }` synced to the customer app; `scheduleEvery(30,
"pollRiderLocation")` updates ETA; `queue("notifyCustomer")` sends status
changes in order; a `validateStateChange` rejects backwards status jumps
(delivered → preparing). Design picks `Agent` (not `AIChatAgent` — no chat
needed); scaffold wires the `Order` binding + migration; implement adds
state, schedule, queue; client-integrate wires `useAgent` in the customer
app; verify-deploy runs `wrangler dev`, drives one order through its full
lifecycle, and checks the state broadcast reaches the client before
deploying.

**Example 2 — debug: "my agent's scheduled task never fires."** Small task,
so only two phases run. Design (diagnose) fetches the schedule-tasks docs
page and checks the obvious causes in order: is the method name in
`schedule()` spelled exactly like the method on the class, does the class
have a migration entry, and did the Durable Object get evicted before the
task ran (eviction vs a missing schedule are different failures). It finds
the cause — the migration tag lists the class, but the binding name in
`wrangler.jsonc` does not match the class name — and hands that finding to
verify-deploy, which fixes the binding, re-runs `wrangler dev`, triggers the
schedule, and records the task actually running before the run is called
done. No scaffold, implement, or client phase runs: the code was already
right, the wiring was wrong.

## Return contract

Every run ends with: what was built/changed (files + line refs), the docs
pages retrieved (URL + date checked), verification evidence (commands run +
their real output, or "not run" with the reason), what was NOT checked, and
the next step the user needs to take (e.g. `wrangler secret put`, deploy
approval). No deploy URL is reported unless a deploy actually ran.

## References

- `references/docs-index.md` — the retrieval map: every topic → current
  Cloudflare docs URL. Fetch before implementing.
- `references/verification-checklist.md` — the gates each phase must pass.
