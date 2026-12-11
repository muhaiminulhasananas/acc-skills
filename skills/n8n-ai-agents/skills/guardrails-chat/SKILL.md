---
name: n8n-ai-agents-guardrails-chat
description: Phase 4 of n8n-ai-agents — gate destructive tools behind human review, mark the binary boundary, design the chat shell plus core plus sub-agents topology with the anti-loop filter, and decide RAG against cheaper lookups. Use when an n8n agent touches sends, payments, refunds, or account changes, when building a chat bot, or when retrieval is on the table.
---

# Guardrails + Chat (n8n AI Agents, Phase 4)

Safety is a design decision, not a paragraph. This phase returns a guardrail decision list for the user to approve — it never approves a destructive action on his behalf.

## Inputs

- The phase-1 design, phase-2 tool table (with side effects flagged), and phase-3 prompt and memory.
- the user's tolerance for review delay vs the cost of a wrong tool call, when he has stated it; otherwise propose and label the proposal as open.
- The chat surface when the agent is a bot (Slack, Discord, Teams, Telegram, webchat).

## Steps

1. **Classify every tool by blast radius.** Read-only, idempotent and cheap to undo → no review. Sends, payments, refunds, account changes, or anything user-visible and hard to roll back → review candidate. Record the classification per tool with the one-line reason.
2. **Ask the review question through the coordinator.** For each review candidate, surface the question to the user: gate this tool behind human approval, or leave it ungated? Recommend based on blast radius and state the recommendation. Never decide this for him. When the deployment is internal or exploratory with mocked services, recommend skipping review and record why.
3. **Wire the approved gates.** The review node (`slackHitlTool`, `discordHitlTool`, `telegramHitlTool`, `gmailHitlTool`, `emailSendHitlTool`, and similar) sits between the wrapped tool and the agent on the `ai_tool` connection: wrapped tool → review node → Agent. The wrapped tool's `ai_tool` output points at the review node; the review node's `ai_tool` output points at the agent. Never wire the wrapped tool into the agent's `main` input — that flags as a disconnected node in validation.
4. **Write the approval message from literal parameters.** Reference the real values with `{{ $tool.parameters.<name> }}` and `{{ $tool.name }}`, for example: `The agent wants to refund {{ $tool.parameters.amount }} to {{ $tool.parameters.customerId }}. Reason: {{ $tool.parameters.reason }}.` Put values in the button labels (`Approve {{ $tool.parameters.amount }} refund`). Never fill the approval message via `$fromAI()` — the human would approve a model paraphrase instead of the literal call. Set `options.limitWaitTime` explicitly on production workflows (the default is 45 minutes; without it, paused executions sit indefinitely).
5. **Choose the response type.** `approval` with `single` (default) or `double` (Approve / Disapprove) buttons; `freeText` when the agent genuinely asks a question; `customForm` when the human must edit parameters before the call runs. Record the choice per gate.
6. **Tell the agent the review is there — only when the symptom shows up.** Because the agent does not see the review node, it can over-hedge on destructive-looking tools. When hedging, refusing, or asking the user for confirmation first actually appears, add a note to the wrapped tool's description: "This tool is gated by a human review step. Use it freely when relevant. A human will see the exact parameters and approve before anything is sent. Don't ask the user for confirmation first." Do not add this pre-emptively.
7. **Mark the binary boundary.** State it in the return: the model can see uploaded images (vision) via `options.passthroughBinaryImages: true` on the agent; tools cannot receive binary — `$fromAI()` is JSON-only; the agent's output is text-shaped. The workaround is to pre-stage uploads to storage before the agent runs, inject the storage keys into the system prompt, and let tools accept the key as a string and re-fetch internally. For one-shot media generation, skip the agent and call the provider's native single-call node directly.
8. **Design the chat topology when the agent is a bot.** A simple bot (trigger → agent → reply) lives in one workflow. Split into shell + core + sub-agents only when loading UX, multi-surface reuse, sub-agents, or robust error handling is needed. Shell: trigger, anti-loop filter, event-type Switch, loading and error UX, renders the reply — no LLM. Core: stateless agent sub-workflow with `chatInput` + `threadId` inputs, memory keyed on `threadId`, tools and sub-agents — no surface concerns. Sub-agents: one narrow domain each, called via `.toolWorkflow`, stateless, full context in `chatInput`, each on a cheaper model than the router when the domain allows it.
9. **Apply the one non-negotiable anti-loop filter.** Any chat-triggered workflow that posts a reply MUST filter out the bot's own user ID, or its own replies re-trigger it in an infinite loop. Prefer trigger-level filtering when available (Slack Trigger's `options.userIds` is an exclusion list — put the bot ID there); otherwise filter `$json.user !== '<BOT_USER_ID>'` in the first node after the trigger. Telegram's `userIds` is an allowlist, not an exclusion list — never use it as a bot-exclusion filter. Record the exact filter for the surface.
10. **Decide RAG against cheaper lookups.** Rule out in order: exact lookup (database or Data Table query), live search for freshness, list/fetch tools for a small or structured doc set. Reach for a vector store only when there are too many docs to list and queries are semantic. When RAG applies, wire the vector store as a retrieval tool (`mode: 'retrieve-as-tool'`, `ai_tool`) so the agent decides when retrieval is relevant, and embed query and documents with the same model. For prototypes use the in-memory vector store; for production pick a persistent store (Qdrant, Postgres pgvector / Supabase, Pinecone) and record the choice with the reason. Ingest is usually a separate scheduled workflow, not an agent tool.
11. **Hand off.** Return the contract below, including every question left open for the user.

## Return contract

Return to the coordinator:

- `blast_radius:` one row per tool — classification (no review / review candidate / review approved), one-line reason.
- `review_questions:` each question surfaced to the user, the recommendation, and his decision when given (or "open" when not).
- `gates:` for each approved gate — review node type, response type, approval message text, `limitWaitTime`, wiring (wrapped tool → review → agent).
- `binary_boundary:` the statement of what crosses the boundary and the staging workaround for this agent.
- `chat_topology:` single workflow, or shell + core + sub-agents with the split reason; the anti-loop filter (exact expression or trigger setting); `threadId` derivation (`thread_ts || ts` on Slack, `sessionId` on Chat Trigger); loading and error UX (including removing the loading indicator on the error branch).
- `rag_decision:` cheaper lookup ruled out (which one and why), or the RAG wiring (store, embedding model, ingest workflow, retrieve-as-tool).
- `open:` every guardrail question still awaiting the user.

## Rules

- Never approve a destructive tool call on the user's behalf. Surface the decision; he decides.
- Never write an approval message from `$fromAI()` output. Literal `{{ $tool.parameters.<name> }}` only.
- Never ship a chat bot without the bot-user-ID filter. No exception.
- Never use a user ID, channel ID, or workspace ID as the session key. Use the thread primitive.
- Never reach for a vector store before ruling out the cheaper lookups in writing.
- Sub-agents are stateless. Never give a sub-agent shared memory or implicit context — the full request travels in `chatInput`.
