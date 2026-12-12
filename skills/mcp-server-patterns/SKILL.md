---
name: mcp-server-patterns
description: Build and debug Model Context Protocol servers — tools, resources, and prompts with schema validation, stdio vs Streamable HTTP transport choice, structured errors, and least-privilege design. Use when creating an MCP server, adding tools/resources, choosing transport, or fixing registration/connection problems.
---

# MCP Server Patterns

An MCP server exposes three kinds of surface to a model: **tools** (actions it can invoke), **resources** (read-only data it can fetch), and **prompts** (parameterised templates a client can offer). Design each deliberately — everything you expose is something a model, possibly steered by untrusted content, can reach.

> The SDKs evolve quickly. Check the official MCP documentation (modelcontextprotocol.io) or your SDK's current release notes for exact registration signatures before writing code; method names have changed across versions (`tool()` vs `registerTool()` and friends). Pin the SDK version you build against.

## Design workflow

### 1. Decide the surface before the code
- Action with side effects → tool. Data the model reads → resource. Reusable instruction scaffold → prompt.
- One tool, one job, named as a verb phrase (`search_orders`, not `orders`). If a tool needs a mode flag to do unrelated things, split it.
- Write the description for the model: what it does, when to use it, what it returns, and its limits/costs. Vague descriptions cause wrong-tool calls.
- Least privilege: scope credentials to what the tools need, prefer read-only where possible, and never expose a generic "run command/query" tool when a specific one will do.

### 2. Schema-first inputs
Validate every input with a schema (Zod in TypeScript, pydantic in Python, or the SDK's preferred form): types, ranges, enums, required vs optional. Reject with a message the model can act on ("`limit` must be 1–100") rather than a stack trace. Validate again at the boundary even if the client "should" send clean data — tool arguments are untrusted input, and path/URL arguments need traversal/SSRF checks before use.

### 3. Transport choice
| Transport | Use when |
|---|---|
| stdio | Local clients (desktop apps, editor extensions); server runs as a child process |
| Streamable HTTP | Remote/shared servers; needs auth, TLS, and session handling |
| Legacy HTTP/SSE | Only for backward compatibility with older clients |

Keep tool/resource logic transport-independent; the entrypoint picks the transport. That separation makes the same server testable in-process and deployable either way.

### 4. Errors, idempotency, cost
- Return structured errors distinguishing bad input (model can fix and retry), not-found, and upstream failure (retry later). Never leak secrets, internal paths, or raw stack traces in error text.
- Prefer idempotent tools so client retries are safe; where an action is not idempotent (send, charge, delete), say so in the description and consider a confirmation/idempotency-key parameter.
- For tools calling paid/rate-limited APIs, document cost in the description, enforce server-side limits, and cache where freshness allows.

### 5. Minimal TypeScript shape
```ts
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";

const server = new McpServer({ name: "orders", version: "1.0.0" });

server.registerTool(
  "search_orders",
  {
    description: "Search orders by customer email. Read-only. Returns up to `limit` summaries.",
    inputSchema: { email: z.string().email(), limit: z.number().int().min(1).max(100).default(20) },
  },
  async ({ email, limit }) => {
    const orders = await findOrders(email, limit);
    return { content: [{ type: "text", text: JSON.stringify(orders) }] };
  },
);

await server.connect(new StdioServerTransport());
```
Adapt registration calls to your pinned SDK version. Note: with stdio, stdout is the protocol channel — log to stderr only, or you corrupt the stream.

## Debugging checklist

- Client can't see tools: server failing at startup (check stderr), wrong command/path in client config, or registration after `connect`.
- Calls hang: blocking work in a handler, stdout logging on stdio, or an upstream call with no timeout — set timeouts on every external call.
- Schema rejections: log the received arguments (redacted) server-side; models often send numbers as strings or omit "optional" fields your schema actually requires.
- Works locally, fails remotely: auth/session handling on HTTP transport, or a proxy buffering the stream.

## Verification gate

- [ ] Each tool/resource/prompt has a model-facing description with limits and return shape.
- [ ] Inputs schema-validated; path/URL args checked for traversal/SSRF; errors structured and secret-free.
- [ ] Credentials least-privilege; destructive tools identified as such (and gated if the client supports confirmation).
- [ ] Transport matches deployment; stdio server logs only to stderr.
- [ ] Tested with a real client or inspector: list tools, call each once, force one error of each kind.
- [ ] SDK version pinned; upgrade path noted.

## Pitfalls

- Exposing a god-tool (`execute_sql`, `run_shell`) because it's faster to build.
- Returning unbounded result sets that blow the model's context — cap and paginate.
- Treating tool descriptions as documentation for humans only; the model is the reader.
- Assuming the client validates input for you.
- Building HTTP transport without authentication because "it's internal".
