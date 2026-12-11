---
name: design
description: "Use when starting any Agents SDK task, before writing code: scope the agent, pick the agent type and state model, check stack fit against the user's Vercel + Supabase setup, and set budgets and stop conditions."
---

# Design (Agents SDK, Phase 1)

Your job: turn the user's request into a buildable agent design. You write
no implementation code. You return a design the scaffold phase can build from.

## What you receive

The user's request, plus any context the orchestrator has (earlier
conversation, the user's own records it already checked, existing code it
already read).

## Steps

### 1. Check what is already known

- Run `muse.memory_search` on the request's topic first. The user's own
  records outrank a web guess — if a ShopExample rollout decision, a ExampleApp
  Tracker constraint, or an earlier agent design already answers part of the
  question, say so and narrow the design to only what is still unknown.
- If an existing Workers/agent codebase was named, read it (`muse.read`)
  before designing — note installed `agents` / `@cloudflare/ai-chat` / `ai`
  versions from `package.json`.

### 2. Decide whether an agent is the right shape

Ask, in order:

1. Does something need to live longer than one request — a conversation, a
   live order, a per-user session? If no, recommend a plain Worker route
   instead and stop. Do not build an agent for a stateless job.
2. Does it need to push state to clients in real time? If yes, an agent
   earns its keep. If no, a Worker + Supabase/D1 may be simpler — say so.
3. Is it chat? Only chat justifies `AIChatAgent`.

### 3. Pick the agent type

| Use case | Base class | Package |
|---|---|---|
| Custom state + RPC, no chat | `Agent` | `agents` |
| Chat with message persistence | `AIChatAgent` | `@cloudflare/ai-chat` |
| Building an MCP server | `McpAgent` / `createMcpHandler` | `agents/mcp` |
| Higher-level chat, experimental | `Think` | `@cloudflare/think` — only if the user explicitly asks |

One agent class = one Durable Object class = one binding + one migration
entry. Name each agent class now (e.g. `Order`, `Chat`, `Counter`).

### 4. Design the state model

- **Synced state** (`this.state`): small, client-visible, changes often.
  Type it: `Agent<Env, State>`. Write the `State` type and its
  `initialState` now.
- **SQL** (`` this.sql`...` ``): collections, history, anything queried.
  List the tables now.
- **Validation**: write the `validateStateChange` rules now — which updates
  are rejected, in plain words (e.g. "status may never move backwards").
  Invalid updates are rejected, never silently fixed.
- **Instance identity**: what names an instance — one per user, per order,
  per room? That decides the URL (`/agents/order/order-4821`) and the
  `useAgent({ agent, name })` call.

### 5. Pick the execution shape

- One-off later work → `schedule(delay, method, payload)`.
- Calendar recurrence → `schedule(cron, ...)`.
- Fixed cadence → `scheduleEvery(seconds, ...)`.
- Sequential background work → `queue(handler, payload)`.
- Multi-step work that must survive eviction → `AgentWorkflow` or
  `runFiber()` / `stash()`.
- Retry policy: `this.retry(fn, { maxAttempts })` — state the max attempts
  now. No unbounded retries, ever.

### 6. Check stack fit — say it plainly

- Agents SDK runs on **Cloudflare Workers + Durable Objects, not Vercel**.
  If the user expects it on Vercel, record the decision: deploy the agent to
  Cloudflare and call it from Vercel over HTTP/WebSocket, or choose a
  different architecture. Never promise the `agents` package on Vercel.
- If the agent is a backend for the Android app (ExampleApp), it is
  server-side only — it never runs on the phone.
- If the user asked for an experimental feature (Think, voice, browser
  tools), flag it as experimental and confirm the user still wants it.

### 7. Set budgets and stop conditions

- Docs to retrieve in later phases: at most 3 pages per topic.
- Implementation attempts: if two attempts fail the same verification gate,
  stop and report the exact error instead of trying a third variation.
- Outward actions (deploy, email, push, public MCP exposure, paid model
  calls) need the user's explicit approval — record which ones this task
  will need, so the orchestrator asks before that phase runs.

## Gate — design is done only when all of these hold

- [ ] Agent vs plain Worker decision written down, with the reason.
- [ ] Agent type + class name(s) chosen, with the package for each.
- [ ] `State` type + `initialState` + `validateStateChange` rules written.
- [ ] SQL tables listed, or "no SQL needed" stated.
- [ ] Instance identity (what `name` is) stated.
- [ ] Execution shape (schedule / queue / workflow / fiber) chosen, with
      retry limits.
- [ ] Stack-fit verdict written (Cloudflare vs Vercel, server vs phone).
- [ ] Approval list written (what later phases must ask before doing).

## Return schema

```markdown
## Design: <agent name>
- Verdict: agent / plain Worker (+ reason)
- Agent type: <class> from <package> (+ why, + experimental flag if any)
- Instances: one per <what>; URL pattern: /agents/<name>/<instance>
- State type: <TypeScript type> / initialState: <value>
- Validation rules: <bullets>
- SQL tables: <list or "none">
- Execution: <schedule | queue | workflow | fiber> (+ retry limits)
- Client: <who connects, with what>
- Stack fit: <Cloudflare / Vercel bridge / Android backend>
- Approvals needed later: <list>
- Open questions: <anything the user must still decide>
- Already known (from memory/code): <bullets>
```
