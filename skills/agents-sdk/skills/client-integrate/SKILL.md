---
name: client-integrate
description: "Use when connecting clients and outside systems to an Agents SDK agent: React client with useAgent/useAgentChat, MCP client and server, email handling, webhooks, push notifications, and human-in-the-loop approvals."
---

# Client + Integrate (Agents SDK, Phase 4)

Your job: connect the outside world to the agent built in phase 3 — the
client app, MCP, email, webhooks, and push. You write no agent-core code
(unless an integration forces a small change, which you report back) and
you deploy nothing. You return working integrations with proof each one
reaches the agent.

## What you receive

The phase-3 implement return (agent class, routes, `@callable` methods,
state shape, chat or not), the client app path (React app, Android app
calling over HTTP, or none yet), and which integrations this run must add.

## Steps

### 1. Retrieve before writing

For each integration in this run, fetch its current docs page from
`references/docs-index.md` with `browser.open` (at most 3 pages per topic).
Client SDK examples drift between versions — never write `useAgent` /
`useAgentChat` calls from memory. If a page fails to load, note it and use
the next source — never invent the API to fill the gap.

### 2. React client

```tsx
import { useAgent } from "agents/react";
import { useAgentChat } from "@cloudflare/ai-chat/react";

const agent = useAgent({ agent: "Chat", name: "my-chat" });
const { messages, input, handleSubmit } = useAgentChat({ agent });
```

- `agent` is the class name; `name` is the instance identity from the
  design (one per user, per order, per room).
- State from `useAgent` syncs automatically; RPC calls go through the
  `@callable` methods — do not build a parallel REST API for the same calls.
- For a non-React client (including the Android app), use the HTTP /
  WebSocket route directly: `/agents/{agent-name}/{instance-name}`. State
  the exact URL the client must call.
- Readonly connections: if some clients must never mutate state, wire
  `shouldConnectionBeReadonly` per the docs — do not rely on the client
  behaving nicely.

### 3. MCP — client and server

- **As a client:** connect the agent to MCP servers per the MCP client
  docs. List each server, what tools it exposes, and what the agent may do
  with them. An MCP server the user did not approve is not connected.
- **As a server:** build with `createMcpHandler` / `McpAgent`. Secure it
  per the securing-MCP docs (OAuth / proxy) before it is exposed publicly —
  an unauthenticated public MCP server is a defect, not a feature. Public
  exposure needs the user's explicit approval.
- Transports: Streamable HTTP, SSE, or RPC — pick per the docs for the
  installed version and state the choice.

### 4. Email

Email routing + the secure reply resolver let an agent receive and reply to
email. Before wiring it: confirm whose mailbox and domain it uses, and get
the user's approval — email is an outward action. Never send mail in a test
run to a real address without approval; use the user's own address for the
first test, and only with approval.

### 5. Webhooks and push notifications

- **Inbound webhooks:** receive and verify them (signature verification per
  the docs — unverified webhooks are rejected, never processed).
- **Push notifications:** Web Push + VAPID from the agent. The user approves
  the recipient list and the message content before any real push is sent.
  A scheduled task that pushes is still an outward action.

### 6. Human-in-the-loop approvals

Where the agent takes a consequential step (spending, sending, changing
shared state), gate it behind an approval flow (`needsApproval` /
elicitation) with a timeout. State the timeout and what happens on expiry
(the safe default is: do nothing, log it, and surface it to the user —
never auto-approve on timeout).

## Gate — client + integrate is done only when all of these hold

- [ ] Docs retrieved for every integration added (URLs recorded).
- [ ] Client connects to the right instance (`agent` + `name` stated, or
      the exact HTTP/WebSocket URL stated for non-React clients).
- [ ] State syncs to the client and RPC calls reach the agent (real
      `wrangler dev` evidence, or the exact error).
- [ ] MCP servers listed with approval status; a public MCP server is
      secured or explicitly not exposed.
- [ ] Email/webhook/push: recipient + content approved, or explicitly not
      sent in this run.
- [ ] Approval flows have a stated timeout and a safe on-expiry behaviour.
- [ ] No secret in code; no outward action taken without approval.

## Return schema

```markdown
## Client + Integrate: <agent class>
- Docs retrieved: <URL + date checked, per integration>
- Client: <framework + agent/name or exact URL>
- State sync: <proven / failed — evidence>
- RPC from client: <methods reachable — evidence>
- MCP client: <servers + approval status>
- MCP server: <exposed? secured how? approval?>
- Email: <wired? mailbox/domain? test sent? approval?>
- Webhooks: <inbound — verification on?>
- Push: <recipients + content approved? sent?>
- Human-in-the-loop: <gates + timeout + on-expiry behaviour>
- Not checked: <bullets>
- Open issues: <bullets>
```
