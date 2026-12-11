---
name: n8n-ai-agents-prompts-memory
description: Phase 3 of n8n-ai-agents — write the system prompt (persona and global behavior only), choose memory and wire a stable sessionKey, and configure structured output with a manual JSON Schema, autoFix, and a coding-capable fixer model. Use when writing or fixing an n8n agent system prompt, memory, or output parser.
---

# Prompts + Memory (n8n AI Agents, Phase 3)

The system prompt is the load-bearing config of an agent. Most "the agent isn't doing what I want" problems trace back to a system prompt that is too long, too vague, or mixing concerns.

## Inputs

- The phase-1 design and phase-2 tool table.
- The agent's persona, scope, tone, and global output rules (from the user, or proposed and labelled as proposed).
- Whether downstream nodes need strict JSON or free-form text.
- The trigger and session identifier from phase 1.

## Steps

1. **Draft the system prompt with five sections only.** Persona / role (specific, never "You are a helpful assistant"). Global output rules (format conventions, display protocols such as markdown image embeds). Refusal and safety behaviour (specific bounds, not generic boilerplate). Universal context (current date via `{{ $now }}` or `{{ $now.format('DDDD') }}`, user role). Inter-tool flow rules (things that touch multiple tools, such as "after generating, always display"). Put the full prompt text in the return.
2. **Move per-tool guidance out.** Scan the draft for any sentence about how to call one specific tool, when to pick it, or what its parameters mean. Move each sentence into that tool's description (phase 2 output) and delete it from the prompt. Record every move.
3. **Decide on prompt storage.** Inline in `options.systemMessage` is the default. Externalize into shared chunks (Data Table rows, n8n Variables, or computed values) only when multiple agents share the same context, pieces drift on their own cadence, a non-engineer owns part of the prompt, or the user wants to A/B test one chunk. Record the decision and the reason.
4. **Choose the memory node.** Default to `memoryBufferWindow` — it persists across executions via n8n's store and is the right choice for nearly every chat agent. Reach for `memoryPostgresChat` / `memoryRedisChat` only when memory must be read outside the agent (own UI, analytics, cross-system). Record the choice and the reason. When the job has no session (one-shot summarize, classify), omit memory entirely and record why.
5. **Wire a stable `sessionKey`.** Bind `sessionKey` to a stable identifier from the trigger: Chat Trigger fills `sessionId` automatically (`={{ $json.sessionId }}`); Slack uses `thread_ts || ts`; a webhook conversation ID comes from the caller. Never hardcode `sessionId: 'default'` and never put `sessionId` behind `$fromAI`. Set `sessionIdType: 'customKey'`.
6. **Set `contextWindowLength`.** The default of 5 is very low — set 50 as the starting point. Record the number. State the consequence in the return: messages past the window are gone entirely, so for recall beyond the window, persist key facts in a Data Table and inject them into the system prompt.
7. **Decide on structured output.** Add an `outputParserStructured` sub-node (wired `ai_outputParser`, agent flag `hasOutputParser: true`) only when downstream nodes need strict JSON. Skip it for free-form chat replies and for trivial key-value extraction (a Set node with `JSON.parse($json.output)` covers that).
8. **Configure the parser when it applies.** Use `schemaType: 'manual'` with a real JSON Schema — never `jsonSchemaExample`, which cannot express required-vs-optional, enums, numeric ranges, array constraints, or string formats. Set `autoFix: true` and wire a second, coding-capable fixer model into the parser's `ai_languageModel` slot. Add the load-bearing line to the retry prompt and the system prompt: "When responding with structured output, return raw JSON only. DO NOT wrap in markdown code blocks. DO NOT include any prose before or after the JSON." Mirror the shape in the system prompt as belt-and-suspenders ("Respond with a JSON object matching this exact shape: … ONLY output the JSON.").
9. **Hand off.** Return the contract below.

## Return contract

Return to the coordinator:

- `system_prompt:` the full prompt text, with `{{ $now }}` for the date and no hardcoded date.
- `moved_out:` each per-tool sentence moved to a tool description, with the destination tool named.
- `prompt_storage:` inline or externalized, with the reason and the chunk homes when externalized.
- `memory:` memory node type, `sessionKey` expression, `sessionIdType`, `contextWindowLength`, or "omitted" with the reason.
- `parser:` omitted, or the full parser config — schema (manual JSON Schema text), `autoFix: true`, fixer model — plus the retry-prompt line.
- `open:` any prompt or memory question left for the user (for example, tone or scope he has not decided).

## Rules

- Never write a hardcoded date or "current year" into a prompt. Inject `{{ $now }}` at runtime.
- Never let the system prompt carry per-tool usage docs. That text belongs in tool descriptions.
- Never use a generic safety paragraph. Reserve safety language for specific risks of this agent.
- Never claim a memory node type is installed on the user's instance unless checked. Mark unchecked node types as placeholders.
- One sharp example in a prompt beats five mediocre ones. Cut examples that are not earning their tokens.
- Iterate like code: test on representative inputs, note where the agent does the wrong thing, decide whether the fix belongs in the system prompt, a tool description, or downstream validation, make the smallest change, and re-test on the same inputs plus one or two new ones.
