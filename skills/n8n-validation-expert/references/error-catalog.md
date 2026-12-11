# Error Catalog (n8n Validation Expert)

Condensed from the original `ERROR_CATALOG.md` (czlonkowski/n8n-skills). Every type below gives the signal, the usual cause, and the fix. Frequencies are the original's telemetry, kept as a triage guide, not as a guarantee.

## Errors — must fix before activation

### 1. `missing_required` — about 45% of errors

**Signal:** a required field is absent. **Fix:** add the field. When unsure what is required for a node type, check the node documentation — never guess.

- Slack channel create without `name` → add `name` (lowercase, no spaces, 1–80 characters).
- HTTP Request without a URL → add a valid URL.
- Database node without a connection or query → add both.
- Conditional fields: a field that only appears when another field has a certain value (e.g. a field shown only when `operation` is `create`) is still required in that branch — check the condition as well as the field list.

### 2. `invalid_value` — about 28%

**Signal:** a value is not among the allowed options. **Fix:** use one of the allowed values, exactly as listed. Enums are case-sensitive.

- Operation `send` on a Slack node whose internal value is `post` → use `post` (confirm internal values in the node documentation, not the UI display name).
- HTTP method `FETCH` → use `GET`, `POST`, or another listed method.
- Channel `#General` where the format requires lowercase without spaces → use `#general`.
- Enum with wrong case (`True` vs `true`, `JSON` vs `json`) → match the case exactly.

### 3. `type_mismatch` — about 12%

**Signal:** the value has the wrong data type. **Fix:** convert to the expected type.

- String `"100"` where a number is expected → `100`.
- Number `100` where a string is expected → `"100"`.
- Boolean as string `"true"` → boolean `true`.
- Object where an array is expected → wrap it: `[{...}]`.

### 4. `invalid_expression` — about 8%

**Signal:** an expression is malformed. **Fix:** repair the syntax. Common cases:

- Missing `=` prefix: `{{ $json.field }}` in a field that expects an expression → `={{ $json.field }}`.
- Reference to a node that does not exist (renamed or deleted) → fix the node name in the expression.
- Bad property access (`$json.user.name` when `user` may be absent) → guard it or reference the source node by name: `$('Source Node').item.json.name`.
- Webhook data accessed before it exists → check the trigger output first.

Expression design beyond a syntax repair belongs to the expression skill — hand it off rather than guessing.

### 5. `invalid_reference` — about 5%

**Signal:** a connection or expression names a node that is not in the workflow. **Fix:** remove the stale connection (the `cleanStaleConnections` operation in live mode), create the missing node, or correct the misspelling. Renaming a node without updating its references is the usual cause — check every expression that names it.

### 6. `operator_structure` — about 2%, normalized on save

Binary operators (equals, notEquals, contains, notContains, greaterThan, lessThan, startsWith, endsWith) with a stray `singleValue` property, unary operators (isEmpty, isNotEmpty, true, false) without `singleValue: true`, and missing IF/Switch `conditions.options` metadata are all normalized by n8n on save. Do not hand-fix them. Real errors in this family are only: a v1-shaped `conditions` object on a v2 node, an empty filter with no conditions, and legacy v1 operator names (e.g. `smaller`) inside a v2 structure.

## Warnings — should fix, per-case

### `best_practice`

Missing error handling, no retry logic, rate-limit exposure. Judge with the decision framework in `references/false-positives.md`. Never a hard error — style does not block execution.

### `deprecated`

An old API or feature is in use. Surfaces under every profile. Fix by migrating to the current version; treat an outdated-`typeVersion` suggestion as normal n8n behavior when the version is older but still supported.

### `performance`

An unbounded query or a heavy pattern. Acceptable for small known datasets and dev; fix for production queries on large tables.

### `security`

Hardcoded secrets, unauthenticated webhooks. Surfaces under every profile. Always fix — never accept.

## Patch-operation errors

A patch operation on a node field is strict by design: it errors instead of silently continuing.

- **Find string not found:** the `find` value is not in the target field. Re-read the current field value first; whitespace and line endings matter. Use a regex with `\s+` for flexible whitespace matching.
- **Ambiguous match:** the find string appears more than once. Set `replaceAll: true` to replace all occurrences, or make the find string more specific.
- **Invalid regex pattern:** the pattern is invalid or unsafe. Nested quantifiers such as `(a+)+` and overlapping alternations such as `(\w|\d)+` are rejected as ReDoS risks — simplify the pattern.

## What auto-normalization cannot fix

- Broken connections to non-existent nodes — use `cleanStaleConnections`.
- Branch-count mismatches — add or remove connections or rules so they agree.
- Paradoxical corrupt states (the API returns corrupt data but rejects updates) — may need manual database intervention.

## Recovery patterns

1. **Progressive validation.** Too many errors at once: strip to a minimal valid config, validate, then add features one at a time, validating after each addition. The node that reintroduces the error is the problem.
2. **Error triage.** Fix errors first, review warnings second, consider suggestions last. Never fix all three classes at once.
3. **Check the node definition.** When the requirement is unclear, read the node documentation for that exact node type instead of guessing from the error text.
