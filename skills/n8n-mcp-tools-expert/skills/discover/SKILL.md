---
name: n8n-mcp-tools-expert-discover
description: "Phase 2 of n8n-mcp-tools-expert — find the right n8n node with search_nodes and read its operations, properties, and examples with get_node, using standard detail by default and fixed token budgets, and never guessing a nodeType or a typeVersion."
---

# Discover (n8n MCP Tools Expert, Phase 2)

Find the node, then understand it. Search before deciding a Code node is needed — data-shaping phrases find the core node first.

## Inputs

- The route from phase 1 (`live` or `validation-only`; this phase runs on both).
- The job the user wants done (e.g. "send a Slack message", "deduplicate a list").

## Budgets

- Max 3 `search_nodes` calls per node hunt; max 2 `get_node` calls per node before re-scoping the query.
- `get_node` detail: `standard` by default (~1–2K tokens, covers 95% of cases). `minimal` (~200 tokens) for a metadata check only. `full` (~3–8K) only for complex debugging, and only once per node.
- Never call `get_node` with `detail: "full"` as the first call on a node.

## Steps

1. **Search by the job, not by the node name.** Call `search_nodes({query: "<job keywords>"})`. Default mode is `OR`; use `AND` when the first result set is noisy, `FUZZY` for a possible typo ("slak" → Slack). Use `source: "core"` when only built-in nodes are wanted. Data-shaping phrases ("group by", "deduplicate", "flatten array", "rename fields", "compare lists", "join two lists", "sort items", "format date") list Summarize, Remove Duplicates, Split Out, Edit Fields, Compare Datasets, Merge, Sort, or Date & Time first — search for the job before deciding a Code node is needed. Question words ("how to …") are ignored by the search; leave them out.
2. **Record both nodeType forms.** `search_nodes` returns `nodeType` (SHORT, for search/validate tools: `nodes-base.slack`) and `workflowNodeType` (FULL, for workflow tools: `n8n-nodes-base.slack`). Copy both into the phase output verbatim — never convert by hand, and never guess a prefix.

```javascript
// Input
search_nodes({query: "slack"})

// Output (one result, abbreviated)
{
  "query": "slack",
  "results": [{
    "nodeType": "nodes-base.slack",                 // search/validate tools
    "workflowNodeType": "n8n-nodes-base.slack",     // workflow tools
    "displayName": "Slack",
    "description": "Consume Slack API",
    "category": "output",
    "relevance": "high"
  }]
}
```
3. **Read the node at standard detail.** Call `get_node({nodeType: "<SHORT form>", includeExamples: true})`. Read the operations and resources, the essential properties (10–20 most common, resolved for the node's current `typeVersion`), the settings inside `options` collections and fixedCollections (pagination, batching, raw body, Merge combine settings), and the metadata (`isAITool`, `isTrigger`, `hasCredentials`). A settings list cut at 25 says so — use `search_properties` or `detail: "full"` for the rest.
4. **Target one field with search_properties.** When a single property is needed (auth, header, body, url, method, credential), call `get_node({nodeType, mode: "search_properties", propertyQuery: "<field>"})` instead of reading the full schema.
5. **Read docs for learning, versions for upgrades.** `mode: "docs"` returns readable markdown with examples and auth guidance — use it when the user must understand the node. `mode: "versions"` lists version history; `mode: "compare"` with `fromVersion`/`toVersion` shows property-level changes; `mode: "breaking"` shows breaking changes only; `mode: "migrations"` shows what auto-migrates. Check versions before upgrading a node's `typeVersion`.
6. **Resolve live dropdown values when the node needs them.** When `get_node` standard detail shows `dynamicOptions: {methodName, methodType, dependsOn}` on a property, the real values come from `n8n_explore_node_resources` — never guess an ID. It needs six parameters, none inferred: `nodeType` (LONG form), `version` (the node `typeVersion` the method belongs to), `methodName` and `methodType` copied verbatim from `dynamicOptions`, and `credentialType` plus a `credentialId` of that type from `n8n_manage_credentials({action: "list"})`. Whatever the method `dependsOn` goes in `currentNodeParameters`; resource-locator values keep their `{__rl: true, mode: "id", value: "…"}` shape. Each result's `value` belongs in the workflow parameter; `name` is display text only. This tool needs `N8N_MCP_ACCESS_TOKEN` — if phase 1 marked it unavailable, report that and stop this step.
7. **Persist the findings.** Write `~/workspace/n8n/<task-slug>/discovery.md` with each node found (both nodeType forms, display name, category, `typeVersion`, operations, the properties the workflow will use, and the example configs worth reusing).

## Rules that never bend

- SHORT form (`nodes-base.*`) for search/validate tools; FULL form (`n8n-nodes-base.*`, `@n8n/n8n-nodes-langchain.*`) for workflow tools. A "Node not found" error means the prefix is wrong — check the form before anything else.
- Never hardcode a `typeVersion` from memory — read it from `get_node` (HTTP Request is at 4.4+, not 4.2).
- Never invent a node that the search did not return. A search with zero results is a finding: report it and ask the user to describe the job differently.

## Return contract

Return to the coordinator:

- `nodes:` one entry per node — SHORT form, FULL form, display name, category, `typeVersion`, operations, properties to use.
- `examples:` the template configs from `includeExamples: true` worth reusing, quoted with their source.
- `unresolved:` any dropdown or resource value that still needs `n8n_explore_node_resources` or a credential the user must pick.
- `searches_run:` each `search_nodes` query and its result count.
- `files:` the path of the persisted discovery report.
