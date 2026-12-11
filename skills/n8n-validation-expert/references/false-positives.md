# False Positives Guide (n8n Validation Expert)

Condensed from the original `FALSE_POSITIVES.md` (czlonkowski/n8n-skills). The classic false positives were fixed at the source in n8n-mcp ≥ 2.63.0 — the validator no longer emits them, so there is nothing to recognize or suppress. What remains is either a documented exception (below), a best-practice advisory to weigh, or a blind spot validation cannot see.

## Known false positives (n8n-mcp 2.85.0, reported upstream)

Re-check after upgrading — when a fix ships, the linked issue closes.

| Validator says | Reality | What to do |
|---|---|---|
| ERROR "Incorrect error output configuration… appear to be error handlers but are in main[0]" | A name/type heuristic: fires when `main[0]` fans out and a target is Respond to Webhook, Send Email, or has error / fail / catch / exception in its name | Only when the message matches exactly **and** you inspected `connections` and confirmed the node sits on the success path by design: keep the wiring, say you are ignoring n8n-mcp#1111 and why, and do not run an auto-fix with default fix types (exclude `error-output-config`). Renaming the node clears the name-based variant. Every other `valid: false` error still gets fixed. |
| Warning "Possible missing $ prefix" | The check reads inside string literals, e.g. the JMESPath query `"[?json.country=='PL'].json.name"` over `.all()` items, where `json.` is required | Ignore it for words inside quotes. (#1115) |
| `validate_node` → "Code cannot be empty" (`jsCode`) on a Code node with `language: "pythonNative"` | The node validator does not recognize `pythonNative`, the only Python option in n8n 2.x | Validate the workflow instead of the node. (#1112) |
| Python "Return value must be a list of dicts" for a single-dict return in all-items mode | n8n accepts it and emits one item | Accept, or return a list of `{json}` items to silence it. (#1113) |

## Blind spots — validates clean, breaks at runtime

- **JavaScript errors inside `{{ }}`** (a TypeError on a missing path, `JSON.parse` on bad input, a thrown error) resolve to `null` and the execution stays green. A Filter or IF with such a condition drops every item.
- **`$jmespath` mistakes inside expressions**: a comparison that returns an empty list, a bare number where a boolean was meant, or `and` instead of `&&` (returns `null`). Only Code-node source is checked. (#1114)
- **Native-Python mistakes**: legacy `_input` / `_json` / `_node` / `_now`, `item.json.x` dot access, any import not on the instance allowlist, `class`, `type()` / `getattr()`, dunder access, `global` inside a function, a list returned in each-item mode. (#1113)

For all three the cure is the same: a real test execution, then look at the output **values** rather than the status alone.

## What the validator no longer flags (≥ 2.63.0)

- Template literals inside expressions (`` ={{ `https://api/${$json.id}` }} `` is valid).
- Optional chaining (`?.`) and string-keyed bracket access (`$json['some-prop']`).
- Omitted `operation` on multi-resource nodes (Gmail, Telegram, Slack, Google Drive, Discord, Notion, and others) — the genuine missing *required* field is still flagged.
- The Webhook → Respond-to-Webhook pattern (needs no `onError`; n8n auto-returns a 500 if a node fails first).
- IF / Filter / Switch v1 legacy shapes; `combinator` and `conditions.options` are optional; unary operators do not need `singleValue`.
- Fields named `test` / `null` / `undefined`, `this.helpers` usage, regex `$` anchors, bare-object returns in run-once-for-all-items mode.

One precise caveat: template literals only evaluate **inside `{{ }}`**. A bare backtick string written as a plain field value is literal text.

## Decision framework — should I fix this warning?

Ask in order, and record the answer at each step:

1. Is it a SECURITY warning? Yes → always fix.
2. Is this a production workflow? No → probably acceptable if documented.
3. Does it handle critical data? Yes → fix it.
4. Is there a known workaround? Yes → acceptable if documented. No → fix it.

## Common advisories — when acceptable vs when to fix

| Advisory | Acceptable | Fix |
|---|---|---|
| Missing error handling | Dev/test; non-critical notifications | Production handling important data |
| No retry logic | Idempotent ops; APIs with their own retry; manual triggers | Flaky external services; production automation |
| Rate-limit notes | Internal, low-volume, or server-side-limited APIs | Public, high-volume APIs |
| Unbounded query | Small known datasets; aggregations; dev/test | Production queries on large tables |
| Missing input validation | Internal-only triggers | Public webhooks |
| Hardcoded credentials | Never | Always — this is a security warning, not an advisory |

## Profile strategies

- **Progressive strictness:** build on `runtime`, review on `ai-friendly` before deploying, harden on `strict` for production-critical workflows.
- **Profile by workflow type:** dev and test workflows stay on `runtime`; customer-facing and scheduled production workflows get an `ai-friendly` review before every activation.

## Documentation template

When accepting a warning, record it in `~/workspace/n8n-validation/<slug>/accepted-advisories.md`:

```
Node: <node name>
Warning: <exact warning text>
Reason: <why it is acceptable here>
Reviewed: <date>
Reviewer: <name>
```

## Summary

- **Always fix:** security warnings, hardcoded credentials, injection risks, any error (`valid: false`) except the documented false-positive errors above.
- **Usually fix:** error handling, retry logic, input validation, and rate limiting on production paths.
- **Often acceptable:** the same advisories on dev, internal, low-volume, or small-dataset workflows — when documented.
- **Not a fix at all:** best-practice advisories under `ai-friendly` / `strict` that do not apply to the workflow; outdated-`typeVersion` suggestions when the version is older but supported.
