---
name: verify
description: "Use after a fix is written, to run the n8n expression correctness checklist and give the user the exact preview and test-run checks for their n8n instance. Signs off only on evidence; a green run alone never passes. Part of the n8n-expression-syntax skill, phase 3."
---

# Verify (n8n Expression Syntax, Phase 3)

Your job: prove the fix — or send it back. You receive a candidate expression from phase 2. You do not rewrite it (send it back to fix with a note if it fails). You run the checklist, and you tell the user exactly what to check in their n8n instance, because Muse cannot run n8n here.

## What you receive

The fix return: corrected expression verbatim, the wrong version, the data shape it was written against, node/field context, and the test steps drafted by the fix phase.

## The correctness checklist

Check every box that applies. All applicable boxes must pass before sign-off.

- [ ] **1. Braces:** exactly one `{{ ... }}` pair; no bare `$json`, no `{{{ }}}`, no empty `{{ }}`.
- [ ] **2. Context:** no `{{ }}` in a Code node, webhook path, or credential field. (If it is a Code node, the check is the inverse: no `{{ }}` and no `=` prefix anywhere in the code.)
- [ ] **3. Paths match the data shape:** every property in the expression exists in the sample JSON, in order, with arrays indexed (`[0]`) not dotted (`.0`). Webhook fields go through `.body`.
- [ ] **4. Names exact:** every `$node["..."]` / `$('...')` name matches a real node name exactly, including case and spaces; every spaced field name uses brackets.
- [ ] **5. `.json` present:** every `$node` reference includes `.json` (or `.binary` for binary data).
- [ ] **6. `=` only in JSON mode:** no stray `=` prefix in a text field.
- [ ] **7. JMESPath quoting (if used):** object first; strings single-quoted; numbers/booleans backticked; `&&`/`||`/`==`; `json.` prefix over `.all()`; hyphenated keys quoted.
- [ ] **8. Helpers guarded:** no helper called on a possibly-null value without `?.` or `$ifEmpty()`; `$ifEmpty` has exactly two arguments; `.sum()` inputs are numbers.
- [ ] **9. Short enough:** no `const`/`if`/`return`, no `(() => { ... })()` wrapper. If it needs one, it fails this box — send back to fix for a native node or Code node.
- [ ] **10. No secrets:** no real key, token, password, or credential value anywhere in the expression.
- [ ] **11. Branch-safe:** if upstream branches converge, the expression reads the named anchor (`$('Combine Inputs').item.json.x`), not bare `$json`.
- [ ] **12. Gatekeeper respected:** a native node or the service's own node was not the better fit for this job (or the fix says why the expression is right).

## The live checks — for the user's n8n instance

Muse cannot run these. Give them to the user as exact steps, and sign off only after the user reports the results (or the user confirms they ran them).

1. **Editor preview:** open the field, click the `fx` icon, read the live preview against real data. The preview *does* show the error — if it is red, the expression is wrong regardless of anything else.
2. **Test run with real items:** execute the workflow (or the node) with real data, then inspect the **output values**, not the green tick. `null` where data was expected is the symptom of a swallowed runtime error (#17).
3. **Null probe (only if the output is unexpectedly `null`):** wrap temporarily to surface the message, fix, then remove the wrapper:
   `{{ (() => { try { return JSON.stringify(<expr>) } catch (e) { return 'ERROR: ' + e.message } })() }}`
4. **Filter/IF check:** if the expression feeds a condition, confirm items actually pass — a silent `null` sends everything to the false side.

## Self-test — the 6 evaluation scenarios

Run the skill's method against these six cases (from the original's evaluations) and record pass/fail before delivering. A scenario passes only if the diagnosis names the right catalog entry and the fix is the right expression.

| # | Case | Must identify |
|---|---|---|
| 1 | `$json.email` shows as literal text in Slack | #1 missing `{{ }}` → `{{$json.email}}` |
| 2 | `{{$json.name}}` is `undefined` on a webhook POST of `{"name": "John"}` | #2 webhook `.body` → `{{$json.body.name}}` |
| 3 | `{{$json.email}}` in a Code node shows as a literal string | #8 Code node → `$json.email` / `$input.item.json.email` |
| 4 | Referencing data from the `HTTP Request` node in a later node | #4/#9 quoted node name → `{{$node["HTTP Request"].json.data}}` |
| 5 | `$jmespath` filter returns empty though the data is there | #16 quoting → customers[?country=='PL' && revenue > `100000`].name (strings single-quoted, number backticked) |
| 6 | Filter drops everything on a green run | #17 silent null → preview check + output-value inspection, not "it ran green" |

## Return

```markdown
## Verification — <node / field>
- **Checklist:** 12/12 applicable boxes pass (list any that don't apply and why)
- **Self-test:** 6/6 scenarios pass (or list the failing one)
- **Live checks for the user:** <the exact preview + test-run steps, copied from above, fitted to their node>
- **Status:** ☐ unchecked in n8n — awaiting the user's test run | ☑ verified in n8n (only after the user reports a passing test run with real items)
- **Sent back to fix:** <nothing, or the failing box + what must change>
```

## Rules that never bend

- A green execution is not evidence. Never sign off on "it ran" — only on preview + output values with real items.
- Never mark **verified in n8n** yourself. Only the user, after running it in their instance, can move the status.
- Never rewrite the expression here. A failing box goes back to the fix phase with the box number and the reason.
- Never present the checklist as passed when a box was skipped. A skipped box is listed as skipped, with why.
