---
name: n8n-ai-agents
description: "Use when building or editing an AI agent inside n8n — an AI Agent node, LLM chain, Text Classifier, Information Extractor, RAG retrieval, or a Custom Code Tool — and whenever the user mentions AI agents, LLM tool calling, $fromAI, system prompts, agent memory, sessionId, structured JSON output, output parsers, human-in-the-loop review, or a chat bot in n8n. Covers node choice, the model/memory/tools/outputParser slots, tool design, memory, guardrails, and verification. Do NOT use for building a workflow with no AI node, for running or testing a workflow on an n8n instance (this skill produces workflow JSON for the user to import — it cannot execute n8n), or for picking a different automation platform. Triggers on 'Wrong output type returned', 'No execution data available', and 'the agent will not use my tool'."
---

# n8n AI Agents (Muse)

Build AI-agent nodes inside n8n the right way: the AI Agent node (`@n8n/n8n-nodes-langchain.agent`), its model / memory / tools / outputParser sub-node slots, the chains and classifiers you reach for instead, and the Custom Code Tool (`.toolCode`) that agents call for pure computation.

## Honest scope — read first

- **There is no n8n connector here.** This skill cannot connect to, run, validate, or test anything on an n8n instance. It produces workflow JSON, node parameters, system prompts, and tool descriptions that the user pastes into his own n8n canvas and tests there.
- **What it needs to run:** an n8n instance (self-hosted or n8n Cloud) plus LLM credentials entered in the n8n UI (OpenAI, Anthropic, OpenRouter, or another chat-model provider). Credentials are entered by the user in n8n, never pasted in chat, never written into skill files.
- **Never claim a workflow was validated, tested, or executed** unless the user reports the result from his n8n instance. Deliverables are designs and JSON to import, labelled as untested until he runs them.
- **Node versions and model availability shift between n8n releases.** When a version-dependent fact matters (a node field, a typeVersion, a model name), verify it against the live n8n docs with `browser.search` / `browser.open` and say when it was checked. When verification is impossible, label the value as a placeholder to confirm on the target instance.

## When to use

- the user asks to build, fix, or review an AI agent, LLM chain, Text Classifier, Information Extractor, or RAG setup in n8n.
- He mentions AI agents, LLM with tools, tool calling, `$fromAI`, system prompts, agent memory, `sessionId`, structured/JSON output, an output parser, RAG, a vector store, a chat assistant/bot, or human-in-the-loop review.
- He hits an agent error: the agent ignores a tool, returns malformed JSON, loops on its own messages, crosses conversations, or a Code Tool throws `"Wrong output type returned"`.

## When NOT to use

- A workflow with no AI node — use plain n8n workflow design instead.
- Running, testing, or deploying a workflow — this skill cannot reach his n8n instance; hand him the JSON and the test steps.
- Choosing between n8n and another automation platform — that is a platform decision, not an agent-design task.
- Writing the Code node (`n8n-nodes-base.code`) for ordinary workflow logic — that node has a different contract from the Code Tool; only use the code-tool phase when the code runs as an agent-invoked tool.

## Effort tiers — scale to the task

| Tier | When | Phases run |
|---|---|---|
| quick | One narrow question: a single error message, one tool description, one node choice | Answer directly from the relevant sub-skill; no phase dispatch, no workflow JSON unless asked |
| standard | The default: design or fix one agent with its tools, memory, and output | Phases 1–4, then 6 (verify). Phase 5 only when a Code Tool is involved |
| deep | A production chat agent: shell + core + sub-agents, human review, RAG | All 6 phases in order; phase 4 returns a guardrail decision list for the user to approve before phase 6 |

Never run a deep tier on a quick question. Never present a quick-tier answer as a verified design.

## Phases — one subagent per phase

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents do not inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Design | `skills/design/SKILL.md` | Pick the right node (Agent vs chain vs classifier vs extractor), the sub-node slots, model, `maxIterations`, effort tier |
| 2. Tools | `skills/tools/SKILL.md` | Choose the tool type per capability, write names/descriptions, `$fromAI` anatomy, plumbed params, sub-workflow tools |
| 3. Prompts + memory | `skills/prompts-memory/SKILL.md` | System-prompt discipline, memory type and `sessionKey`, structured output with autoFix and a fixer model |
| 4. Guardrails + chat | `skills/guardrails-chat/SKILL.md` | Human-review gates, the binary boundary, chat shell + core + sub-agents, anti-loop filter, RAG-or-cheaper-lookup decision |
| 5. Code Tool | `skills/code-tool/SKILL.md` | Custom Code Tool contract: string in / string out, `query` / `_query`, input schema, error catalog |
| 6. Verify | `skills/verify/SKILL.md` | Pre-ship checklist, workflow-JSON wiring check, test plan for the user to run in n8n, return contract |

## Core method — the rules every phase enforces

### Pick the right node first

| the user needs to… | Use | Why |
|---|---|---|
| Call tools, reason over multiple turns, or hold memory | **AI Agent** (`.agent`) | The full loop: model + tools + memory + optional parser |
| One-shot text in → text out, no tools | **Basic LLM Chain** (`.chainLlm`) | No agent loop, easier to debug; still accepts an `outputParserStructured` sub-node |
| Route natural-language input to one of N branches | **Text Classifier** (`.textClassifier`) | ONE node, N output handles; every category needs a name AND a description — the model routes against the description |
| Pull structured fields out of free text | **Information Extractor** (`.informationExtractor`) | Purpose-built field extraction with a schema |
| Condense a long document | **Summarization Chain** (`.chainSummarization`) | Map-reduce summarization built in |
| Generate an image / audio / video | **The provider's native single-call node** | NEVER wrap media generation in an Agent — binary does not flow through tools or out of the agent output |

### The sub-node pattern

The Agent has a main input (the prompt / user message) and up to four sub-node slots, each wired by its own `ai_*` connection type. The connection lives on the **sub-node**, keyed by the `ai_*` type:

| Slot | Connection type | Required? | Node example |
|---|---|---|---|
| **model** | `ai_languageModel` | Yes | `.lmChatOpenAi`, `.lmChatAnthropic`, `.lmChatOpenRouter` |
| **memory** | `ai_memory` | Optional | `.memoryBufferWindow`, `.memoryPostgresChat` |
| **tools** | `ai_tool` | Optional (but the point of an agent) | native tool node, `.toolWorkflow`, `.toolHttpRequest`, `.toolCode` |
| **outputParser** | `ai_outputParser` | Optional | `.outputParserStructured` |

Multiple tools all connect into the same `ai_tool` index 0 — they stack, they do not fan into separate indices. The agent puts its final answer in **`$json.output`** — downstream nodes read `{{ $json.output }}`. In workflow JSON the LangChain nodes use the long `@n8n/n8n-nodes-langchain.*` form.

### Two non-negotiables

1. **Tool names and descriptions ARE part of the prompt.** The model picks a tool by reading its name and description — nothing else. A tool named `tool1` with an empty description is invisible to the model: it skips it, mis-selects it, or hallucinates parameters, usually with no error. Treat both like API design.
2. **Structured output must parse AND autoFix.** An `outputParserStructured` with `autoFix: true` and a coding-capable fixer model is the production pattern. Without autoFix, one malformed JSON response halts the whole workflow.

### `$fromAI()` in one paragraph

Tool parameters the agent should decide are wrapped in `$fromAI('paramName', 'what to put here — format, range, example', 'string')`. It carries JSON only — never binary. Identity, authority limits, and correlation IDs (`userId`, refund caps, `sessionId`) are plumbed deterministically from workflow context so the agent cannot get them wrong or even see them. Never put `sessionId` behind `$fromAI` — the model fabricates a UUID.

### Memory in one paragraph

Memory is a sub-node (`ai_memory`). Without it, every call is stateless. With it, the agent holds a conversation keyed by whatever expression is bound to `sessionKey`. Default to `memoryBufferWindow` with `contextWindowLength` raised from its default of 5 to 50. Plumb a stable key from the trigger (Chat Trigger fills `sessionId` automatically; Slack uses `thread_ts || ts`); never hardcode `sessionId: 'default'`.

### Human review in one paragraph

When a tool's effect needs human sign-off before execution (sends, payments, refunds, account changes), wrap it with a review tool node (`slackHitlTool`, `gmailHitlTool`, and similar). The review node sits between the wrapped tool and the agent on the `ai_tool` connection. Show the actual parameters in the approval message with literal `{{ $tool.parameters.<name> }}`, never a `$fromAI()` paraphrase. Whether sign-off is needed is a product call — surface the question to the user, recommend based on blast radius, and let him decide.

## Worked example — ShopExample order-support agent

the user wants a chat agent that answers ShopExample customers about orders (fashion items first, then medicine, then gadget accessories; Dhaka launch clusters first, example-port-city month 11, Gazipur month 20).

- **Phase 1 (design):** AI Agent — it needs tools, multi-turn reasoning, and memory. Not a Text Classifier (the job is not routing to branches) and not a Basic LLM Chain (it needs tools).
- **Phase 2 (tools):** `Lookup order by ID` (sub-workflow tool: fetch order from the store backend, return `{ ok, status, eta }`), `Search product catalogue` (HTTP Request Tool against the catalogue API), `Escalate to human` (sub-workflow tool that creates a support ticket). Order ID and customer ID are plumbed from the chat trigger, never `$fromAI`.
- **Phase 3 (prompts + memory):** system prompt carries persona, the current date via `{{ $now }}`, and the rule "never invent an order status — call the lookup tool". Memory is `memoryBufferWindow`, `contextWindowLength: 50`, keyed on the chat `sessionId`. Structured output is skipped — the reply is free-form chat text.
- **Phase 4 (guardrails + chat):** refunds and order cancellations go behind human review in Slack; the bot-user-ID filter is set at the trigger so the bot never answers its own messages. No RAG — order status is an exact database lookup, not a semantic search.
- **Phase 6 (verify):** the checklist passes only when every tool has a verb-first name and a real description, `maxIterations` is raised, memory is keyed, and the review gate is wired on `ai_tool` — then the user imports the JSON and runs the test plan in n8n.

## Worked example 2 — quick tier: "my agent ignores my tool"

the user: "My AI agent ignores a tool I named `tool1`. Why?" Quick tier, no phase dispatch. The answer comes from phase 2 directly: the model picks tools by reading name + description only, and `tool1` with an empty description is invisible to it. Fix: rename it to a verb-first specific name (`Search ShopExample orders by phone number`), write a three-part description (what it does, when to use it, the `orderId` parameter shape), and confirm the tool is wired into the agent's `ai_tool` index 0, not `main`. Then the user re-tests in n8n with one input that should call the tool.

## Integration with sibling n8n skills

- **n8n-workflow-patterns** — the high-level "agent in a workflow" shape and reusable templates. Start there for architecture; this skill is the deep dive into the agent itself.
- **n8n-mcp-tools-expert** — live MCP operations on an n8n instance (search nodes, validate, deploy, run executions). This skill designs the agent; that skill operates the instance when an MCP server is set up.
- **n8n-expression-syntax** — `{{ }}`, `$json.output`, `$now`, `$fromAI`, `$tool.parameters` expression correctness.
- **n8n-validation-expert** — a deeper validation pass on a finished workflow, including false-positive warnings. Phase 6 is the paper checklist; that skill is the follow-up review.
- **n8n-skills** — general n8n workflow building (nodes, triggers, data mapping, debugging executions). Use it for the non-AI parts of a workflow.

## Rules that never bend

- Never invent an n8n capability, node field, or model name. When a version-dependent fact is unchecked, label it as a placeholder to confirm on the target instance.
- Never claim a workflow was validated, tested, or executed in n8n. Deliver designs and JSON; the test plan runs on the user's instance, by the user.
- Never ask for, accept, or write into a file any credential, API key, or token. LLM and service credentials are entered by the user in the n8n UI.
- Never wire a destructive tool (send, pay, refund, delete, account change) without surfacing the human-review question to the user first.
- Never put identity, authority limits, or `sessionId` behind `$fromAI`.
- Never present a price, availability, schedule, or account state as current unless the live source was checked for it; say when each live fact was checked.
- If the user asks in Bengali, answer in Bengali. Study and exam work is delivered in Bengali; n8n node names, expressions, and JSON stay in English because n8n itself is English.
- Approval before any outward action: this skill designs workflows; it never sends a message, email, or payment, and never connects an account by itself.

## Return contract

Every standard or deep run returns, in writing:

- `node_choice:` the node picked and the one-line reason (with the rejected alternatives named).
- `workflow_json:` the node objects + connections block, with every credential ID, workflow ID, and channel ID marked as a `REPLACE_` placeholder.
- `tool_table:` one row per tool — name, type, description (full text), `$fromAI` params vs plumbed params.
- `system_prompt:` the full prompt text, with `{{ $now }}` for the date and no hardcoded date.
- `memory:` memory node, `sessionKey` expression, `contextWindowLength`.
- `guardrails:` which destructive tools are review-gated, the approval message, and any guardrail question left open for the user.
- `checklist:` the phase-6 pre-ship checklist with a pass/fail per item.
- `test_plan:` the exact steps the user runs in n8n, with the expected result of each step.
- `not_checked:` everything not verified (node versions, model availability, live behaviour) — stated plainly, never omitted.

## Anti-patterns

| Anti-pattern | What goes wrong | Fix |
|---|---|---|
| Generic tool names (`tool1`, `doStuff`) | Model cannot tell which tool to pick — skips them or hallucinates params | Verb-first specific names: `Search customer database` |
| Empty or one-line tool descriptions | Model has no idea when to invoke; bad selection, no error | Write a real description: what it does, when to use it, what each param means |
| Cramming per-tool instructions into the system prompt | Bloated prompt, no reuse, guidance buried | Move tool-specific instructions into tool descriptions |
| Agent + Switch to route on natural language | Two nodes plus prompt boilerplate where Text Classifier is one node | Use Text Classifier — each category gets its own output handle |
| Wrapping image/audio/video generation in an Agent | Binary does not flow through tools or out of the agent output | Use the provider's native single-call node directly |
| `outputParserStructured` without `autoFix` | One malformed response halts the workflow | `autoFix: true` plus a coding-capable fixer model |
| Passing binary directly to a tool | Does not work — binary cannot cross the tool boundary | Pre-stage to storage, pass storage keys as strings |
| Hardcoded `sessionId` / no sessionId / `sessionId` behind `$fromAI` | Conversations cross, or the model fabricates a UUID | Plumb a stable key from the trigger to memory and tools |
| Two near-identical tools | Selection is non-deterministic, model gets confused | One tool with internal branching driven by a parameter |
| Chat bot with no bot-user filter | Its own replies re-trigger it — infinite loop | Exclude the bot user ID at the trigger or first node |
| `maxIterations` left at the low default on a multi-tool agent | "Max iterations reached" / empty output | Raise `options.maxIterations` (15 for a focused sub-agent, 50–200 for a broad orchestrator) |
| Filling the human-review message via `$fromAI()` | Approver signs off on a paraphrase, not the real call | Use literal `{{ $tool.parameters.<name> }}` |
| Code Tool returning `[{json: {...}}]` or a bare object | `"Wrong output type returned"` / `"The response property should be a string"` | Return a string; `JSON.stringify()` structured results |
| `$fromAI()` inside a Code Tool | `"No execution data available"` | Read `query` (JS) or `_query` (Python); use an input schema for typed fields |

## What this skill is not

- It is not an n8n client: no live validation, no execution, no deployment.
- It is not a general workflow-patterns guide: it covers the AI-agent nodes and the Code Tool, not every n8n node family.
- It does not replace the n8n docs for version-specific node fields — verify those on the target instance.
