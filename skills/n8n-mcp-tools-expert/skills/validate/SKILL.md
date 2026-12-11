---
name: n8n-mcp-tools-expert-validate
description: "Phase 3 of n8n-mcp-tools-expert — validate node configs and whole workflows with an explicit profile, run the validate-fix-validate loop until clean, apply auto-fixes only in preview first, and never call a workflow valid until a validator returned valid true."
---

# Validate (n8n MCP Tools Expert, Phase 3)

Validate early, validate often. Errors flip `valid: false`; warnings and suggestions never do — treat them as a to-review list, not a blocker.

## Inputs

- The route from phase 1 (`live` or `validation-only`; this phase runs on both).
- Node configs from phase 2, or a workflow JSON / workflow ID to validate.

## Budgets

- Max 5 validate → fix cycles per node or workflow. After the fifth failed cycle, stop, report the remaining errors verbatim, and ask the user — do not keep iterating.
- `validate_node` with `mode: "minimal"` for a required-fields check (under 50ms); `mode: "full"` (default) with an explicit profile for real validation.

## Steps

1. **Check required fields first.** Call `validate_node({nodeType: "<SHORT form>", config: {}, mode: "minimal"})` on an empty config to learn what is required before assembling the real config.
2. **Validate with an explicit profile.** Call `validate_node({nodeType, config, profile: "runtime"})`. Profiles gate advisory volume, never accuracy — a config that is `valid` under `runtime` stays `valid` under `strict`:
   - `minimal` — required fields only; fastest, leanest output; use while assembling.
   - `runtime` — errors + security/deprecation warnings; the profile that decides valid/invalid for deployment. **Use this for pre-deployment.**
   - `ai-friendly` — runtime + best-practice advisories (outdated-`typeVersion`, per-node error-handling notes, resource-locator `cachedResultName` advice, long-chain hints). Informational only.
   - `strict` — ai-friendly + strict-only checks (e.g. "Property 'X' won't be used" for leftover parameters hidden by current settings). The most verbose profile; use for a final lint pass only, never mid-build.
3. **Read the response by section.** `errors` contains `missing_required`, `invalid_value`, and `type_mismatch` — each flips `valid: false` and must be fixed. `warnings` and `suggestions` are advice. An outdated-`typeVersion` note or a "without error handling" suggestion under `ai-friendly`/`strict` does not make the workflow invalid.
4. **Run the validate → fix loop.** Fix the errors (add the missing field with a real value; check allowed values in the `get_node` output for `invalid_value`; convert to the correct type for `type_mismatch`; fill in `jsCode`/`pythonCode` for "Code cannot be empty"), then validate again. The original pack reports 23s of thinking and 58s of fixing per cycle — budget for it and do not rush a cycle into a guess.

```javascript
// Input — iteration 1
validate_node({
  nodeType: "nodes-base.slack",
  config: {resource: "channel", operation: "create"},
  profile: "runtime"
})
// Output — iteration 1
{ "valid": false,
  "errors": [{ "type": "missing_required", "property": "name",
               "message": "Channel name is required",
               "fix": "Provide a channel name (lowercase, no spaces, 1-80 characters)" }],
  "summary": { "hasErrors": true, "errorCount": 1, "warningCount": 0, "suggestionCount": 0 } }

// Fix: config.name = "general"
// Input — iteration 2 (same call, config now includes name: "general")
// Output — iteration 2
{ "valid": true, "errors": [], "summary": { "hasErrors": false, "errorCount": 0 } }
```
5. **Validate the whole workflow.** Call `validate_workflow({workflow: {nodes, connections}, options: {validateNodes: true, validateConnections: true, validateExpressions: true, profile: "runtime"}})` for a workflow JSON, or `n8n_validate_workflow({id, options: {...}})` for a workflow already on the instance. It checks node configs, connection validity (no broken references), expression syntax (`{{ }}` patterns), workflow structure (triggers, flow), and AI connections (8 types).
6. **Preview auto-fixes before applying them.** Call `n8n_autofix_workflow({id, applyFixes: false, confidenceThreshold: "medium"})` first. It fixes `expression-format`, `typeversion-correction`, `error-output-config`, `node-type-correction` (90%+ confidence similarity match), `webhook-missing-path`, `typeversion-upgrade`, and `version-migration` guidance. Apply with `applyFixes: true` only after the user approves the preview. Read `postUpdateGuidance` in the response for version-upgrade migration steps. Confidence thresholds: `high` (90%+), `medium` (70–89%, default), `low` (any).
7. **Know what auto-sanitization does and does not do.** On ANY workflow update (create or update_partial), n8n sanitizes ALL nodes: binary operators (equals, contains, greaterThan) lose `singleValue`; unary operators (isEmpty, isNotEmpty, true, false) gain `singleValue: true`; invalid operator structures are corrected; IF v2.2+ nodes gain complete `conditions.options` metadata; Switch v3.2+ nodes gain complete `conditions.options` for all rules. It cannot fix broken connections, branch-count mismatches (3 Switch rules but 2 outputs), or paradoxical corrupt states. Operator shapes are no longer validation errors — validate-only calls leave them alone.
8. **Persist the verdict.** Write `~/workspace/n8n/<task-slug>/validation.md` with each validation call, its verdict, the errors found and fixed, and the final clean result.

## The 8 common mistakes — check each one before reporting valid

| # | Mistake | Fix |
|---|---------|-----|
| 1 | Wrong nodeType format | SHORT `nodes-base.*` for search/validate; FULL `n8n-nodes-base.*` for workflow tools |
| 2 | `detail: "full"` by default | Default `standard` covers 95%; reach for `docs`/`search_properties` instead of `full` |
| 3 | No validation profile | Pass `profile: "runtime"` explicitly |
| 4 | Ignoring auto-sanitization | ALL nodes sanitized on ANY update; it cannot fix broken connections or branch-count mismatches |
| 5 | Not using smart parameters | Use `branch: "true"` / `case: 0` instead of fragile `sourceIndex` math |
| 6 | Omitting `intent` | Always include `intent` on `n8n_update_partial_workflow` for better responses |
| 7 | `parameters` instead of `updates` | `updateNode` takes `updates: {...}`, not `parameters: {...}` |
| 8 | Wrong credential format | Nest by type with `{id, name}` — never a flat string, never a placeholder ID |

## Rules that never bend

- Never report a workflow as valid from a config that was never validated — the validator's `valid: true` is the only pass.
- Never apply auto-fixes without a preview and the user's approval.
- Never treat a warning as an error and never treat an error as a warning — the sections of the response decide.
- After the fifth failed validate → fix cycle, stop and escalate with the errors quoted verbatim.

## Return contract

Return to the coordinator:

- `verdict:` valid | invalid, per node and per workflow, with the exact validator output quoted.
- `errors_fixed:` each error found, the fix applied, and the re-validation result.
- `remaining_errors:` the errors still open after the loop, quoted verbatim, when the verdict is invalid.
- `advisories:` warnings and suggestions kept as a to-review list, marked advisory, never blocking.
- `autofix_preview:` the preview result when run, and whether the user approved applying it.
- `files:` the path of the persisted validation report.
