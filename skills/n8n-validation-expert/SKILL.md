---
name: n8n-validation-expert
description: "Use when the user asks to validate an n8n workflow before activation, fix an n8n validation error or warning, check node configuration, check credentials and error paths, decide whether a warning is a false positive, run a test execution, or review an existing workflow for silent bugs. Triggers on 'validate this workflow', 'n8n validation error', 'false positive', 'is this warning safe to ignore', 'check before activating', and 'review my workflow'. Do NOT use to build a new n8n workflow from scratch, to write n8n expressions or Code nodes, or to connect any account — those belong to the workflow-building, expression, and code skills. There is no n8n connector in Muse, so this skill works on workflow JSON the user pastes or uploads, or through the user's own n8n instance REST API when they supply the URL and API key for that run."
---

# n8n Validation Expert (Muse)

Validate an n8n workflow before activation — node by node, credential by credential, error path by error path — and prove it with a test run, not with a guess.

This is a Muse-native rebuild of the `n8n-validation-expert` skill in czlonkowski/n8n-skills (read in full 2026-11-16: SKILL.md, ERROR_CATALOG.md, FALSE_POSITIVES.md, REVIEW_CHECKLIST.md, README.md). The original assumes Claude Code with the n8n MCP server (`validate_node`, `validate_workflow`, `n8n_autofix_workflow`, `n8n_test_workflow`, `n8n_get_workflow`). Muse has none of those tools and no n8n connector, so this version re-grounds every check in what Muse can actually do: read workflow JSON, check it against node schemas and the error catalog, call the user's n8n REST API only when they supply the instance URL and API key for that run, and verify with a real test execution. It keeps the original's method — severity levels, cumulative profiles, the iterative loop, the false-positive tables, the severity-tiered review checklist — and adds what the original lacks: an intake gate that refuses to validate from memory, a fixed loop budget with stop conditions, a credential scan that never prints a secret, a test-run gate before activation, and a written activation verdict.

## What this skill needs to run

| Mode | Needs | What it can check |
|---|---|---|
| Offline (default) | The workflow JSON — pasted in chat or uploaded as a file | Node config, connections, expressions, credentials-as-referenced, error paths, review checklist |
| Live | Offline input **plus** the n8n instance URL and an API key the user supplies for this run | Everything offline does, plus live node schemas, credential existence, and a real test execution |

If the user has neither the JSON nor an instance to point at, stop and ask for one of them. Never validate a workflow from a description — a description has no node IDs, no connections, and no parameters to check. Never ask for, store, or print an API key or password. The key is used once, in the single `curl` call that needs it, and never written to a file, a log, or the report.

## When to use

- The user asks to validate an n8n workflow before activating it.
- A validation run returned errors or warnings and the user wants them interpreted and fixed.
- The user asks whether a warning is a false positive or safe to ignore.
- The user asks to check credentials, error handling, or error-path coverage.
- The user asks to review an existing workflow for silent bugs (valid but broken).
- The user asks for a test run and a safe-activation checklist.

## When NOT to use

- Building a new workflow from scratch — validate what exists; do not design it here.
- Writing n8n expressions or Code-node JavaScript/Python — hand the `invalid_expression` fix to the expression or code skill and come back.
- Connecting an n8n account, storing a credential, or logging in as the user — this skill never connects anything itself.
- A live price, stock, or account-state check — check the live source directly.

## The validation loop (the original's core, kept)

Validation is iterative, not one-shot. Expect 2–3 validate → fix cycles per workflow. Each cycle: run the checks, read every finding, fix the MUST FIX items first, re-run. The loop budget is fixed (see "Budgets and stop conditions") — a loop that never converges is a signal to switch strategy, not to keep patching.

## Severity levels

| Level | Meaning | Action |
|---|---|---|
| Error | Blocks activation. `valid: false`. | Must fix before activation. No exceptions except the documented false-positive errors in `references/false-positives.md`. |
| Warning | Does not block, may indicate a real issue. | Triage per case with the decision framework. Security and deprecation warnings are always real. |
| Suggestion | Optional improvement. | Note it; fix only if it costs nothing. |

### Error types (most frequent first)

- `missing_required` — a required field is not provided (about 45% of errors). Find the required fields and add the missing one.
- `invalid_value` — a value does not match the allowed options; enums are case-sensitive.
- `type_mismatch` — wrong data type, e.g. string `"100"` where a number `100` is expected.
- `invalid_expression` — expression syntax error: missing `=` prefix, bad node reference, bad property access.
- `invalid_reference` — a referenced node does not exist (renamed, deleted, misspelled).
- `operator_structure` — IF/Filter/Switch condition shape. n8n normalizes this on save (n8n-mcp ≥ 2.63.0); do not hand-fix it. Still a real error only for a v1-shaped `conditions` object on a v2 node, an empty filter, or legacy v1 operator names (e.g. `smaller`) inside a v2 structure.

Full worked examples (broken config → fix) for every type are in `references/error-catalog.md`.

## Validation profiles (cumulative — each adds to the one below)

| Profile | Surfaces | Use when |
|---|---|---|
| `minimal` | Hard errors only; skips enum checks and all advisories | Quick structural check while wiring a workflow together |
| `runtime` (default) | Errors plus security and deprecation warnings; no best-practice advisories | Everyday validation and pre-deployment |
| `ai-friendly` | Everything `runtime` does, plus best-practice advisories | Pre-deploy review when the user wants the advice too |
| `strict` | Everything `ai-friendly` does, plus leftover-property checks | Hardening a production-critical workflow |

`ai-friendly` is stricter than `runtime`, not looser. Never use `strict` during development — it is too noisy there. The profile is a property of the check run, not of the workflow; record which profile each verdict used.

## Budgets and stop conditions

- Max 3 validate → fix cycles per workflow per run. After the third cycle still shows errors, stop patching and switch to progressive validation: strip the workflow to a minimal valid config, re-add nodes one at a time, validating after each addition.
- Max 2 attempts to fetch live node schemas for one node type; on the second failure, validate from the catalog and mark the finding "schema unverified".
- Never run a test execution with side effects (sending messages, writing rows, charging, calling a paid API) without the user's explicit approval for that run.
- Never activate a workflow with an unresolved error, an unreviewed MUST FIX review item, or a skipped test run. If any of those holds, the verdict is NO-GO and the report says so plainly.

## Phases — one subagent per phase

Dispatch one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases run in order; phase 1 gates everything — without workflow JSON there is nothing to validate. A subagent's "success" report is never evidence on its own — verify the files and findings on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Intake | `skills/intake/SKILL.md` | Get the workflow JSON (paste, file, or live API), pick the profile, record dev vs production context, refuse to validate from memory |
| 2. Node check | `skills/node-check/SKILL.md` | Per-node config checks, connection and expression checks, error triage by type, fix loop within budget |
| 3. Credential and error-path check | `skills/credential-error-path/SKILL.md` | Secret scan (never prints a secret), credential references, error-output wiring, Switch fallback, webhook auth, review-checklist MUST FIX items |
| 4. False-positive triage | `skills/false-positive-triage/SKILL.md` | Separate real warnings from known false positives and blind spots, apply the decision framework, log accepted advisories |
| 5. Test run and activation | `skills/test-run-activation/SKILL.md` | Test execution with safe data, inspect output values rather than trusting a green status, safe-activation checklist, GO / NO-GO verdict |

## Tool map (Muse)

- `subagent.spawn` — one agent per phase, in order; phase 2's fix loop stays inside its own agent.
- `muse.read` / `muse.exec` — read the workflow JSON file; run `curl` against the user's n8n REST API only with a per-run URL and key they supplied, never storing either.
- `browser.search` / `browser.open` — fetch the current node documentation or n8n changelog when a node type or error is unfamiliar; copy URLs verbatim from tool results.
- `muse.memory_search` — check whether this workflow was validated before and what was accepted then; accepted advisories carry over only if the workflow has not changed since.
- Artifact tools — write the validation report as a document when the user asked for a file.

## Rules that never bend

- Never validate from a description. No JSON, no validation — ask for the file or the instance.
- Never claim a workflow is valid without running the checks on the actual JSON. A green status is not a check.
- Never print, store, or ask to be given a password, API key, token, or secret in chat. Findings name the node and the field; the secret value never appears.
- Never activate, or tell the user to activate, a workflow with an unresolved error or an untested path. The verdict is GO only when errors are zero, MUST FIX items are zero, and a test run passed on inspected output values.
- Never auto-fix a MUST FIX security or connection finding without the user's approval — the blast radius is theirs, not yours.
- A test run that returns green but whose output values were not inspected proves nothing. Inspect the values.
- Report in the user's language. For study and exam work, deliver in Bengali.

## Worked example

**Input.** the user pastes a workflow JSON for a ShopExample order-notification flow (Webhook → IF → Slack) and asks: "validate before I activate it."

**Run.** Intake records profile `runtime`, production context (it sends customer-facing Slack messages). Node check finds `missing_required` on the Slack node (`text` absent) and an `invalid_reference` (the IF references a renamed node `Fetch order`). Credential check finds the webhook uses `authentication: none` on a workflow that sends external messages — MUST FIX. False-positive triage finds one `best_practice` warning about missing retry logic on the Slack node; production + external API, so the framework says fix it. Test run waits until the fixes land, then runs with a sample order, inspects the Slack payload values, and the activation checklist returns GO.

**Output.** A report grouped MUST FIX / SHOULD FIX / accepted advisories, each finding naming node, field, error type, and fix — plus the GO verdict and the profile used.

**Example 2 — a false positive, left alone.** Validation returns one error: "Incorrect error output configuration. Nodes `Send order email` appear to be error handlers but are in main[0]". False-positive triage inspects `connections` and confirms `Send order email` sits on the success path by design, next to a `Save order` node — the message matches the documented #1111 case exactly. The wiring stays, the report says the #1111 error is being ignored and why, and no auto-fix is run against it. Every other finding in the run is still fixed.

## What makes this better than the original

The original is a Claude Code skill that assumes the n8n MCP server is present and calls its tools directly. This version works where Muse actually runs: offline on pasted JSON, or live through the user's own n8n REST API with a per-run key. It adds an intake gate, fixed loop budgets with a progressive-validation salvage path, a credential scan that never exposes a secret, a test-run gate that inspects output values instead of trusting green status, and a written GO / NO-GO verdict — none of which the original states as enforceable rules.
