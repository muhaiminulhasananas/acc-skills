---
name: n8n-mcp-tools-expert
description: "Use when the user asks to work with n8n workflows, nodes, or automation through the n8n MCP server — searching for nodes, validating a node or workflow configuration, creating or editing a workflow, deploying a template, running or inspecting an execution, managing credentials, data tables, or folders, or auditing an n8n instance. Do NOT use for automation the user can already do through Zapier, which is the connected automation app here, and do NOT use it when no n8n instance and no n8n MCP server are set up — in that case say so plainly and offer the Zapier route instead of pretending the MCP tools ran."
---

# n8n MCP Tools Expert (Muse)

Expert use of n8n's MCP tools: workflow CRUD, execution inspection, and the node catalog, through the n8n-mcp server. Built from the `n8n-mcp-tools-expert` skill in czlonkowski/n8n-skills (read in full, 2026-11-16: SKILL.md, SEARCH_GUIDE.md, VALIDATION_GUIDE.md, WORKFLOW_GUIDE.md, OPERATIONS_GUIDE.md, README.md — 3,133 lines), rewritten as a Muse-native skill with a prerequisite gate, phased dispatch, fixed budgets, approval gates, and a structured return contract. No line is copied from the original.

## The honest prerequisite — read this first

**Muse has no n8n connector.** The MCP tools in this skill exist only when an n8n-mcp server is connected to the agent, backed by a running n8n instance. Phase 1 (`skills/prereqs/SKILL.md`) checks this before any other phase runs. Until that check passes, no MCP tool call is real.

- **What the skill needs to run:** a reachable n8n instance (`N8N_API_URL` + `N8N_API_KEY`) and the n8n-mcp server (`npx n8n-mcp`, `MCP_MODE: stdio`). A second token, `N8N_MCP_ACCESS_TOKEN` (n8n Settings → Instance-level MCP, n8n 2.34+), gates the agent tools, the routed run methods, native version history, and data-table column actions.
- **What is already connected here:** Zapier is the connected automation app. If the user has no n8n instance, offer the Zapier route for the same automation instead of pretending n8n ran.
- **What never happens:** no API key, access token, or credential value is ever pasted in chat, written into a skill file, or shown in output. The user connects the server and supplies keys through the secure connection flow. `n8n_manage_credentials` never returns secrets — its `get`/`create`/`update` responses strip the `data` field.

## When to use

- The user asks to find an n8n node, understand its operations, or configure it.
- The user asks to validate a node config or a whole workflow before deploying it.
- The user asks to create, edit, activate, test, version, or delete a workflow.
- The user asks to deploy a template, manage data tables, folders, or credentials, or audit an n8n instance.
- The user mentions n8n, workflows, nodes, or automation **and** the prereq check has passed.

## When NOT to use

- No n8n instance and no n8n-mcp server are set up — say so and offer Zapier.
- The task is a one-off automation Zapier already covers and the user has not asked for n8n.
- The user asks for n8n workflow *design patterns* or expression syntax — those belong to the sibling n8n skills (workflow patterns, expression syntax), not to tool usage.
- A single quick fact about n8n — answer with `browser.search` directly.

## Phases — one subagent per phase

Dispatch with `subagent.spawn`, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the returned tool output on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Prerequisites | `skills/prereqs/SKILL.md` | Availability gate: server connected? API key set? token-gated tools reachable? Pick live, validation-only, or Zapier route |
| 2. Discover | `skills/discover/SKILL.md` | search_nodes → get_node (standard detail default, modes, fixed token budgets) |
| 3. Validate | `skills/validate/SKILL.md` | validate_node with explicit profile, validate_workflow, autofix, the 8 common mistakes, auto-sanitization limits |
| 4. Build | `skills/build/SKILL.md` | create / update_partial (21 operations, intent, smart parameters, patchNodeField), templates, versions, test runs, executions |
| 5. Operate | `skills/operate/SKILL.md` | credentials, data tables, folders, audit, agents, catalog, activation and destructive-action approval gates, return contract |

## The rules that never bend

1. **Prereq gate first.** No MCP tool call before phase 1 returns `live`, `validation-only`, or `zapier`. A `validation-only` run may search nodes, read docs, and validate configs — it may not create, edit, activate, run, or delete anything on an instance.
2. **nodeType formats differ — never mix them.** Search/validate tools take the SHORT form (`nodes-base.slack`, `nodes-langchain.agent`). Workflow tools take the FULL form (`n8n-nodes-base.slack`, `@n8n/n8n-nodes-langchain.agent`). `search_nodes` returns both forms; copy the right one from its output.
3. **Validate with an explicit profile.** `profile: "runtime"` for pre-deployment (it decides valid/invalid). `minimal` while assembling, `ai-friendly`/`strict` only for a final polish pass — profiles change advisory volume, never accuracy.
4. **Build iteratively, never one-shot.** Create, validate, update in small steps, validate again, then activate. The original pack's telemetry reports 56s average between edits and `n8n_update_partial_workflow` as the most-used tool — the method follows the telemetry.
5. **Approval before any side effect.** Creating, editing, activating, running, or deleting a workflow; deleting a column (values are dropped with no undo); deleting or rotating a credential; publishing an agent; enabling a workflow's "Available in MCP" setting (`exposeToMcp: true` is a visible, persistent change) — each needs the user's explicit approval for that action. Say what will run and what it will change, then wait.
6. **Never claim what was not run or seen.** A workflow is "valid" only after a validator returned `valid: true`. A workflow is "running" only after an execution returned an ID and a status. A folder placement is write-only — verify it through folder counts, never by reading the workflow.
7. **Node JSON hygiene.** Never emit a `credentials` block with a placeholder ID — a fake ID disables the credential selector in the n8n UI permanently for that node. Omit the block when the real ID is unknown; discover real IDs with `n8n_manage_credentials({action: "list"})` first. Generate UUID v4 node IDs. Check `typeVersion` from `get_node`, never from memory.
8. **Token discipline.** `get_node` default detail is `standard` (~1–2K tokens, covers 95% of cases). `detail: "full"` (~3–8K) only for complex debugging. `search_properties` beats `full` for one field.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase; phases 2–5 may run in sequence on one workflow, never in parallel on the same workflow ID.
- n8n-mcp tools — the skill's tools, gated by phase 1. Full matrix with availability, parameters, and speeds: `references/tool-matrix.md`.
- `muse.read` / `muse.write` / `muse.exec` — persist workflow JSON, validation reports, and audit output under `~/workspace/n8n/<workflow-slug>/` so later sessions reuse them instead of re-fetching.
- `browser.search` / `browser.open` — n8n docs and template pages when the MCP server cannot answer (e.g. a node the server does not know).
- Zapier connector — the fallback automation route when phase 1 returns `zapier`.

## Worked example 1 — live route

User: "ShopExample gets a new order — send it to the rider Slack channel."

1. **Prereqs** returns `live`: n8n-mcp connected, API key set, health check green.
2. **Discover**: `search_nodes({query: "webhook"})` → `nodes-base.webhook`; `search_nodes({query: "slack"})` → `nodes-base.slack`; `get_node` standard detail on both, `includeExamples: true` on Slack.
3. **Validate**: `validate_node` each config with `profile: "runtime"`; fix the missing `channel` error; re-validate until clean.
4. **Build**: `n8n_create_workflow` with FULL nodeType forms and UUID v4 node IDs, no `credentials` block (no Slack credential ID known yet — the user picks it in the UI). `n8n_validate_workflow({id})`, then `activateWorkflow` only after the user approves activation.
5. **Operate**: return the workflow ID, the activation state, the validation result, and the one open item (Slack credential to pick in the UI) — plus the persisted files under `~/workspace/n8n/shop-example-order-to-slack/`.

## Worked example 2 — validation-only route

User: "Here is my workflow JSON — is it valid?" (No n8n instance connected.)

1. **Prereqs** returns `validation-only`: the n8n-mcp server answers node search and validation, but the health check shows no API connectivity.
2. **Discover**: the workflow uses `nodes-base.httpRequest` and `nodes-base.if`; `get_node` standard detail confirms the operations and the `typeVersion` values in the JSON.
3. **Validate**: `validate_workflow` with `profile: "runtime"` returns `valid: false` — one error, `missing_required` on the HTTP Request node's `url`, plus one advisory (outdated `typeVersion` on the IF node, `ai-friendly` only). The fix (add the real URL) is applied to the JSON on disk, the workflow re-validates to `valid: true`, and the advisory is listed as a to-review item, not a blocker.
4. **Build** does not run — the route forbids it. The report says plainly: nothing was created on any instance, because no instance is connected.
5. **Operate**: return the verdict, the fixed JSON path under `~/workspace/n8n/validate-pasted-workflow/`, and the one step that would unlock deployment (connect an n8n instance).

## Return contract

Every run ends with:

- `route:` live | validation-only | zapier — which route phase 1 picked and why.
- `workflow_id:` the n8n ID, or `none` when nothing was created.
- `validation:` the validator's verdict per node/workflow (`valid: true/false`, error count), with the exact tool output quoted, never paraphrased into a pass.
- `actions_taken:` each MCP call that changed state, with the user's approval noted.
- `open_items:` what still needs the user (credential to pick, activation to approve, setting to enable).
- `files:` paths under `~/workspace/n8n/<workflow-slug>/` where the workflow JSON and reports were saved.
- `not_checked:` anything the run did not verify.

## What the original lacked (fixed here)

- No availability gate: it assumed Claude Code MCP tools were present. Phase 1 now gates every run and names the Zapier fallback.
- No approval gates for destructive or side-effecting calls. Phase 5 now gates each one.
- No return contract and no persistence. Runs now end with a fixed schema and files on disk.
- No fixed token budgets per phase. Discover now caps detail levels and call counts.
- Flat structure (one SKILL.md + 4 guides, no dispatch). Now 5 phased sub-skills with `subagent.spawn` dispatch.
- Stale counts in its own README (says 5 files, ships 6; says 18 operation types in one place, 21 in another). Counts here are verified against the guides: 21 update operations, 6 skill files in the original pack.
