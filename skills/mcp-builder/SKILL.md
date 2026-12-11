---
name: mcp-builder
description: "Use when the user asks to build an MCP (Model Context Protocol) server, wrap an API as MCP tools, add resources or prompts to a server, pick a transport (stdio or Streamable HTTP), test a server with the MCP Inspector, package a server for Claude Desktop, Claude Code, or MCPB, or evaluate whether an MCP server lets a model answer real questions. Use when the user says 'MCP server', 'build me an MCP server', 'wrap this API for Claude', 'FastMCP', or 'MCP tools'. Do NOT use to connect an MCP server to Muse itself, to add a connector to this workspace, or for a plain REST API with no MCP layer — Muse here consumes connectors and skills, not arbitrary MCP servers, so a server built by this skill runs in Claude Desktop, Claude Code, MCPB, or another MCP client, or as a hosted Streamable HTTP service."
---

# MCP Builder (Muse)

Build an MCP server that lets a model do real work through well-designed tools — one phase at a time, one dedicated agent per phase, with a verification gate after every phase. The spine is Anthropic's `mcp-builder` skill (anthropics/skills, read in full 2026-11-16: SKILL.md, all four reference guides, both scripts). This version keeps that spine and fixes what it lacks: a scoping gate that stops a server nobody can use, a design phase with fixed budgets, a keyless smoke test, an evaluation phase that does not need an Anthropic API key, Vercel deployment for the HTTP transport, and an honest statement of where the finished server can run.

## Where a built server can actually run — read this first

Muse in this workspace consumes **connectors and skills**. It does not load an arbitrary MCP server the user built. Say this to the user before building, in one sentence, and never claim otherwise:

- A server built by this skill runs in **Claude Desktop** (local stdio config), **Claude Code** (`claude mcp add`), **MCPB / Claude Desktop extensions**, or any other MCP client that accepts a stdio command or a Streamable HTTP URL.
- A Streamable HTTP server can be hosted — Vercel is the user's preferred host — and then any MCP client can reach it at its URL.
- If the user wants the capability *inside Muse*, the answer is a connector (check `muse.connector_search` first) or a custom skill, not an MCP server. The evaluation-packaging phase records this decision in the handoff so nobody re-litigates it later.

## When to use

- The user asks to build an MCP server, wrap an API as MCP tools, or expose a service to a model.
- The user asks for MCP resources, prompts, transports, the MCP Inspector, or packaging for Claude Desktop / Claude Code / MCPB.
- The user asks whether an existing MCP server is any good, or wants it evaluated.

## When NOT to use

- The user wants a capability inside Muse itself — use a connector or a custom skill instead (see above).
- The user wants a plain REST API, a website, or a webhook with no MCP layer — that is a different job.
- A one-line question about what MCP is — answer directly, no phases.
- The user names a service that already has a connected connector here (GitHub, Gmail, Stripe, Google Sheets, and the rest) — say so and use the connector; building an MCP server for it duplicates working access.

## Effort tiers — scale to the job

| Tier | When | Phases | Evaluation |
|---|---|---|---|
| quick | One small server: 1–3 tools, one transport, local use only | Scoping → design → implementation → verification (no eval phase) | Smoke test only |
| standard | The default: a real service wrapper, 4–15 tools, both transports or one remote transport | All 5 phases | 10-question eval file, answers verified by hand |
| deep | Public or shared server, destructive tools, auth, or a paying audience | All 5 phases, verification runs twice (after implementation and after fixes) | 10-question eval file + a second pass on every failed question |

Never run the deep tier on a quick job. Never present a quick tier as an evaluated server.

## Phases — one subagent per phase

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

| Phase | Sub-skill | Does | Gate |
|---|---|---|---|
| 1. Scoping | `skills/scoping/SKILL.md` | Service + API study, language pick (TypeScript v2 default, Python FastMCP), transport pick, tool inventory, where-it-runs decision, budget | Tool inventory approved by the user when destructive tools or auth are involved; otherwise proceed |
| 2. Design | `skills/design/SKILL.md` | Tool/resource/prompt design: names, Zod 4 / Pydantic v2 schemas, annotations, pagination, 25,000-character limit, error messages | Design doc on disk; every tool has a name, description, schema, and annotations before code starts |
| 3. Implementation | `skills/implementation/SKILL.md` | Scaffold, shared API client, tools, resources, prompts, stdio + Streamable HTTP, security (env keys only, DNS rebinding, bearer auth) | `npm run build` / `py_compile` passes; no secret in any file |
| 4. Verification | `skills/verification/SKILL.md` | Keyless smoke test, MCP Inspector pass, quality checklists, fix loop (max 3 rounds) | Smoke test exits 0 and Inspector lists every tool; no gate pass, no delivery |
| 5. Evaluation + packaging | `skills/evaluation-packaging/SKILL.md` | 10-question eval XML with hand-verified answers, packaging config, deploy notes, handoff doc | Eval file on disk with 10 verified answers; handoff states where the server runs and where it does not |

## Worked examples

**Example 1 — standard tier, ShopExample.** the user: "Build an MCP server for ShopExample so Claude can look up shops and place test orders." Scoping picks TypeScript v2 (his stack is Vercel + Supabase), Streamable HTTP hosted on Vercel plus stdio for local use, and an inventory of 6 tools: `shop-example_search_shops`, `shop-example_list_products`, `shop-example_get_order`, `shop-example_create_order`, `shop-example_track_order`, `shop-example_list_zones`. Design marks the two write tools `destructiveHint: true, readOnlyHint: false` and requires user approval before the eval phase calls them — so the eval file uses read-only questions only. Verification runs the smoke test against a staging API key in the environment, never in a file. Packaging delivers a Claude Desktop config snippet, a `claude mcp add` command, and the Vercel deploy steps, plus the one-sentence honesty note that the server does not plug into Muse itself.

**Example 2 — quick tier.** the user: "Wrap the public weather API as an MCP server for my laptop." Scoping picks Python FastMCP, stdio only, 2 tools (`weather_current`, `weather_forecast`), no auth, no eval phase. Design writes the two tool specs in one pass. Implementation writes one file. Verification runs the smoke test and one Inspector check. Delivery is the file path plus the Claude Desktop config block.

## Rules that never bend

- **No secret ever lands in a file, in chat, or in a command line.** API keys live in environment variables only. The server exits with a clear error when a required key is missing. Never ask the user to paste a key or token in chat.
- **Never claim a capability that was not run and seen.** A build that was not compiled, a smoke test that was not executed, an Inspector check that was not opened — none of these are "done". Report exactly which checks ran and their result.
- **Destructive tools need user approval before they are exercised.** Eval questions are read-only. A `create`, `update`, or `delete` tool is tested against a staging/sandbox target, or not tested live at all — and the handoff says which.
- **SSE is deprecated.** New servers use stdio or Streamable HTTP. Never scaffold SSE for a new server; mention it only when an existing server already uses it.
- **TypeScript v2 is the default for new servers** (`@modelcontextprotocol/server`, Zod 4). v1 (`@modelcontextprotocol/sdk`) is for existing v1 projects only, and the skill says so once and continues with v1. Never mix v1 and v2 imports in one project.
- **Tool descriptions decide whether a model calls the tool.** Every description says what the tool does, what it returns, when to use a sibling tool instead, and gives one example request. JSDoc comments are not extracted — the description field carries the documentation.
- **Responses stay under 25,000 characters by returning fewer items**, never by cutting text mid-item. `next_offset` then points at the first item left out.
- **Approval before any outward action.** No deploy, no publish, no message, no email without the user's explicit approval for that step.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase, briefed with the phase sub-skill file.
- `browser.search` / `browser.open` — read the MCP specification (`https://modelcontextprotocol.io/sitemap.xml`, then `.md` pages), the TypeScript SDK v2 docs index (`https://ts.sdk.modelcontextprotocol.io/v2/llms.txt`), and the Python SDK README. Copy URLs verbatim from tool results, never guess them.
- `muse.exec` — `npm run build`, `python -m py_compile`, the smoke test, `npx @modelcontextprotocol/inspector`.
- `muse.read` / `muse.write` — server source, configs, eval XML, handoff doc.
- `muse.skill_search` — check for an overlapping local skill before building (e.g. `custom-connector-setup` for a connector instead of an MCP server).
- Artifact tools — write the handoff doc as a document when the user asked for a file.
