---
name: mcp-builder-implementation
description: Phase 3 of mcp-builder — scaffold the server from the design doc and write the code: shared API client, tools, resources, prompts, stdio and Streamable HTTP transports, with secrets in environment variables only and strict TypeScript or typed Python throughout.
---

# Implementation (MCP Builder, Phase 3)

Write the server the design doc describes — nothing more, nothing less. A tool that is not in the design doc is not written; a design decision that proves wrong is sent back to design, not patched silently in code.

## Inputs

- The design doc from phase 2 (`~/workspace/mcp-builds/<server-slug>/design.md`).
- The scope doc from phase 1 (language, transport, API base URL, auth).

## Steps

1. **Scaffold the project.** TypeScript v2:
   - `{service}-mcp-server/package.json` (`@modelcontextprotocol/server` ^2, `zod` ^4.2.0, `express` + `@modelcontextprotocol/express` + `@modelcontextprotocol/node` only for the HTTP transport), `tsconfig.json` (strict, ES2022, Node16), `src/index.ts` (starts with `#!/usr/bin/env node`), `src/api.ts`, `src/tools/` (one `registerXxxTools(server)` function per domain), `src/constants.ts` (`API_BASE_URL`, `CHARACTER_LIMIT = 25_000`).
   - Python FastMCP: `{service}_mcp/` with `server.py`, `api.py`, `models.py` (Pydantic models), `pyproject.toml` or `requirements.txt` (`mcp`, `pydantic`, `httpx`).
   - Server name follows the convention: TypeScript `{service}-mcp-server`, Python `{service}_mcp`, lowercase, no version numbers.
2. **Write the shared API client first, once.** One helper every tool calls (`apiRequest` / `_make_api_request`): base URL from a constant, auth header from an environment variable, 30-second timeout, client cancellation signal passed through (`ctx.mcpReq.signal` in TypeScript, `httpx` timeout in Python). No tool calls the network directly. No tool reads an API key from anywhere except the environment.
3. **Fail fast on a missing key.** At startup, when a required key is absent, print a clear error to stderr and exit non-zero (`EXAMPLE_API_KEY environment variable is required`). Never embed a fallback key, never read a key from a file in the repo.
4. **Implement tools from the design doc, one per spec.** TypeScript v2: a `createServer()` factory that builds a fresh `McpServer` and registers everything inside it — never a shared module-scope instance. Tools use `registerTool` with `title`, `description`, `inputSchema` (Zod object), `annotations`, and `outputSchema` only where the design says so. Python: `@mcp.tool` with a Pydantic input model and a full docstring (the docstring becomes the description). Upstream data that feeds `structuredContent` is validated against the schema before it is returned.
5. **Implement resources and prompts, if designed.** TypeScript: `registerResource` (fixed URI or `ResourceTemplate`; template variables validated; file paths resolved with `realpath` and rejected outside the root) and `registerPrompt` (with `completable()` arguments where the design lists them). Python: `@mcp.resource` with URI templates and `@mcp.prompt`. Resources throw `ProtocolError` / `ResourceNotFoundError` on missing data — they have no `isError` channel.
6. **Wire the transports.** stdio: `serveStdio(createServer)` (TypeScript) or `mcp.run()` (Python). Never write to stdout in a stdio server — log to stderr only, because one `console.log` corrupts the JSON-RPC stream. Streamable HTTP: `createMcpHandler(createServer)` + `createMcpExpressApp()` + `toNodeHandler()`, mounted at `/mcp`, bound to `127.0.0.1` for local use. For a server exposed beyond localhost, add `requireBearerAuth` with token verification and `expectedResource` set to the server URL, and name allowed hosts explicitly — never bind `0.0.0.0` without Host/Origin validation. Python HTTP: `mcp.run(transport="streamable_http", port=8000)`.
7. **Enforce the response contract in code.** Every list tool paginates with `limit`/`offset` and returns `has_more` + `next_offset`. The character-limit loop shrinks the item list until the rendered text fits 25,000 characters. JSON mode returns `structuredContent` plus the same data as JSON text. Errors are thrown as `Error` with the recovery message from the design doc's error table, so the SDK turns them into readable `isError: true` results.
8. **Build.** TypeScript: `npm run build` must complete with zero errors. Python: `python -m py_compile` on every file, and all imports must resolve. Fix build errors now — a server that does not compile does not pass this phase.
9. **Scan for secrets before returning.** Grep the whole project for `API_KEY = "`, `token = "`, `password`, `sk-`, and any 32+ character hex string that is not a hash in a lockfile. Any hit is fixed before the phase ends. The scan result is reported in the return contract.

## Return contract

Return to the coordinator:

- `server_dir:` path of the project on disk.
- `files:` the source files written.
- `build:` the exact build command run and its result (pass/fail, error text on fail).
- `secret_scan:` clean, or the list of hits found and fixed.
- `deviations:` anything built differently from the design doc, with one reason each — or `none`.

## Rules

- Never mix v1 and v2 imports in a TypeScript project. v1 (`@modelcontextprotocol/sdk/...`, Zod 3, raw-shape schemas) belongs to existing v1 projects only.
- Never write to stdout in a stdio server. Never log a secret, a key, or a full request header.
- Never add a tool, a resource, or a dependency that the design doc does not name. Scope growth goes back to design.
- Stop conditions: the design doc is missing; the build fails on an error the design cannot fix (wrong SDK version, missing dependency the user must approve). Return the error text and stop.
