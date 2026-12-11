---
name: n8n-mcp-tools-expert-build
description: "Phase 4 of n8n-mcp-tools-expert — create and iteratively edit n8n workflows with n8n_update_partial_workflow, deploy templates, run test executions, inspect executions, and manage versions, validating after every significant change and activating only with approval."
---

# Build (n8n MCP Tools Expert, Phase 4)

Build iteratively, never one-shot. Create, validate, edit in small steps, validate again, then activate — with the user's approval for activation.

## Inputs

- The route from phase 1 — this phase runs only on `live`. On `validation-only`, stop and return the validated configs for the user to apply.
- Validated node configs from phase 3, or a template ID, or a workflow ID to edit.

## Budgets

- Build in steps of at most 3 operations per `n8n_update_partial_workflow` call; validate after every significant change.
- Max 10 update calls per workflow before re-validating the whole workflow with `n8n_validate_workflow`.

## Steps

1. **Create the workflow.** Call `n8n_create_workflow({name, nodes, connections, settings, parentFolderId})` with FULL nodeType forms (`n8n-nodes-base.webhook`, `@n8n/n8n-nodes-langchain.agent`), UUID v4 node IDs, and `typeVersion` values read from `get_node`. Omit the `credentials` block entirely when the real credential ID is unknown — a placeholder ID disables the credential selector in the n8n UI. `parentFolderId` places the workflow in a folder at creation (n8n 2.32+; on older instances the whole create is rejected with a 400 naming the field — retry without it). Workflows are created inactive. Auto-sanitization runs on creation.
2. **Validate immediately.** Call `n8n_validate_workflow({id})` on the created workflow before any edit.
3. **Edit with partial updates.** Call `n8n_update_partial_workflow({id, intent: "<what this change does>", operations: [...]})` — always include `intent`. The 21 operation types:
   - Node (7): `addNode`, `removeNode`, `updateNode` (takes `updates: {...}`, never `parameters`), `patchNodeField`, `moveNode`, `enableNode`, `disableNode`.
   - Connection (5): `addConnection`, `removeConnection`, `rewireConnection`, `cleanStaleConnections`, `replaceConnections`.
   - Metadata (5): `updateSettings`, `updateName`, `setNodeGroups`, `addTag`, `removeTag`.
   - Activation (2): `activateWorkflow`, `deactivateWorkflow`.
   - Project (2): `transferWorkflow`, `moveToFolder` (`parentFolderId: null` = project root, n8n 2.32+).
   - Use `continueOnError: true` only when a best-effort partial application is acceptable, and say so in the report. Use `validateOnly: true` to preview an update without applying it.
4. **Use smart parameters for multi-output nodes.** IF nodes: `branch: "true"` / `branch: "false"` instead of `sourceIndex` math. Switch nodes: `case: 0`, `case: 1`. AI connections: pass `sourceOutput` with one of the 8 types — `ai_languageModel`, `ai_tool`, `ai_memory`, `ai_outputParser`, `ai_embedding`, `ai_vectorStore`, `ai_document`, `ai_textSplitter`.
5. **Make surgical string edits with patchNodeField.** For code, HTML, email templates, or JSON bodies, use `patchNodeField` with `fieldPath` (dot notation, e.g. `parameters.jsCode`) and `patches: [{find, replace, replaceAll, regex}]`. It is strict: a find string that is absent errors, and multiple matches without `replaceAll: true` error. Max 50 patches per operation; regex patterns capped at 500 characters; ReDoS-safe (rejects nested quantifiers like `(a+)+`). Patches apply sequentially — order matters.
6. **Remove properties with null.** Set a property to `null` in `updates` to remove it (e.g. remove deprecated `continueOnFail`, add `onError: "continueErrorOutput"` in the same update).
7. **Group the canvas deliberately.** `setNodeGroups` replaces the whole group list — pass every group to keep, `[]` to ungroup everything. Members must form a single connected run with one way in and one way out; a trigger can never be inside a group. n8n-mcp reconciles groups at the end of a diff (a removed grouped node is pruned from its group, an empty group is dropped) and reports every adjustment in `details.warnings` — read them, because they are the only signal that a grouping changed as a side effect of an edit. `n8n_create_workflow` and `n8n_update_full_workflow` take `nodeGroups` with node IDs; on a full update, omit the field to keep stored groups.
8. **Deploy a template for a quick start.** `search_templates` modes: `query` (default), `by_nodes` (node types), `by_task` (task type), `by_metadata` (complexity, max setup minutes). `get_template({templateId, mode: "structure"})` for nodes + connections only, `mode: "full"` for complete workflow JSON. `n8n_deploy_template({templateId, name, autoFix: true, autoUpgradeVersions: true, stripCredentials: true})` returns the workflow ID, required credentials, and fixes applied.
9. **Test before activating.** `n8n_test_workflow` method picks the path:
   - `auto` (default) / `trigger` — fires a webhook/form/chat trigger over HTTP through the Public API; the workflow must be active. `auto` never runs anything through n8n's MCP server.
   - `prepare` — read-only: lists the nodes that need pinned data.
   - `pinned` — runs with `pinData` standing in for trigger, credentialed, and HTTP Request nodes; every other node still runs. `pinData` is keyed by node name, every value an array of items wrapped as `{"json": {...}}`, never a flat object, and must be non-empty.
   - `direct` — starts a run and returns once it has started; nothing is pinned, so every node runs. Poll `n8n_executions({action: "get", id: executionId})` for the outcome — `direct` reports success with an `executionId` regardless of how the run ends.
   - `prepare`/`pinned`/`direct` need `N8N_MCP_ACCESS_TOKEN` (n8n 2.34+) and the workflow's "Available in MCP" setting. A workflow with that setting off answers `WORKFLOW_NOT_EXPOSED`; re-running with `exposeToMcp: true` turns it on and retries once — a visible, persistent change, so ask the user first.
   - Both routed run methods execute real nodes. Confirm with the user before running a workflow that writes anywhere. `executionMode: "production"` (on `direct`) changes the execution context, not whether the run has side effects — pass it only when the user asked for it.
10. **Activate only with approval.** `operations: [{type: "activateWorkflow"}]` after validation is clean and the user approved activation. Deactivate with `deactivateWorkflow` for maintenance.
11. **Inspect executions.** `n8n_executions({action: "get", id, mode: "summary"})` for a preview; `mode: "error"` with `includeStackTrace: true` for debugging; `mode: "filtered"` / `mode: "full"` for detail. `n8n_executions({action: "list", workflowId, status: "error" | "success" | "waiting", limit: 100})` lists runs. `n8n_executions({action: "delete", id})` deletes one — approval first.
12. **Manage versions.** `n8n_workflow_versions` reads two independent histories, selected with `source`:
    - `source: "local"` (default) — snapshots n8n-mcp takes before it changes a workflow; any n8n version, no token, numeric IDs; blind to edits made in the n8n UI; the only source that supports `delete` and `prune`.
    - `source: "native"` — n8n's own history, the same list the UI shows; needs `N8N_MCP_ACCESS_TOKEN` (n8n 2.34+; native `diff` needs 2.36) and "Available in MCP"; string IDs; `list` capped at 50 with `offset`; `delete`/`prune` refused with `MODE_NOT_SUPPORTED_FOR_SOURCE`; native rollback runs without local validation.
    - `mode: "diff"` compares two versions from the same source and workflow; a local diff reports added/removed/modified nodes as node IDs (`data.format: "n8n-mcp"`), a native diff is n8n's own field-level before/after payload (`data.format: "n8n"`). Branch on `data.format`, never assume field names.
    - Rollback: `mode: "rollback"` with `validateBefore: true` (local only; native ignores it).
13. **Run evaluations only with approval.** `n8n_evaluations` actions: `list_runs`, `get_run` (aggregated metrics incl. `promptTokens`, `completionTokens`, `totalTokens`, `executionTime`), `list_cases` (default limit 20, paginate with `cursor`), `run`, `cancel`. Reads need n8n 2.30+ with a key created on 2.30+; `run`/`cancel` need 2.32+ with a key created on 2.32+. `run` executes the workflow once per dataset row — real nodes fire and LLM metric calls cost money — so ask the user before starting a run, especially against a large dataset. Compare `metrics` across runs of the same workflow to catch prompt/model regressions.
14. **Read big workflows in two passes.** `n8n_get_workflow` modes: `full` (default, draft JSON + metadata), `details` (full + execution stats), `active` (the published graph; `code: "NO_ACTIVE_VERSION"` when never activated), `structure` (nodes + connections only, no parameters), `filtered` (full config of only the nodes named in `nodeNames`, matched by name or ID; check `notFound` before assuming a node is missing), `minimal` (ID, name, active, tags). For a large workflow: `structure` first to learn node names, then `filtered` for the heavy node — this avoids client-side truncation of a Code node's source.
15. **Persist the build.** Write the workflow JSON and a build log to `~/workspace/n8n/<workflow-slug>/` after every create/update, so a later session can resume from disk instead of re-fetching.

## Rules that never bend

- Never build a workflow in one shot — iterate, validate, iterate.
- Never activate a workflow the user has not approved for activation.
- Never run a workflow that writes anywhere without the user's explicit approval for that run.
- Never delete a workflow, an execution, or a version without the user's explicit approval for that deletion.
- Never enable "Available in MCP" (`exposeToMcp: true`) without asking first — it is a visible, persistent change to the workflow.
- A folder placement is write-only: verify it via `n8n_manage_folders({action: "get"})` counts, never by reading the workflow. If a mixed update fails after the PUT persisted, the rollback restores the graph but cannot restore the previous folder — say so in the report.

## Return contract

Return to the coordinator:

- `workflow_id:` the n8n ID, or `none`.
- `validation:` the post-build `n8n_validate_workflow` verdict, quoted.
- `operations_applied:` each update call with its `intent` and the operations it ran.
- `test_result:` the test-run method, backend, execution ID, and outcome — or `not run` with the reason.
- `active:` yes | no, and who approved the activation when yes.
- `versions:` the version IDs created or rolled back to, with the source (`local` | `native`).
- `files:` paths of the persisted workflow JSON and build log.
