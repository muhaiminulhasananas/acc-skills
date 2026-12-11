---
name: n8n-mcp-tools-expert-prereqs
description: "Phase 1 of n8n-mcp-tools-expert — gate every run on real availability: check whether the n8n-mcp server is connected, whether the n8n instance and API key are set, whether the N8N_MCP_ACCESS_TOKEN-gated tools are reachable, and pick the live, validation-only, or Zapier route before any other phase runs."
---

# Prerequisites (n8n MCP Tools Expert, Phase 1)

No MCP tool call is real until this phase returns a route. Run this phase first on every task, even when the user says the server "is already set up" — a stale setup is the most common failure mode.

## Inputs

- The user's request (what they want n8n to do).
- Whether the user named an n8n instance URL or said the server is connected.

## Steps

1. **Check for an n8n-mcp server connection.** Look for the n8n-mcp MCP server in the agent's connected tools. If no n8n-mcp tools (`search_nodes`, `get_node`, `n8n_health_check`) are available, the route is `zapier` — stop here and return the report in the return contract.
2. **Run the health check.** Call `n8n_health_check()` for a quick check, or `n8n_health_check({mode: "diagnostic"})` when a previous run failed or the user reports errors. Record status, API connectivity, and the `officialMcp` block: `{configured, endpoint, reachable, toolCount, agentTools}`.
3. **Classify API availability.** If the health check shows API connectivity, the route is `live`. If the server answers but the API is unreachable or no API key is configured, the route is `validation-only`: node search, node docs, template search, and config validation still work; nothing may be created, edited, activated, run, or deleted on an instance.
4. **Classify token-gated tools.** Read the `officialMcp` block from step 2. If `configured` is false, mark these tools unavailable and say so in the report: `n8n_manage_agents`, `n8n_explore_node_resources`, `n8n_test_workflow` methods `prepare`/`pinned`/`direct`, `n8n_workflow_versions` with `source: "native"`, and the data-table column actions (`addColumn`/`deleteColumn`/`renameColumn`). Do not discover the gap through a `NOT_CONFIGURED` envelope mid-task.
5. **Check version-gated features against the instance version.** Record the n8n version when the health check reports it. Folder CRUD needs n8n 2.19+; workflow placement (`parentFolderId`, `moveToFolder`) needs 2.32+; canvas groups need 2.28+; evaluations reads need 2.30+ with a key created on 2.30+, run/cancel need 2.32+ with a key created on 2.32+; native version diff needs 2.36. A feature below its minimum version is unavailable — report it, do not retry it.
6. **Decide the Zapier fallback.** When the route is `zapier`, name the Zapier action that covers the user's request (or state that no Zapier action covers it) and stop. Never present a Zapier plan as an n8n result.
7. **Persist the gate result.** Write `~/workspace/n8n/<task-slug>/prereqs.md` with the route, the health-check output, the instance version, and the token-gated tool list, so later phases and later sessions reuse it instead of re-checking.

## Rules that never bend

- Never call an MCP tool that writes state before this phase returns `live`.
- Never ask the user to paste an API key, access token, or credential value in chat. Keys go through the secure connection flow; the user connects the server.
- Never report "connected" from a config file alone — only a health-check response proves it.
- A `validation-only` route is a real outcome, not a failure: deliver the search and validation work, and list the one step (connecting the instance) that would unlock the rest.

## Return contract

Return to the coordinator:

- `route:` live | validation-only | zapier, with the one-line reason.
- `health:` the `n8n_health_check` result (status, API connectivity, `officialMcp` block) quoted, not paraphrased.
- `instance_version:` the n8n version when known, else `unknown`.
- `token_gated_available:` yes | no, with the list of gated tools that are reachable.
- `zapier_fallback:` the Zapier action that covers the request, or `none`, when the route is `zapier`.
- `files:` the path of the persisted prereqs report.
- `blockers:` each missing piece (server, API key, token, version) with the exact step that fixes it.
