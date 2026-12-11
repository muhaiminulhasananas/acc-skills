# n8n-mcp Tool Matrix

Full tool reference for the n8n-mcp-tools-expert skill. Sourced from the czlonkowski/n8n-skills `n8n-mcp-tools-expert` skill (SKILL.md, SEARCH_GUIDE.md, VALIDATION_GUIDE.md, WORKFLOW_GUIDE.md, OPERATIONS_GUIDE.md), read in full 2026-11-16. Speeds are the original pack's reported figures.

## Availability tiers

| Tier | Tools |
|---|---|
| Always available (no n8n API needed) | `search_nodes`, `get_node`, `validate_node`, `validate_workflow`, `search_templates`, `get_template`, `tools_documentation` |
| Requires n8n API (`N8N_API_URL` + `N8N_API_KEY`) | `n8n_create_workflow`, `n8n_update_partial_workflow`, `n8n_update_full_workflow`, `n8n_validate_workflow`, `n8n_list_workflows`, `n8n_get_workflow`, `n8n_delete_workflow`, `n8n_test_workflow`, `n8n_executions`, `n8n_evaluations`, `n8n_deploy_template`, `n8n_workflow_versions`, `n8n_autofix_workflow`, `n8n_manage_datatable`, `n8n_manage_folders`, `n8n_manage_credentials`, `n8n_audit_instance`, `n8n_list_catalog` |
| Requires `N8N_MCP_ACCESS_TOKEN` as well (n8n 2.34+, instance-level MCP) | `n8n_manage_agents`, `n8n_explore_node_resources`, `n8n_test_workflow` methods `prepare`/`pinned`/`direct`, `n8n_workflow_versions` with `source: "native"`, `n8n_manage_datatable` column actions (`addColumn`/`deleteColumn`/`renameColumn`) |

## Node discovery

| Tool | Speed | Key parameters |
|---|---|---|
| `search_nodes` | <20ms | `query` (required), `mode` OR/AND/FUZZY, `limit` (default 20), `source` all/core/community/verified, `includeExamples` |
| `get_node` | <10ms standard | `nodeType` SHORT form (required), `detail` minimal/standard/full, `mode` info/docs/search_properties/versions/compare/breaking/migrations, `includeExamples`, `includeTypeInfo` |
| `n8n_explore_node_resources` | 200ms–5s | `nodeType` LONG form, `version`, `methodName`, `methodType`, `credentialType`, `credentialId`, `currentNodeParameters` — all six required, none inferred |

## Validation

| Tool | Speed | Key parameters |
|---|---|---|
| `validate_node` | <50ms minimal, <100ms full | `nodeType` SHORT form, `config`, `mode` minimal/full, `profile` minimal/runtime/ai-friendly/strict |
| `validate_workflow` | 100–500ms | `workflow: {nodes, connections}`, `options: {validateNodes, validateConnections, validateExpressions, profile}` |
| `n8n_validate_workflow` | 100–500ms | `id`, `options` as above |
| `n8n_autofix_workflow` | 200–1500ms | `id`, `applyFixes` (preview first with `false`), `confidenceThreshold` high/medium/low |

## Workflow management

| Tool | Speed | Key parameters |
|---|---|---|
| `n8n_create_workflow` | 100–500ms | `name`, `nodes` (FULL nodeType forms, UUID v4 IDs), `connections`, `settings`, `parentFolderId` (2.32+) |
| `n8n_update_partial_workflow` | 50–200ms | `id`, `intent` (always), `operations` (21 types), `continueOnError`, `validateOnly` |
| `n8n_update_full_workflow` | 100–500ms | Full workflow replacement; omit `nodeGroups` to keep stored groups |
| `n8n_list_workflows` | — | List with filtering |
| `n8n_get_workflow` | — | `id`, `mode` full/details/active/structure/filtered/minimal |
| `n8n_delete_workflow` | — | `id` — approval first |
| `n8n_deploy_template` | 200–500ms | `templateId`, `name`, `autoFix`, `autoUpgradeVersions`, `stripCredentials` |
| `n8n_workflow_versions` | — | `mode` list/get/diff/rollback/delete/prune, `source` local/native, `workflowId`, `versionId`, `toVersionId`, `timeoutMs` (5000–600000) |
| `n8n_test_workflow` | 5–60s routed | `workflowId`, `method` auto/trigger/prepare/pinned/direct, `pinData`, `triggerNodeName`, `timeoutMs` (5000–600000), `executionMode` manual/production |
| `n8n_executions` | — | `action` get/list/delete, `id`, `workflowId`, `status`, `mode` preview/summary/filtered/full/error, `includeStackTrace` |
| `n8n_evaluations` | — | `action` list_runs/get_run/list_cases/run/cancel, `workflowId`, `runId`, `status`, `cursor` |

## Templates

| Tool | Key parameters |
|---|---|
| `search_templates` | `query`, `searchMode` query/by_nodes/by_task/by_metadata, `nodeTypes`, `task`, `complexity`, `maxSetupMinutes`, `limit` |
| `get_template` | `templateId`, `mode` structure/full |

## Operations (credentials, tables, folders, audit, agents, catalog)

| Tool | Speed | Key parameters |
|---|---|---|
| `n8n_manage_credentials` | 50–500ms | `action` list/get/create/update/delete/getSchema, `id`, `name`, `type`, `data`, `includeUsage` |
| `n8n_manage_datatable` | 50–500ms | `action` createTable/listTables/getTable/updateTable/deleteTable/getRows/insertRows/updateRows/upsertRows/deleteRows/addColumn/deleteColumn/renameColumn, `tableId`, `columns`, `filter`, `data`, `dryRun`, `returnType`, `column`, `columnId`, `timeoutMs` |
| `n8n_manage_folders` | 100–500ms | `action` create/list/get/rename/move/delete, `folderId`, `name`, `parentFolderId`, `nameFilter`, `sortBy`, `skip`, `take` (max 100), `transferToFolderId` |
| `n8n_audit_instance` | 500–5000ms | `categories`, `includeCustomScan` (default true), `customChecks`, `daysAbandonedWorkflow` |
| `n8n_manage_agents` | 150–400ms; `call` 5–60s | `action` reference/search/get/create/mutate/validate/call/publish/unpublish/revert/versions/delete/discover_assets/verify_mcp_server/update_integration, `args.baseConfigHash`, `timeoutMs` (top-level) |
| `n8n_list_catalog` | 50–300ms | `kind` projects/tags |
| `n8n_health_check` | — | `mode` quick/diagnostic; returns the `officialMcp` preflight block |
| `tools_documentation` | — | `topic`, `depth` full; topics include `expression_helpers`, `javascript_code_node_guide`, `python_code_node_guide`, `ai_agents_guide` |

## nodeType format conversion

| Tool family | Form | Example |
|---|---|---|
| Search / validate (`search_nodes`, `get_node`, `validate_node`, `validate_workflow`) | SHORT | `nodes-base.slack`, `nodes-langchain.agent` |
| Workflow (`n8n_create_workflow`, `n8n_update_partial_workflow`) | FULL | `n8n-nodes-base.slack`, `@n8n/n8n-nodes-langchain.agent` |

`search_nodes` returns both: `nodeType` (SHORT) and `workflowNodeType` (FULL).

## Version gates

| Feature | Minimum |
|---|---|
| Folder CRUD | n8n 2.19+, registered free Community tier or up, `folder:*` scopes |
| Canvas groups | n8n 2.28+ |
| Workflow placement (`parentFolderId`, `moveToFolder`) | n8n 2.32+ |
| Evaluations reads | n8n 2.30+, API key created on 2.30+ |
| Evaluations run/cancel | n8n 2.32+, API key created on 2.32+ |
| `N8N_MCP_ACCESS_TOKEN` features (agents, routed runs, native versions, column actions) | n8n 2.34+ |
| Native version diff | n8n 2.36 |
