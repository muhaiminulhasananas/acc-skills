---
name: n8n-ai-agents-tools
description: Phase 2 of n8n-ai-agents — choose the tool type per capability (native tool node, sub-workflow tool, HTTP Request Tool, MCP Client Tool, Custom Code Tool), write verb-first tool names and real descriptions, declare $fromAI parameters, and plumb identity, limits, and sessionId deterministically. Use when adding or fixing tools on an n8n AI Agent.
---

# Tools (n8n AI Agents, Phase 2)

The agent picks tools by reading their **name** and **description** — nothing else. Both are part of the prompt. Treat tool design like API design.

## Inputs

- The phase-1 design: node choice, slots, trigger.
- The list of capabilities the agent needs, one per tool candidate.
- Which capabilities involve side effects (sends, payments, refunds, account changes) — flagged for phase 4, recorded here.

## Steps

1. **List one tool per capability.** Write the capability in one sentence, then assign the lightest tool type that covers it from the decision tree:
   - One native node + one operation does it → **native tool node** (`slackTool`, `gmailTool`, `toolCalculator`, and similar).
   - More than one node, reusable logic, or independent testability → **sub-workflow as tool** (`.toolWorkflow`) — the default when in doubt.
   - A single external HTTP API the agent should orchestrate directly → **HTTP Request Tool** (`.toolHttpRequest`), reusing the service's predefined credential.
   - A maintained MCP server already covers it, or one published workflow should serve many agents → **MCP Client Tool** (`.mcpClientTool`).
   - Pure deterministic computation, one-off, inline → **Custom Code Tool** (`.toolCode`) — hand the contract to phase 5; do not design its code here.
2. **Collapse near-identical tools.** When two tools are ~80% the same internally, merge them into one tool with a branching parameter (empty `imageName` = generate, populated `imageName` = edit). Keep two tools only when they are genuinely distinct AND their descriptions clearly differentiate them.
3. **Write the name.** Verb-first and specific: `Search customer database`, `Generate image with Veo`, `Send Slack message to channel`. Never generic (`tool1`, `query`, `doStuff`) and never the node's default name. For a Code Tool the name must match `[A-Za-z0-9_]+` — snake_case, no spaces, no hyphens, no emoji.
4. **Write the description in three parts.** (a) What it does, one sentence. (b) When to use it, with boundaries and an explicit "do NOT use for" line naming the neighbouring tool. (c) Parameter notes only when not already covered in the `$fromAI` descriptions. A description that does not state when to use the tool is unfinished — rewrite it.
5. **Declare `$fromAI` parameters.** For each parameter the agent should decide, write the exact expression: `={{ $fromAI('paramName', 'what to put here — format, range, example', 'string') }}`. The description is part of the prompt — write it like JSDoc: format, range, example. Type is `'string'` (default), `'number'`, `'boolean'`, or `'json'`; a wrong-typed value fails the call. `$fromAI()` carries JSON only — never binary, never a file.
6. **Plumb what the agent must not decide.** Fill identity (`userId`, `customerId`), authority limits (refund caps, tier flags, allowed regions), and correlation IDs (`sessionId`, idempotency keys) deterministically from workflow context, for example `={{ $('Chat Trigger').first().json.user.id }}`. Plumbed values are invisible to the agent. Never put `sessionId` behind `$fromAI`. The strongest shape for a sensitive tool is zero `$fromAI` parameters: the agent chooses whether to fire, never what to fire at.
7. **Wire the sub-workflow tools.** For each `.toolWorkflow`, record: the sub-workflow's Execute Workflow Trigger in "Define Below" mode with typed inputs (passthrough has no schema, so the agent has nothing to fill), the per-input mapping (agent-filled via `$fromAI` vs plumbed), and the return shape as a stable contract (`{ "imageUrl": "https://...", "imageKey": "abc123.png" }`). For expected failures (search with no results) return a branchable shape `{ "ok": false, "error": "no_results", "message": "..." }`; for true errors use a Stop and Error node. Set `onError: 'continueErrorOutput'` on fallible nodes inside the sub-workflow so the agent receives an error string instead of a halt.
8. **Record the wiring.** Every tool connects into the agent's `ai_tool` index 0. Record the connections block for the workflow JSON. A tool wired into `main` instead of `ai_tool` is a wiring error — flag it in the return.
9. **Hand off.** Return the contract below. Do not write the system prompt or memory config here.

## Return contract

Return to the coordinator:

- `tool_table:` one row per tool — name, node type, one-sentence capability, full description text, `$fromAI` params (name, description, type) vs plumbed params (name, source expression).
- `collapsed:` any tools merged in step 2 and the branching parameter that replaced them.
- `subworkflow_tools:` for each `.toolWorkflow` — trigger inputs with types, per-input mapping, return shape, error shape.
- `connections:` the `ai_tool` connections block for the workflow JSON.
- `side_effects:` the tools with user-visible side effects, flagged for phase 4 human review.
- `open:` any capability with no fitting tool type, with the blocker stated.

## Rules

- A tool with a generic name or an empty description is not done. Rewrite it before handing off.
- Never write per-tool guidance into the system prompt in this phase — it belongs in the tool description.
- Never pass binary through `$fromAI` or into a tool. Pre-stage uploads to storage and pass storage keys as strings.
- Never invent a native tool node name. When unsure a node exists on the target instance, mark it as unchecked and let phase 6 verify it.
- Keep tool results concise: each tool call costs at minimum one extra model round-trip, and bloated returns burn input tokens fast.
