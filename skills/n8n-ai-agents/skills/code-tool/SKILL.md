---
name: n8n-ai-agents-code-tool
description: Phase 5 of n8n-ai-agents — write the n8n Custom Code Tool (@n8n/n8n-nodes-langchain.toolCode) under its real contract: string in, string out, input from query in JavaScript or _query in Python, no $fromAI and no $helpers in the sandbox, with structured input schemas and the full error catalog. Use when building or debugging a Code Tool attached to an n8n AI Agent.
---

# Code Tool (n8n AI Agents, Phase 5)

The Custom Code Tool looks like a Code node in the editor — same JavaScript editor, similar layout — but it is a completely different node from a different package with a different runtime contract. Treating it like a Code node fails.

## Inputs

- The computation the agent needs (math, parsing, formatting, validation).
- Whether the tool takes one input or several typed fields.
- The language: JavaScript or Python.

## Steps

1. **Confirm the Code Tool is the right choice.** Use it for pure deterministic computation, lightweight transforms the LLM must not do itself (precision math, regex), and inline code that lives nowhere else. Choose `.toolWorkflow` instead when the tool needs multiple typed parameters with clean `$fromAI()` typing, access to helpers, credentials, or other nodes, reusable logic, or persistent state. Choose the HTTP Request Tool when the tool is fundamentally a single API call.
2. **State the contract in the return first.** Node type `@n8n/n8n-nodes-langchain.toolCode` (not `n8n-nodes-base.code`). Invoked by the AI Agent, not by a previous node. Input is the `query` variable (JavaScript) or `_query` (Python) — fixed names, not renameable. Return must be a string. No `$fromAI()`, no `$input`, no `$json`, no `$binary`, no `$helpers`, no `$node`, no `$jmespath`, no `this.getContext`, no `$getWorkflowStaticData`, no state across calls.
3. **Pick the input mode.** One natural input (a question, a URL, a text blob) → unstructured (`specifyInputSchema: false`): the agent passes a single string as `query`; parse JSON out of it when several fields are needed. Several typed fields (numbers, booleans, enums) → structured (`specifyInputSchema: true`): the tool becomes a `DynamicStructuredTool`, the LLM sees a typed schema, and `query` arrives as a validated object. For the schema, prefer `fromJson` + `jsonSchemaExample` (n8n v1.3 or later) for a quick start, and `manual` + `inputSchema` when per-field descriptions, enums, numeric ranges, or optional fields are needed. Record the mode, the schema style, and the version requirement.
4. **Write the tool name and description as the LLM-facing contract.** Name: snake_case matching `[A-Za-z0-9_]+`, verb-first and domain-specific (`calculate_car_loan`, `search_orders`), never the default `Code Tool`. Description: state when to use it and what to send; in unstructured mode include a concrete JSON example the LLM should send.
5. **Write the code.** Read input from `query` / `_query` only. In unstructured mode, parse defensively: `JSON.parse` inside a try/catch, coerce numbers with `Number()`, and throw an instructive error when a value is invalid (`'price must be a number, e.g. 439900'`). In structured mode, destructure the validated object. Return a string on every code path — `JSON.stringify()` for structured results. Numbers auto-convert to strings; booleans do not — stringify them explicitly. Never return `[{json: {...}}]`, a bare object, an array, or nothing.
6. **Write errors for the LLM.** Errors go back to the agent, which usually corrects its call and retries. Throw with a message that states what was wrong and what a valid call looks like, or return a JSON error string — either way, a bare `'invalid input'` wastes the retry.
7. **Diagnose by exact error string.** Match the failure to the catalog before changing code:
   | Error | Cause | Fix |
   |---|---|---|
   | `"Cannot assign to read only property 'name' … No execution data available"` | `$fromAI()` called inside the Code Tool sandbox | Remove `$fromAI()`; read `query` directly or use an input schema |
   | `"Wrong output type returned"` | Returned `[{json: {...}}]` workflow-item format | Return a string; `JSON.stringify()` structured results |
   | `"The response property should be a string, but it is an object"` (or undefined) | Returned a bare object, array, or nothing | `JSON.stringify()` the result; add a `return` on every path |
   | AI never calls the tool | Generic name, vague description, unwired node, or a name violating `[A-Za-z0-9_]+` | Rename to verb-first snake_case, state trigger conditions in the description, check the `ai_tool` connection |
   | LLM sends malformed `query` | Unstructured mode with a vague description | Switch to structured mode, add a concrete JSON example, or coerce defensively |
   | `"$helpers is not defined"` / `"$input is not defined"` | Assumed Code-node helpers exist in the sandbox | Move the work to an HTTP Request Tool or a `.toolWorkflow` |
   | Python: `"name 'query' is not defined"` | Python uses `_query`, not `query` | Rename the variable to `_query` |
8. **Record the wiring.** The Code Tool connects into the agent's `ai_tool` index 0. Record the node object with `language`, `name`, `description`, `specifyInputSchema`, schema fields when structured, and the code — with every credential, workflow, and channel ID as a `REPLACE_` placeholder (the Code Tool itself takes no credential).
9. **Hand off.** Return the contract below.

## Return contract

Return to the coordinator:

- `choice:` Code Tool, `.toolWorkflow`, or HTTP Request Tool — with the one-line reason.
- `contract:` node type, input variable name, return type, and the list of helpers confirmed unavailable.
- `input_mode:` unstructured or structured, schema style and version requirement when structured, full schema text when structured.
- `name:` the snake_case tool name.
- `description:` the full description text (with JSON example when unstructured).
- `code:` the full JavaScript or Python code.
- `node_object:` the complete node JSON for the workflow.
- `diagnosis:` when debugging, the exact error string, the catalog row matched, and the fix applied.

## Rules

- Never write `$fromAI()`, `$input`, `$json`, `$helpers`, or `$node` inside Code Tool code. The sandbox does not expose them.
- Never return a bare object, an array, or workflow items from a Code Tool. Return a string.
- Never copy Code-node data-access code into a Code Tool. The I/O contract is different.
- Never claim the code was tested in n8n unless the user ran it there. Deliver the code plus the test input to try.
- When the computation needs HTTP, credentials, other nodes, or state, stop and switch the choice to `.toolWorkflow` or HTTP Request Tool — do not force it into the Code Tool.
