# Docs Index — retrieval map for the Agents SDK

**Rule:** fetch the page for the exact topic before implementing it, with
`browser.open`. At most 3 pages per topic. If a page fails to load, note it
and use the next source — never invent the API. If the docs and your memory
disagree, the docs win.

Base: `https://developers.cloudflare.com/agents/`

## Getting started

| Topic | URL | Use for |
|---|---|---|
| Docs home | `https://developers.cloudflare.com/agents/index.md` | Overview, where things live |
| Quick start | `https://developers.cloudflare.com/agents/getting-started/quick-start/index.md` | First agent, new project |
| Add to existing project | `https://developers.cloudflare.com/agents/getting-started/add-to-existing-project/index.md` | Install into an existing Workers app |
| Configuration | `https://developers.cloudflare.com/agents/runtime/operations/configuration/index.md` | `wrangler.jsonc`, bindings, assets, deployment |

## Agent core

| Topic | URL | Use for |
|---|---|---|
| Agents API | `https://developers.cloudflare.com/agents/runtime/agents-api/index.md` | Agent lifecycle, patterns, pitfalls |
| State | `https://developers.cloudflare.com/agents/runtime/lifecycle/state/index.md` | `setState`, `validateStateChange`, persistence |
| Routing | `https://developers.cloudflare.com/agents/runtime/communication/routing/index.md` | URL patterns, `routeAgentRequest` |
| Callable methods | `https://developers.cloudflare.com/agents/runtime/lifecycle/callable-methods/index.md` | `@callable`, RPC, streaming, timeouts |
| WebSockets | `https://developers.cloudflare.com/agents/runtime/communication/websockets/index.md` | Lifecycle hooks, hibernation |

## Execution

| Topic | URL | Use for |
|---|---|---|
| Schedule tasks | `https://developers.cloudflare.com/agents/runtime/execution/schedule-tasks/index.md` | `schedule()`, `scheduleEvery()`, cron |
| Workflows | `https://developers.cloudflare.com/agents/runtime/execution/run-workflows/index.md` | `AgentWorkflow`, durable multi-step tasks |
| Durable execution | `https://developers.cloudflare.com/agents/runtime/execution/durable-execution/index.md` | `runFiber()`, `stash()`, surviving DO eviction |
| Queue | `https://developers.cloudflare.com/agents/runtime/execution/queue-tasks/index.md` | Built-in FIFO queue, `queue()` |
| Retries | `https://developers.cloudflare.com/agents/runtime/execution/retries/index.md` | `this.retry()`, backoff/jitter |

## Chat

| Topic | URL | Use for |
|---|---|---|
| Chat agents | `https://developers.cloudflare.com/agents/communication-channels/chat/chat-agents/index.md` | `AIChatAgent`, streaming, tools, persistence |
| Client SDK | `https://developers.cloudflare.com/agents/communication-channels/chat/client-sdk/index.md` | `useAgent`, `AgentClient`, state, RPC, HTTP |
| Autonomous responses | `https://developers.cloudflare.com/agents/communication-channels/chat/autonomous-responses/index.md` | `saveMessages`, `waitUntilStable`, server-initiated turns |
| Resumable streaming | `https://developers.cloudflare.com/agents/communication-channels/chat/chat-agents/index.md#resumable-streaming` | Stream recovery on disconnect |

## Integrations

| Topic | URL | Use for |
|---|---|---|
| Email | `https://developers.cloudflare.com/agents/communication-channels/email/index.md` | Email routing, secure reply resolver |
| MCP client | `https://developers.cloudflare.com/agents/model-context-protocol/apis/client-api/index.md` | Connecting to MCP servers |
| MCP server | `https://developers.cloudflare.com/agents/model-context-protocol/apis/handler-api/index.md` | Building MCP servers with `createMcpHandler` |
| MCP transports | `https://developers.cloudflare.com/agents/model-context-protocol/protocol/transport/index.md` | Streamable HTTP, SSE, RPC transport options |
| Securing MCP | `https://developers.cloudflare.com/agents/model-context-protocol/guides/securing-mcp-server/index.md` | OAuth, proxy MCP, hardening |
| Webhooks | `https://developers.cloudflare.com/agents/communication-channels/webhooks/index.md` | Receiving external webhooks |
| Push notifications | `https://developers.cloudflare.com/agents/communication-channels/webhooks/push-notifications/index.md` | Web Push + VAPID from agents |
| Voice | `https://developers.cloudflare.com/agents/communication-channels/voice/index.md` | Experimental STT/TTS, `withVoice` |
| Browser tools | `https://developers.cloudflare.com/agents/tools/browser/index.md` | Experimental CDP browser automation |

## Patterns and operations

| Topic | URL | Use for |
|---|---|---|
| Human-in-the-loop | `https://developers.cloudflare.com/agents/concepts/agentic-patterns/human-in-the-loop/index.md` | Workflow approvals, elicitation, timeout handling |
| Client tools | `https://developers.cloudflare.com/agents/harnesses/think/client-tools/index.md` | Client-side tools, `autoContinueAfterToolResult` |
| Think | `https://developers.cloudflare.com/agents/harnesses/think/index.md` | Experimental higher-level chat agent class |
| Observability | `https://developers.cloudflare.com/agents/runtime/operations/observability/index.md` | Diagnostics-channel events |
| Cross-domain auth | `https://developers.cloudflare.com/agents/runtime/operations/cross-domain-authentication/index.md` | WebSocket auth, tokens, CORS |
| Readonly connections | `https://developers.cloudflare.com/agents/runtime/communication/readonly-connections/index.md` | `shouldConnectionBeReadonly` |

## Migrations

| Topic | URL | Use for |
|---|---|---|
| AI SDK v5 | `https://github.com/cloudflare/agents/blob/main/docs/agents/migration-to-ai-sdk-v5.md` | Upgrading `@cloudflare/ai-chat` |
| AI SDK v6 | `https://github.com/cloudflare/agents/blob/main/docs/agents/migration-to-ai-sdk-v6.md` | Upgrading `@cloudflare/ai-chat` |

## Code Mode

Code Mode (generate executable code instead of tool calls) has no single
stable docs page to pin here: fetch the current Cloudflare docs page for it
via `browser.search` ("Cloudflare Agents SDK Code Mode") before wiring it,
and verify the generated code runs only in the sandbox the docs describe.
