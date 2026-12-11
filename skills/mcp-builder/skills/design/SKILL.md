---
name: mcp-builder-design
description: Phase 2 of mcp-builder — design every tool, resource, and prompt on paper first: snake_case names with a service prefix, Zod 4 or Pydantic v2 input schemas, annotations, pagination, the 25,000-character response limit, and actionable error messages, recorded in a design doc before any code is written.
---

# Design (MCP Builder, Phase 2)

Design on paper, code once. Every tool that reaches implementation already has a name, a description, a schema, and annotations — no tool is designed inside its own code file.

## Inputs

- The scope doc from phase 1 (`~/workspace/mcp-builds/<server-slug>/scope.md`).
- `references/tool-design.md` in this skill — read it before designing.

## Steps

1. **Read the scope doc and the tool-design reference.** Do not redesign the inventory: if a tool is missing or wrong, send it back to scoping with one line saying what changed.
2. **Name every tool.** snake_case, action verb first, service prefix on every name: `shop-example_search_shops`, never `search_shops`. Check the full inventory for collisions — two tools must not share a name, and a name must not collide with a sibling server's likely names.
3. **Write every tool description.** Each description states four things: what the tool does, what it returns, when to use a sibling tool instead, and one example request. Keep it under 500 characters. The description is what the model reads to decide when to call the tool — JSDoc comments are not extracted, so nothing load-bearing lives in a comment.
4. **Define every input schema.** TypeScript: one Zod 4 `z.strictObject` per tool, constraints on every field (min/max length, int ranges), `.describe()` text on every field — that text becomes the JSON Schema description the model sees. Python: one Pydantic v2 `BaseModel` per tool, `Field()` with description and constraints, `model_config` with `extra='forbid'`. Every list/search tool takes `limit` (default 20, range 1–100) and `offset` (default 0) and a `response_format` field (`markdown` default, `json` option).
5. **Set annotations on every tool.** `readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint` — set from what the tool actually does, not from a template. A read that cannot change state gets `readOnlyHint: true, destructiveHint: false`. A write gets `readOnlyHint: false` and `destructiveHint: true` when it deletes or overwrites.
6. **Design the response shape.** Markdown (default) for readable text: headers, lists, human-readable dates, display names with IDs in parentheses, no verbose metadata. JSON for structured data, with `structuredContent` carrying the same data serialized as JSON text. Declare `outputSchema` only on tools whose output is always JSON — with an `outputSchema`, every successful result must include matching `structuredContent`. Pagination metadata on every list response: `total`, `count`, `offset`, `has_more`, `next_offset`.
7. **Set the character limit.** `CHARACTER_LIMIT = 25,000`. When a response would exceed it, return fewer items — never cut text mid-item — so `next_offset` points at the first item left out.
8. **Write the error table.** Map each upstream status to a recovery message: 401 "the API key was rejected — check the key", 403 "this key cannot access that resource", 404 "not found — check the ID; the search tool returns valid IDs", 429 "rate limit exceeded — wait a minute", timeout "the API did not respond in 30 seconds — try again or narrow the query". Tool errors are returned as `isError: true` results the model can read, never as protocol errors.
9. **Design resources and prompts, if any.** Resources: fixed URIs for static data, URI templates (`{service}://users/{userId}`) for lookups; validate template variables (reject path traversal with a realpath check before reading any file). Prompts: a name, an argument schema, and the exact message template — the template tells the model which tools to call.
10. **Write the design doc** to `~/workspace/mcp-builds/<server-slug>/design.md`: one section per tool (name, description, input schema, annotations, response shape, error cases), plus the resource/prompt specs and the error table. No code is written in this phase.

## Return contract

Return to the coordinator:

- `tools_designed:` count, with the name of each tool.
- `design_doc:` path of the design file on disk.
- `open_questions:` design decisions the user must confirm (usually: destructive-tool approval, which fields a search returns).
- `changes_from_scope:` any tool added, removed, or renamed since scoping, with one reason each.

## Rules

- A tool with no description, no schema, and no annotations does not exist yet — it does not pass this phase.
- Never design a tool that returns unbounded data. Every list tool paginates; every response obeys the character limit.
- Never put a secret, a real API key, or a real token in the design doc — use placeholders like `EXAMPLE_API_KEY`.
- Stop conditions: the scope doc is missing; the API docs contradict the inventory (an endpoint does not exist). In both cases return the gap and stop.
