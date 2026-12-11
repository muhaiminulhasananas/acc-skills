# Tool Design Reference (MCP Builder)

Condensed design rules for MCP servers. Distilled from Anthropic's `mcp-builder` reference guides (read in full 2026-11-16) and rewritten for this skill — read this before the design phase.

## Naming

- Server: TypeScript `{service}-mcp-server` (hyphens); Python `{service}_mcp` (underscores). Lowercase, no version numbers, descriptive of the service.
- Tools: snake_case, action verb first, service prefix on every name: `slack_send_message`, `github_create_issue`, `shop-example_search_shops`. A name without the prefix collides the moment a second server is loaded.
- Resources: URI scheme named after the service (`shop-example://orders/{orderId}`). Prompts: snake_case with the service prefix (`shop-example_team_report`).

## Tool descriptions

The description is the only documentation the model gets for a tool — JSDoc comments are not extracted. Every description states: what the tool does, what it returns, when to use a sibling tool instead, and one example request. Keep it under 500 characters. A description must match what the tool actually does; a mismatch is a design defect, not a wording issue.

## Input schemas

- TypeScript v2: one Zod 4 `z.strictObject` per tool. Constraints on every field (`min`/`max` length, int ranges). `.describe()` text on every field — it becomes the JSON Schema description. Zod 4 replaces v3 APIs: `z.strictObject` instead of `.strict()`, `z.enum(MyEnum)` instead of `z.nativeEnum`, `z.email()` / `z.url()` / `z.uuid()` instead of `z.string().email()`.
- Python: one Pydantic v2 `BaseModel` per tool, `Field()` with description and constraints, `model_config` with `str_strip_whitespace=True`, `validate_assignment=True`, `extra='forbid'`. Use `field_validator` with `@classmethod`, `model_dump()` instead of `dict()`.
- Every list/search tool takes `limit` (default 20, range 1–100), `offset` (default 0), and `response_format` (`markdown` default, `json` option).

## Annotations

| Annotation | Set true when the tool... |
|---|---|
| `readOnlyHint` | does not modify anything |
| `destructiveHint` | may delete or overwrite data |
| `idempotentHint` | can repeat with the same arguments with no extra effect |
| `openWorldHint` | talks to an external system |

Annotations are hints, not security guarantees. No client should make a security-critical decision from them alone.

## Response formats

- **Markdown (default):** headers, lists, human-readable dates, display names with IDs in parentheses, no verbose metadata.
- **JSON:** complete structured data. When a result includes `structuredContent`, include the same data serialized as JSON in a text block. Declare `outputSchema` only on tools whose output is always JSON — with an `outputSchema`, every successful result must include matching `structuredContent`, or the SDK replaces it with an output validation error.
- **Pagination:** every list response carries `total`, `count`, `offset`, `has_more`, `next_offset`. Default limit 20–50. Never load all results into memory.
- **Character limit:** `CHARACTER_LIMIT = 25,000`. Stay under it by returning fewer items, never by cutting text mid-item; `next_offset` then points at the first item left out. Measure the text the tool sends, not an intermediate value.

## Errors

Two channels. Tool errors are results with `isError: true` — the model reads them, so the text must say how to recover. Protocol errors are JSON-RPC error responses the model never sees; resource and prompt callbacks use them (`ProtocolError`, `ResourceNotFoundError`). Map upstream statuses to recovery messages:

| Status | Message |
|---|---|
| 401 | The API key was rejected. Check that the key is valid. |
| 403 | Permission denied: this key cannot access that resource. |
| 404 | Not found. Check the ID; the search tool returns valid IDs. |
| 429 | Rate limit exceeded. Wait a minute before making more requests. |
| Timeout (30 s) | The API did not respond in 30 seconds. Try again, or narrow the query. |

Never expose internal errors, stack traces, or implementation details to the client. Log security-relevant errors server-side.

## Security

- API keys in environment variables only, validated at startup; the server exits with a clear stderr message when a required key is missing.
- Sanitize file paths (resolve with `realpath`, reject anything outside the root) to block directory traversal. Validate URLs and external identifiers. Check parameter sizes and ranges. Use schema validation for all inputs.
- stdio servers: never write to stdout (stderr for logging only).
- Streamable HTTP on localhost: keep Host/Origin validation; bind `127.0.0.1`, not `0.0.0.0`. Exposed beyond localhost: add bearer-auth verification (`requireBearerAuth`, `expectedResource` set to the server URL) and name allowed hosts.
- SSE is deprecated. New servers use stdio or Streamable HTTP.

## Transports

| | stdio | Streamable HTTP |
|---|---|---|
| Deployment | Local | Remote |
| Clients | Single | Multiple |
| Complexity | Low | Medium |
| Use when | Local tools, desktop apps, single user | Web service, remote access, many clients |

## Resources vs tools vs prompts

- **Resources:** read-only data at a URI, simple parameters (URI templates). Static or semi-static data.
- **Tools:** anything the model should call, including operations with side effects and anything needing validation or business logic.
- **Prompts:** message templates a user invokes by name, usually telling the model which tools to call for a repeated task.
