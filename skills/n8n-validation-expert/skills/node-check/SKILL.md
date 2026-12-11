---
name: n8n-validation-node-check
description: Phase 2 of n8n-validation-expert — check every node's configuration, every connection, and every expression against the error catalog, triage findings by error type, and run the fix loop within budget. Use when the workflow JSON is in hand and node-level validation is needed. Do NOT use for credentials, error paths, or false-positive decisions — later phases own those.
---

# Node Check (n8n Validation Expert, Phase 2)

Check every node, every connection, every expression — then fix the errors, in order, inside a fixed budget.

## Inputs

- `workflow_file` from phase 1, the chosen profile, the saved JSON.
- `references/error-catalog.md` — the error-type table with broken-config → fix examples.

## Steps

1. **Check each node in turn.** For every node, verify: all required fields for its type are present (check the live node documentation with `browser.search` when the type is unfamiliar, max 2 attempts per type — on the second failure mark the finding "schema unverified"); every value matches its allowed options (enums are case-sensitive); every value has the expected type (string `"100"` is not number `100`); every `{{ }}` expression has the `=` prefix, valid syntax, and references a node that exists.
2. **Check the connections graph.** Every connection target must name a node that exists. No node the workflow depends on may be disconnected without a reason. Flag cycles as warnings (a cycle with a real exit — a conditional node, an error output, a bounded counter — is legitimate; a cycle with no exit is an error). Flag multiple trigger nodes: only one executes.
3. **Classify every finding.** Use exactly these types: `missing_required`, `invalid_value`, `type_mismatch`, `invalid_expression`, `invalid_reference`, `operator_structure`. Anything else is a warning or suggestion, not an error — do not promote it.
4. **Handle operator structures by not fixing them.** Binary operators (equals, contains, greaterThan, and the rest) with a stray `singleValue`, unary operators (isEmpty, isNotEmpty, true, false) without one, and missing IF/Switch `conditions.options` metadata are normalized by n8n on save. Leave them alone. Only flag a real error here: a v1-shaped `conditions` object on a v2 node, an empty filter with no conditions, or legacy v1 operator names (e.g. `smaller`) inside a v2 structure.
5. **Fix in severity order, one cycle at a time.** Fix all errors first, then re-run the checks on the changed JSON. One re-run is one cycle. Max 3 cycles. After the third cycle still shows errors, stop patching and switch to progressive validation: strip the workflow to a minimal valid config, re-add nodes one at a time, checking after each addition, and report which node reintroduces the error.
6. **Hand off expression and code fixes you cannot settle.** An `invalid_expression` that needs expression design, or a Code-node problem, goes to the expression or code skill — record the handoff in the findings instead of guessing a fix.

## Return contract

Return to the coordinator:

- `errors:` list, each with node name, field, error type, message, and fix applied (or "unfixed" with the reason).
- `warnings:` list, each with node name, message, and type (`best_practice`, `deprecated`, `security`, `performance`).
- `suggestions:` list, each with node name and message.
- `cycles_used:` number, max 3. `progressive_validation:` yes/no and which node reintroduced the error, if used.
- `schema_unverified:` nodes whose type could not be checked live, if any.
- `handoffs:` expression or code fixes passed to another skill, if any.
- `valid:` true only when errors is empty.
