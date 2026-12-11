# Mistake Catalog — n8n Expression Syntax

All 17 mistakes from the GitHub original's `COMMON_MISTAKES.md`, rewritten in condensed form. Each entry: wrong → correct → why → how to identify. The diagnose phase walks this catalog in symptom order; the fix phase applies the correction.

## 1. Missing curly braces

- **Wrong:** `$json.email`
- **Correct:** `{{$json.email}}`
- **Why:** without `{{ }}`, n8n treats the text as a literal string.
- **Identify:** the field shows the exact text `$json.email` instead of a value.

## 2. Webhook body access

- **Wrong:** `{{$json.name}}`, `{{$json.email}}`
- **Correct:** `{{$json.body.name}}`, `{{$json.body.email}}`
- **Why:** the Webhook node wraps incoming data under `.body`; the root holds `headers`, `params`, `query`, `body`.
- **Identify:** `undefined` for fields that were definitely sent.

## 3. Spaces in field names

- **Wrong:** `{{$json.first name}}`
- **Correct:** `{{$json['first name']}}`, `{{$json['user data'].email}}`
- **Why:** spaces break dot notation.
- **Identify:** unexpected-token error, or `undefined` when the field exists.

## 4. Spaces in node names

- **Wrong:** `{{$node.HTTP Request.json.data}}`
- **Correct:** `{{$node["HTTP Request"].json.data}}`
- **Why:** a node name with spaces is not a valid bare property name.
- **Identify:** "Cannot read property 'Request' of undefined".

## 5. Incorrect node reference case

- **Wrong:** `{{$node["http request"].json.data}}`
- **Correct:** `{{$node["HTTP Request"].json.data}}` — exact match.
- **Why:** node names are case-sensitive.
- **Identify:** `undefined` even though the node exists and has data.

## 6. Double wrapping

- **Wrong:** `{{{$json.field}}}`
- **Correct:** `{{$json.field}}`
- **Why:** only one pair of braces is evaluated; the extra pair is literal.
- **Identify:** output shows `{{value}}` instead of `value`.

## 7. Array access with dots

- **Wrong:** `{{$json.items.0.name}}`
- **Correct:** `{{$json.items[0].name}}`
- **Why:** array indices need brackets; a number after a dot is invalid JavaScript.
- **Identify:** syntax error or "Cannot read property '0' of undefined".

## 8. Using expressions in Code nodes

- **Wrong (in a Code node):** `const email = '{{$json.email}}';`
- **Correct (in a Code node):** `const email = $json.email;` or `$input.item.json.email`
- **Why:** Code nodes have direct JavaScript access; `{{ }}` is for expression fields in other nodes.
- **Identify:** the literal string `{{$json.email}}` appears in the Code node output.

## 9. Missing quotes in `$node` reference

- **Wrong:** `{{$node[HTTP Request].json.data}}`
- **Correct:** `{{$node["HTTP Request"].json.data}}`
- **Why:** node names must be quoted strings inside brackets.
- **Identify:** "Unexpected identifier" syntax error.

## 10. Incorrect property path

- **Wrong:** `{{$json.data.items.name}}` (items is an array), `{{$json.user.email}}` (the field is `userData`)
- **Correct:** `{{$json.data.items[0].name}}`, `{{$json.userData.email}}`
- **Why:** arrays need an index; property names must be exact.
- **Identify:** check the real data structure in the expression-editor preview.

## 11. Using `=` prefix outside JSON

- **Wrong (in a text field):** `Email: ={{$json.email}}`
- **Correct (in a text field):** `Email: {{$json.email}}`
- **Why:** `=` is only needed in JSON mode or when the whole field value is the expression (`"email": "={{$json.body.email}}"`). Elsewhere it is literal text.
- **Identify:** output shows `=john@example.com`.

## 12. Expressions in webhook path

- **Wrong:** path `{{$json.user_id}}/webhook`
- **Correct:** static path `user-webhook`, or dynamic URL parameters (`user-webhook/:userId`)
- **Why:** webhook paths must be static.
- **Identify:** path never changes, or a validation warning.

## 13. Forgetting `.json` in `$node` reference

- **Wrong:** `{{$node["HTTP Request"].data}}`, `{{$node["Webhook"].body.email}}`
- **Correct:** `{{$node["HTTP Request"].json.data}}`, `{{$node["Webhook"].json.body.email}}`
- **Why:** node data is always under `.json` (or `.binary` for binary data).
- **Identify:** `undefined` when the node is known to have data.

## 14. Template literals / concatenation outside `{{ }}`

- **Wrong (as the whole field, no braces):** `` `Hello ${$json.name}!` `` or `"Hello " + $json.name + "!"`
- **Correct:** `Hello {{$json.name}}!`, or `{{ `Hello ${$json.name}!` }}`, or `{{ "Hello " + $json.name + "!" }}`
- **Why:** n8n only evaluates what is inside `{{ }}`; everything else is literal text. Inside an expression, template literals, optional chaining (`$json.user?.email`) and string-keyed bracket access are all valid.
- **Identify:** literal backticks or `+` symbols in the output.

## 15. Empty expression brackets

- **Wrong:** `{{}}`, `{{ }}`
- **Correct:** `{{$json.field}}`
- **Why:** empty brackets have nothing to evaluate.
- **Identify:** literal `{{ }}` in the output.

## 16. JMESPath string in double quotes

- **Wrong:** `{{ $jmespath($json, 'customers[?country=="PL"].name') }}` → `[]`
- **Correct:** `{{ $jmespath($json, "customers[?country=='PL'].name") }}` → `["Acme", "Bar"]`; numbers in backticks — revenue > `100000` with backticks around the number.
- **Why:** in JMESPath, `"PL"` is a quoted **field name**, not a string; strings use single quotes, numbers/booleans use backticks. A bare number or `and`/`=` instead of `&&`/`==` is a parse error and the whole expression becomes `null` (#17).
- **Same trap over items:** `$jmespath($('Node').all(), "[?country=='PL']")` returns `[]` — items are `{json: …}` wrappers, so write `[?json.country=='PL'].json.name` or map first.
- **Identify:** `[]` or `null` from a query whose data is visible in the input panel.

## 17. Runtime error hidden as `null`

- **Wrong assumption:** "It ran green, so the expression works."
- **Why:** per the original, verified on n8n 2.38 with the default expression runtime — at runtime n8n swallows JavaScript errors inside `{{ }}` other than its own `ExpressionError`s. `$json.missing.field`, `JSON.parse` on bad input, a thrown `Error`, and JMESPath syntax errors all resolved to `null` instead of failing the node. The editor preview shows the error; the execution doesn't. Other versions or engines may fail the node instead.
- **Fix / check:** wrap temporarily to see the message, fix the path, then remove the wrapper:
  `{{ (() => { try { return JSON.stringify($json.payload.items.map(i => i.id)) } catch (e) { return 'ERROR: ' + e.message } })() }}`
  Always inspect output values after a test run, and guard optional paths with `?.` / `??`.
- **Identify:** unexpected `null`s in output; a Filter/IF sending everything to the false side.

## Quick reference

| Error | Symptom | Fix |
|---|---|---|
| No `{{ }}` | Literal text | Add `{{ }}` |
| Webhook data | Undefined | Add `.body` |
| Space in field | Syntax error | Use `['field name']` |
| Space in node | Undefined | Use `["Node Name"]` |
| Wrong case | Undefined | Match exact case |
| Double `{{ }}` | Literal braces | Remove extra `{{ }}` |
| `.0` array | Syntax error | Use `[0]` |
| `{{ }}` in Code | Literal string | Remove `{{ }}` |
| No quotes in `$node` | Syntax error | Add quotes |
| Wrong path | Undefined | Check data structure |
| `=` in text | Literal `=` | Remove `=` prefix |
| Dynamic path | Doesn't work | Use static path |
| Missing `.json` | Undefined | Add `.json` |
| Template / `+` outside `{{ }}` | Literal text | Wrap in `{{ }}` (both work inside) |
| Empty `{{ }}` | Literal braces | Add expression |
| JMESPath `"PL"` in a filter | `[]`, no error | `'PL'` for strings, `` `100` `` for numbers |
| JMESPath over `.all()` without `json.` | `[]` | `[?json.field=='x'].json.name` |
| Any JS error inside `{{ }}` at runtime | `null`, node still succeeds | Check preview + output values; try/catch wrapper |

## Debugging process

1. **Braces:** wrapped in `{{ }}`?
2. **Data source:** webhook data? Add `.body`.
3. **Spaces:** field or node name has spaces? Use brackets.
4. **Case:** does the node name match exactly?
5. **Path:** is the property path correct? Check the editor preview.
6. **Context:** is it a Code node? Remove `{{ }}`.
7. **Null at runtime:** preview shows the real error — fix the path, don't trust the green run.
