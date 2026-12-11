---
name: mcp-builder-scoping
description: Phase 1 of mcp-builder — study the service and its API, pick the language (TypeScript v2 or Python FastMCP) and the transport (stdio or Streamable HTTP), build the tool inventory, and decide where the finished server can actually run, before any code is written.
---

# Scoping (MCP Builder, Phase 1)

Decide what gets built before anything gets built. A scoping pass that ends in a vague "wrap the API" wastes the next four phases.

## Inputs

- The user's request: which service, which API, who uses the server, where it runs.
- The service's API documentation (URL, or files the user supplied).
- The main skill's where-it-runs rule: Muse here consumes connectors and skills, not arbitrary MCP servers.

## Steps

1. **Confirm the job is an MCP server at all.** If the user wants the capability inside Muse, stop and say so: check `muse.skill_search` and `muse.connector_search` for an existing connector or skill first. If a connector already covers the service, report that and end the phase with a recommendation, not a server. If the user still wants an MCP server for use in Claude Desktop / Claude Code / another MCP client, continue.
2. **Study the API (budget: at most 3 fetch rounds).** Fetch the API docs with `browser.open` (copy URLs verbatim). Record: base URL, auth method, the 10–20 endpoints that matter most, rate limits, and whether a sandbox/staging environment exists. If the docs are behind a login the user has not supplied, record that as a blocker and stop — never invent endpoints.
3. **Pick the language.** Default: **TypeScript v2** (`@modelcontextprotocol/server`, Zod 4) — the user's stack is Vercel + Supabase, and TypeScript is the recommended stack in the original skill. Pick **Python FastMCP** when the user asks for Python, the API has a Python client, or the server is a local data-processing tool. Record the pick and one reason. If the project already depends on TS SDK v1, keep v1 and say so once; never mix v1 and v2.
4. **Pick the transport.** stdio for local single-user use (Claude Desktop, Claude Code). Streamable HTTP for remote use, multiple clients, or hosting on Vercel. Both when the user wants local and hosted use. Never pick SSE for a new server — it is deprecated. Record the pick and who the client is.
5. **Build the tool inventory.** List every tool the server will expose, in priority order, starting with the most common operations. Cap the list: quick tier 1–3 tools, standard tier 4–15, deep tier 15–25. Mark each tool read-only or destructive. Prefer comprehensive API coverage over a few high-level workflow tools when uncertain — the original skill's rule, kept because agents compose basic tools better than they guess workflow tools.
6. **Decide resources and prompts.** One line each: which read-only data becomes a resource (URI template), which repeated task becomes a prompt. Leave both empty when tools alone cover the job — an empty resources/prompts list is a valid outcome, not a gap.
7. **Write the scope doc** to `~/workspace/mcp-builds/<server-slug>/scope.md`: service, API base URL + auth, language + transport + reason, tool inventory table (name, read-only/destructive, one-line purpose), resources/prompts list, staging/sandbox availability, blockers. No code is written in this phase.

## Return contract

Return to the coordinator:

- `language:` TypeScript v2 or Python FastMCP, with one reason.
- `transport:` stdio, Streamable HTTP, or both, with the client named.
- `tools:` the inventory table (name, read-only/destructive, purpose).
- `resources_prompts:` the list, or `none`.
- `runs_in:` where the finished server can run (Claude Desktop / Claude Code / MCPB / hosted URL), plus the one-sentence note that it does not plug into Muse itself.
- `blockers:` anything that stops the next phase (missing API docs, missing auth, no sandbox for destructive tools).
- `scope_doc:` path of the scope file on disk.

## Rules

- Never invent an endpoint, a field, or an auth method. If the docs do not show it, it is a blocker, not a guess.
- Never promise the server will work inside Muse. The where-it-runs decision is written down in this phase, not discovered in phase 5.
- A destructive tool without a sandbox is flagged in `blockers`, not silently approved.
- Stop conditions: API docs unreachable after 3 fetch attempts; user cannot name the service; an existing connector already covers the job and the user accepts that. In each case return what was found and stop.
