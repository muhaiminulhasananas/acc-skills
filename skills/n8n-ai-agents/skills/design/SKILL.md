---
name: n8n-ai-agents-design
description: Phase 1 of n8n-ai-agents — pick the right n8n AI node (Agent vs Basic LLM Chain vs Text Classifier vs Information Extractor vs native media node), wire the model/memory/tools/outputParser sub-node slots, choose the model, and set maxIterations. Use when starting any n8n AI-agent design or when the current node choice is in doubt.
---

# Design (n8n AI Agents, Phase 1)

Decide what to build before wiring anything. The most common over-build is reaching for an Agent when the task is one-shot classification or extraction.

## Inputs

- The task the user described, in his words.
- Whether the job needs tools, multi-turn reasoning, memory, routing, extraction, or media generation.
- The effort tier from the main skill (quick / standard / deep).
- Today's date, from the run context — never a hardcoded date.

## Steps

1. **List the capabilities the job needs.** Write one line per capability: tool calls, multi-turn reasoning, memory across turns, routing to N branches, field extraction, summarization, media generation.
2. **Pick the node from the table.** Match the capability list to exactly one row; when two rows fit, pick the lighter one and record why the heavier one was rejected.
   | the user needs to… | Use | Why |
   |---|---|---|
   | Call tools, reason over multiple turns, or hold memory | **AI Agent** (`.agent`) | The full loop: model + tools + memory + optional parser. Also a fine default when standardizing on one shape |
   | One-shot text in → text out, no tools | **Basic LLM Chain** (`.chainLlm`) | No agent loop, easier to debug. Still accepts an `outputParserStructured` sub-node |
   | Route a natural-language input to one of N branches | **Text Classifier** (`.textClassifier`) | ONE node, N output handles, downstream wires directly into each. Not Agent + Switch |
   | Pull structured fields out of free text | **Information Extractor** (`.informationExtractor`) | Purpose-built field extraction with a schema |
   | 3-way positive/neutral/negative split | **Sentiment Analysis** (`.sentimentAnalysis`) | Built-in branch outputs |
   | Condense a long document | **Summarization Chain** (`.chainSummarization`) | Map-reduce summarization built in |
   | Generate an image / audio / video | **The provider's native single-call node** | NEVER wrap media generation in an Agent — binary does not flow through it |
3. **Record the Text Classifier detail when it applies.** Every category needs both a name AND a description — the model routes against the description, not the name. Set `options.enableAutoFixing: true` for robustness on edge inputs.
4. **Name the sub-node slots.** For an Agent or Chain, list each slot, its `ai_*` connection type, whether it is required, and the node that fills it: model (`ai_languageModel`, required), memory (`ai_memory`, optional), tools (`ai_tool`, optional), outputParser (`ai_outputParser`, optional). State the connection direction: the connection lives on the sub-node, pointing at the agent.
5. **Choose the model.** Name the chat-model node (`.lmChatOpenAi`, `.lmChatAnthropic`, `.lmChatOpenRouter`, or another installed provider) and the model string. When the model name is unchecked against the target instance, mark it as a placeholder to confirm. Use a cheaper, faster model for a focused sub-agent than for a broad orchestrator, and say so in the return.
6. **Set `maxIterations`.** The default tool-call cap is low (single digits on most versions). Set `options.maxIterations` to 15 for a focused sub-agent and 50–200 for a broad orchestrator. Record the number and the reason.
7. **State the trigger and the entry point.** Name the trigger (Chat Trigger, webhook, Slack Trigger, schedule, form) and what the agent receives as its main input on the first turn.
8. **Hand off.** Return the contract below. Do not design tools, prompts, or guardrails in this phase — those belong to phases 2–4.

## Return contract

Return to the coordinator:

- `node_choice:` the node picked, with the one-line reason.
- `rejected:` each alternative considered and the one-line reason it was rejected.
- `slots:` one row per sub-node slot — slot, connection type, required or optional, node type, model string when the slot is the model.
- `max_iterations:` the number and the reason.
- `trigger:` trigger node and the main input the agent receives.
- `tier:` quick / standard / deep, confirmed or corrected.
- `unverified:` every version-dependent fact left unchecked (node typeVersion, model availability).

## Rules

- Pick the lightest node that covers the job. An Agent is never the default for a one-shot task.
- Never claim a model name or node version is available on the user's instance unless it was checked there. Mark unchecked values as placeholders.
- Never design a tool, a system prompt, or a guardrail in this phase.
- When the capability list is empty or contradictory, ask one clarifying question through the coordinator instead of guessing the node.
