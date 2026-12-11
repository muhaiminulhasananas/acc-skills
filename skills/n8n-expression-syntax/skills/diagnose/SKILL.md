---
name: diagnose
description: "Use when an n8n expression is broken or misbehaving — literal text, undefined, null, empty array, or a Filter/IF dropping every item — and the cause must be identified before any fix is written. Classifies the failure against the 17-mistake catalog using the user's real data shape. Part of the n8n-expression-syntax skill, phase 1."
---

# Diagnose (n8n Expression Syntax, Phase 1)

Your job: find out *why* the expression fails. You write no fix. You return a diagnosis the fix phase works from.

## What you receive

The broken expression (verbatim), the node and field it sits in, the symptom (literal text / `undefined` / `null` / `[]` / everything dropped / error message), and — ideally — the real sample JSON the upstream node outputs. If any of those are missing, ask for them once, in one message, then proceed with what you have.

## Steps

### 1. Get the real data shape (at most 2 rounds of asking)

- Ask for the upstream node's output JSON (pasted, or a screenshot described field by field). The expression-editor preview is the other acceptable source.
- If the user cannot provide it, proceed with a clearly labelled **assumed shape** and record exactly which lines of the diagnosis change if the shape differs. Never guess silently.
- Also ask for the n8n version (Cloud or self-hosted, version number) when the symptom is `null` on a green run — the silent-null behaviour (#17) is version/engine-dependent, so the version decides whether "swallowed at runtime" or "fails the node" is the right expectation.
- If the task is a webhook, assume nothing about the shape: webhook output is `{headers, params, query, body}` and user data is under `.body` until proven otherwise.

### 2. Classify the symptom first

| Symptom | First suspects (catalog #) |
|---|---|
| Literal text in output (`$json.email` printed as-is) | #1 missing `{{ }}`, #15 empty `{{ }}`, #11 stray `=` in a text field, #14 template/`+` outside `{{ }}` |
| `undefined` | #2 webhook `.body`, #5 wrong node-name case, #10 wrong path, #13 missing `.json` in `$node` |
| Syntax error / red in the editor preview | #3 space in field name, #4/#9 node-name quoting, #7 `.0` array access, #6 double `{{ }}` |
| `[]` with data visibly present | #16 JMESPath quoting (double-quoted string, bare number, missing `json.` over `.all()`) |
| `null` / empty, node still succeeds, Filter drops everything | #17 silent runtime null — a JS error swallowed at runtime; check the preview, it shows the real error |
| Literal `{{$json.email}}` inside a Code node | #8 expressions do not belong in Code nodes |
| Path never changes / validation warning | #12 expression in a webhook path |

### 3. Walk the catalog in order

Read `references/mistake-catalog.md` (all 17 entries: wrong / correct / why / how to identify). Test the broken expression against each entry that matches the symptom. Stop at the first entry that explains *all* of the symptom — do not collect three possible causes when one fits. If two entries both fit (e.g. #2 and #10), say so and rank them.

### 4. Check the context, not just the text

- **Code node?** If the expression sits in a Code node, the diagnosis is #8 regardless of what else is wrong — the whole `{{ }}` must go.
- **Webhook path or credential field?** #12 / credential rule — no expression belongs there at all.
- **Branching upstream?** If the expression reads `$json` after an IF/Switch/Merge, flag the convergence problem even if the syntax is right: `$json` is whichever branch fired last. The fix will need a named NoOp anchor (`$('Combine Inputs').item.json.x`).
- **Set-node-only remap upstream?** Note it for the fix phase (inline at the consumer), but it is not the cause of a broken expression.

### 5. Return the diagnosis

```markdown
## Diagnosis — <node / field>
- **Expression (verbatim):** `<...>`
- **Symptom:** <what the user sees>
- **Data shape used:** <pasted sample, or "assumed: ..." with the assumption>
- **Cause:** catalog #<n> — <name> — <one-sentence why>
- **Evidence:** <the exact mismatch: e.g. "field `name` exists only under `body`, expression reads `$json.name`">
- **Also ruled out:** <1–2 near-miss catalog entries and why they don't fit, or "none">
- **Fix direction:** <what the fix phase must change, in one line — e.g. "add `.body`, keep the rest">
- **Needs from the user:** <nothing, or the exact missing sample>
```

## Rules that never bend

- No fix in this phase — not even a "try this" in passing. A premature fix skips the classification and hides a second bug.
- Never diagnose from the expression text alone when the data shape is available. The shape is the evidence; the expression is the suspect.
- Never claim a cause you cannot point to in the sample data or the catalog. "Probably #2" without the sample is a guess — label it as one.
- A green execution does not rule out #17. If the output is `null` and the node succeeded, #17 stays on the table until the editor preview is checked.
