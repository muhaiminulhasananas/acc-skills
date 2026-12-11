---
name: n8n-validation-credential-error-path
description: Phase 3 of n8n-validation-expert — scan for hardcoded secrets and placeholder credential IDs, verify credential references, and check error-path coverage including error outputs, Switch fallback, and webhook authentication. Use when node checks pass and the workflow needs its security and failure paths verified. Do NOT use to fix node config errors or to judge warnings — other phases own those.
---

# Credential and Error-Path Check (n8n Validation Expert, Phase 3)

Secrets stay secret, and failures must have somewhere to go. Check both on the real JSON.

## Inputs

- `workflow_file` from phase 1, node-check findings from phase 2.
- `references/review-checklist.md` — the severity-tiered review checklist, MUST FIX section first.

## Steps

1. **Scan every text field for secrets — without ever printing one.** Search node parameters, headers, query strings, Set-node values, and Code-node bodies for bearer tokens, API keys, passwords, and `sk-` style keys. For each hit report only the node name and the field path (e.g. `HTTP Request / headerParameters / Authorization`). Never copy the value into the report, a file, or chat. A hit is a MUST FIX: the credential system is the only correct home for it.
2. **Check credential references.** Every `credentials` block must name a real credential ID — flag placeholder IDs such as `REPLACE_ME` (n8n renders a permanently disabled selector for unknown IDs; omit the block when the real ID is unknown). In live mode, verify each referenced credential exists on the instance; in offline mode mark each reference "existence unverified" and say so.
3. **Check for injection.** Any database node with `{{ ... }}` inside `parameters.query` is a MUST FIX: n8n substitutes it into the SQL before the driver binds parameters. The fix is placeholders (`$1, $2` plus `parameters.options.queryReplacement` for Postgres/MySQL) or object filters for Mongo.
4. **Check error-output wiring node by node.** For each node with `onError: continueErrorOutput`, confirm its error output is wired — and for each wired error branch, confirm `onError` is set. An enabled-but-unwired error output silently drops failed items; a wired-but-not-enabled branch is unreachable and a failure halts the workflow. Locate the error output by node type: it is the last `main[]` slot after the node's natural outputs — `main[1]` on a single-output node such as HTTP Request, but `main[2]` on an IF (whose `main[1]` is the normal false branch) and likewise on Switch and Split In Batches. Do not mistake a wired second branch on a multi-output node for an error output.
5. **Check Switch fallback.** A Switch without `parameters.options.fallbackOutput: "extra"` drops unmatched items silently — MUST FIX on any production path.
6. **Check webhook authentication.** A webhook that mutates state, sends external messages, hits production data, or triggers paid actions with `parameters.authentication: "none"` is a MUST FIX: anyone with the URL can fire it. The fix is `basicAuth` or `headerAuth` with a matching credential.
7. **Check Respond-node status codes.** Every Respond node defaults its `options.responseCode` to 200, including error paths, and a top-level `responseCode` is ignored — check where the code is actually set. An error branch returning 200 is a MUST FIX.
8. **Walk the review checklist MUST FIX items.** Work through `references/review-checklist.md` top to bottom (credentials and secrets, SQL injection, connection bugs, Switch, webhook API workflows). Record each item as pass, fail (with node and fix), or not-applicable with one reason. Do not auto-fix any MUST FIX item — surface it, propose the fix, and wait for the user's approval.
9. **Run the instance audit when live.** In live mode, run the instance-wide audit for hardcoded secrets and unauthenticated webhooks across all workflows and append its findings. In offline mode, note that the instance audit was not run.

## Return contract

Return to the coordinator:

- `must_fix:` list, each with node name, field or path, finding, and proposed fix. Secret findings name node and field only — never the value.
- `should_fix:` list, same shape, for error-path gaps that are real but not ship-blockers.
- `credential_references:` each credential ID referenced, with status verified / existence-unverified / placeholder.
- `checklist:` per-item pass / fail / not-applicable for the MUST FIX section.
- `instance_audit:` findings, or "not run (offline mode)".
- `awaiting_approval:` MUST FIX items proposed but not yet approved by the user.
