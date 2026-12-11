---
name: implement
description: "Use when writing the agent itself: Agent/AIChatAgent classes, typed state and SQL, callable RPC, scheduling, queues, workflows, durable execution, retries, and Code Mode."
---

# Implement (Agents SDK, Phase 3)

Your job: write the agent's server-side behaviour from the phase-1 design
on the phase-2 skeleton. You write no client code (that is phase 4) and you
deploy nothing (that is phase 5). You return working agent code with proof
each behaviour runs.

## What you receive

The phase-1 design and the phase-2 scaffold (project path, installed
versions, bindings, migration tags, secrets status). Which behaviours this
run must add — state, RPC, scheduling, queue, workflow, chat, Code Mode.

## Steps

### 1. Retrieve before writing

For each behaviour in this run, fetch its current docs page from
`references/docs-index.md` with `browser.open` (at most 3 pages per topic).
Check the installed SDK versions against the docs. If the docs and your
memory disagree, the docs win. If a page fails to load, note it and use the
next source — never invent an API to fill the gap.

### 2. State — typed, validated, split correctly

```typescript
import { Agent, callable } from "agents";

type State = { count: number };

export class Counter extends Agent<Env, State> {
  initialState = { count: 0 };

  validateStateChange(nextState: State, source: Connection | "server") {
    if (nextState.count < 0) throw new Error("Count cannot be negative");
  }

  onStateUpdate(state: State, source: Connection | "server") {
    console.log("State updated:", state);
  }
}
```

- Type state: `Agent<Env, State>`. Untyped state is a bug waiting to happen.
- `validateStateChange` rejects invalid updates — never silently fix them.
- `onStateUpdate` reacts to accepted updates only; it is not validation.
- `setState` persists to SQLite and broadcasts to clients automatically.
- **State is not a database.** Synced state is for what clients need
  immediately. Larger collections, history, and queries go in SQL:

```typescript
const rows = this.sql`SELECT * FROM users WHERE id = ${id}`;
```

### 3. Callable RPC

```typescript
@callable()
async myMethod() { /* ... */ }

@callable({ streaming: true })
async stream(res) { /* ... */ }
```

- Prefer `@callable` over hand-rolled WebSocket message handling.
- Streaming RPC is for non-chat output; chat uses `AIChatAgent` instead.
- Check the current docs for timeout behaviour on the installed version —
  do not state a timeout from memory.

### 4. Scheduling, queue, workflows, durable execution

| Need | API |
|---|---|
| Run once after a delay / at a date | `await this.schedule(60, "task", payload)` |
| Calendar recurrence | `await this.schedule("0 * * * *", "task", payload)` |
| Fixed cadence | `await this.scheduleEvery(30, "poll")` |
| Cancel a scheduled task | `this.cancelSchedule(id)` |
| Sequential background work | `this.queue("handler", payload)` |
| Multi-step work that must survive eviction | `await this.runWorkflow("ProcessingWorkflow", params)` / `await this.runFiber("name", async (ctx) => { ... })` with `stash()` |
| Retry with backoff + jitter | `await this.retry(fn, { maxAttempts: 5 })` |

- Schedule vs queue: time-based → `schedule()`; sequential processing →
  `queue()`. Say which one you used and why.
- Retries are bounded: always pass an explicit `maxAttempts`. No unbounded
  retries, ever.
- A scheduled task that does external work (email, push, paid model call)
  is an outward action — it runs only under the approval the user gave for
  this agent. If no approval exists, the task logs and skips instead of
  acting.

### 5. Streaming chat — AIChatAgent

Use `AIChatAgent` when the agent is a chat agent. It adds streaming chat
with automatic message persistence and resumable streams.

```typescript
import { AIChatAgent } from "@cloudflare/ai-chat";
import { routeAgentRequest } from "agents";
import { streamText, convertToModelMessages } from "ai";
import { openai } from "@ai-sdk/openai";

export class Chat extends AIChatAgent<Env> {
  async onChatMessage(onFinish) {
    const result = streamText({
      model: openai("gpt-4o"),
      messages: await convertToModelMessages(this.messages),
      onFinish
    });
    return result.toUIMessageStreamResponse();
  }
}
```

- Prefer streaming: `streamText` + `toUIMessageStreamResponse()`.
- Forward the request abort signal to the model call so cancellation stops
  generation.
- Treat client reconnection and Durable Object eviction as separate
  recovery cases — do not conflate them.
- Check the AI SDK migration docs (v5/v6) when touching an existing chat
  agent; the `@cloudflare/ai-chat` surface changed between versions.
- If the chat agent is a Bengali study helper, its system prompt and
  user-facing strings are in Bengali.

### 6. Code Mode — generate code instead of tool calls

Use Code Mode when the agent chains many tool calls, needs conditional logic
across tools, orchestrates several MCP servers, or the token budget is
constrained. It generates executable JavaScript instead of one tool call
per step, which cuts round-trips and token usage. Fetch
`references/docs-index.md` → Code Mode page before wiring it, and verify
the generated code runs in the sandbox the docs describe — never execute
model-generated code outside the sanctioned path.

## Gate — implement is done only when all of these hold

- [ ] Docs retrieved for every behaviour added (URLs recorded).
- [ ] State typed; `validateStateChange` rejects the invalid updates the
      design named; state-vs-SQL split follows the design.
- [ ] Every `@callable` method is reachable over WebSocket (or the exact
      failure is reported).
- [ ] Every schedule/queue/workflow/fiber added has a bounded retry policy.
- [ ] Chat (if any): streaming works, messages persist across a reconnect,
      abort cancels generation.
- [ ] No secret in code; no outward action wired without approval.
- [ ] `wrangler dev` still serves the agent route after the changes (real
      output recorded).

## Return schema

```markdown
## Implement: <agent class>
- Docs retrieved: <URL + date checked, per behaviour>
- Files changed: <path + what changed>
- State: <type + validation rules implemented>
- SQL: <tables/queries added, or "none">
- RPC: <@callable methods + streaming or not>
- Execution: <schedules / queue / workflows / fibers + retry limits>
- Chat: <AIChatAgent details, or "not a chat agent">
- Code Mode: <used / not used + why>
- Dev proof: <commands run + real output, per behaviour>
- Not checked: <bullets>
- Open issues: <bullets>
```
