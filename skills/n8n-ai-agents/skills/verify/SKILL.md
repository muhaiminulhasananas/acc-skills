---
name: n8n-ai-agents-verify
description: Phase 6 of n8n-ai-agents — run the pre-ship checklist over the finished n8n agent design (node choice, tool names and descriptions, $fromAI use, memory key, structured output, review gates, anti-loop filter, Code Tool contract), check the workflow JSON wiring, and write the test plan the user runs in n8n. Use before handing any n8n agent design to the user.
---

# Verify (n8n AI Agents, Phase 6)

No agent design ships without this gate. Verification here checks the design and the JSON on paper — it cannot execute anything on the user's n8n instance, and the return says so plainly.

## Inputs

- The returns of phases 1–5: node choice, tool table, system prompt, memory, parser, gates, chat topology, RAG decision, Code Tool code when present.
- The assembled workflow JSON (node objects + connections block).

## Steps

1. **Run the pre-ship checklist.** Check every item against the assembled design. Mark each pass or fail with the evidence (the exact line, name, or value that passes or fails it). A single fail blocks the handoff until it is fixed or explicitly waived by the user.
   - [ ] **Right node:** Agent for tools/memory/multi-turn; Text Classifier for routing; Information Extractor for fields; native node for media.
   - [ ] **Model** wired via `ai_languageModel`; model string recorded and marked checked or placeholder.
   - [ ] **Every tool** has a verb-first specific name AND a real description (what it does, when to use it, what each param means).
   - [ ] **`$fromAI()` descriptions** are specific (format, range, example); identity, limits, and `sessionId` are plumbed deterministically, never via `$fromAI`.
   - [ ] **Per-tool guidance** lives in tool descriptions, not the system prompt.
   - [ ] **`$now`** in the system prompt; no hardcoded date anywhere.
   - [ ] **`maxIterations`** raised for multi-tool agents (15 focused sub-agent, 50–200 broad orchestrator).
   - [ ] **Memory** keyed on a stable `sessionKey` from the trigger (not `'default'`, not `$fromAI`); `contextWindowLength` raised from 5.
   - [ ] **Structured output:** `schemaType: 'manual'` plus `autoFix: true` plus a coding-capable fixer model — when a parser is used.
   - [ ] **Destructive tools** wrapped in human review; approval message uses `$tool.parameters`, never `$fromAI`; `limitWaitTime` set.
   - [ ] **Chat bots** filter the bot's own user ID (trigger-level or first node).
   - [ ] **Binary:** model vision via `passthroughBinaryImages` when needed; tools get storage keys, never bytes.
   - [ ] **Code Tool (when present):** node type is `.toolCode`, name is snake_case, input read from `query` / `_query`, no `$fromAI` / `$input` / `$helpers` in the code, every path returns a string.
   - [ ] **No credential, API key, or token** anywhere in the JSON, prompts, or descriptions. Every credential, workflow, and channel ID is a `REPLACE_` placeholder.
2. **Check the workflow-JSON wiring.** Read the connections block node by node: every sub-node connects on its `ai_*` type to the right parent (model → agent, memory → agent, tools → agent index 0, parser → agent, fixer model → parser); every tool connects on `ai_tool`, never on `main`; every review gate reads wrapped tool → review node → agent; the agent's final answer is read as `$json.output` downstream. List each connection checked and any wiring error found.
3. **Check the Text Classifier detail when it applies.** Every category has a name AND a description; `options.enableAutoFixing` is set.
4. **Check the RAG decision.** When a vector store is used, the embedding model matches between ingest and query; ingest runs as a separate workflow on a cadence, not as an agent tool, unless the documents change per conversation.
5. **Write the test plan for the user to run in n8n.** One numbered step per check, each with the exact input and the expected result:
   1. Import the JSON and confirm every node shows its expected type (no "node type not found").
   2. Open each credential slot and confirm it asks for a credential the user enters in the UI (no pasted secret in the JSON).
   3. Run the agent on one representative input per tool and confirm each tool fires with the right parameters.
   4. Send one input that should NOT call a destructive tool; confirm no side effect fires.
   5. For a chat bot: post a message, confirm one reply, and confirm the bot does not reply to its own message.
   6. For structured output: send an input that invites malformed JSON and confirm the parser autoFixes instead of halting.
   7. For memory: send two turns in one session and one turn in a fresh session; confirm the agent remembers the first session and starts clean in the second.
   8. For a Code Tool: invoke it with the exact input the LLM sends and confirm a string comes back.
6. **Record what was not checked.** Node versions and typeVersions, model availability, live behaviour, and anything the user has not run yet go in `not_checked` — stated plainly, never omitted.
7. **Hand off.** Return the contract below. The coordinator assembles the final delivery from all phase returns. When the user wants a deeper validation pass on the finished workflow — including false-positive warnings and credential checks — hand the workflow JSON to the **n8n-validation-expert** skill as the follow-up; it works on workflow JSON the user pastes or uploads.

## Return contract

Return to the coordinator:

- `checklist:` one row per item — pass or fail, with the evidence quoted.
- `wiring:` one row per connection checked — pass or the wiring error found.
- `test_plan:` the numbered steps with exact inputs and expected results.
- `not_checked:` everything not verified (node versions, model availability, live behaviour).
- `verdict:` ship (all checks pass), fix (list the failing items), or waive (list the items the user explicitly waived).

## Rules

- A fail blocks the handoff. Fix it or get the user's explicit waiver — never silently pass it.
- Never claim the design was validated, tested, or executed in n8n. This phase checks paper, not a live instance.
- Never invent a test result. Expected results are predictions; actual results come from the user running the plan.
- Never put a credential, API key, or token into the workflow JSON, the test plan, or any file.
- When a check cannot be judged from the design alone, mark it "unverifiable" and put it in `not_checked` — never pass it on a guess.
