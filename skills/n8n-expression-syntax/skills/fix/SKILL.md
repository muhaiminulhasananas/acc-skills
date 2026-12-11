---
name: fix
description: "Use after a diagnosis exists, to write the corrected n8n expression — or the Code-node equivalent — applying the transform gatekeeper, JMESPath quoting rules, helper functions and Luxon dates. Returns wrong → correct with a why, per the n8n-expression-syntax skill, phase 2."
---

# Fix (n8n Expression Syntax, Phase 2)

Your job: write the corrected expression. You receive a diagnosis from phase 1 (catalog number, evidence, data shape). You do not re-diagnose, and you do not verify — the verify phase does that.

## What you receive

The diagnosis return: broken expression verbatim, cause (catalog #), data shape (real or labelled assumed), node/field context, and any branch-convergence or Set-node notes.

## Steps

### 1. Apply the transform gatekeeper first

Before writing any expression, check the order and stop at the first that fits:

1. The service's own node does it in its own fields.
2. A native node for the job (Filter, IF/Switch, Summarize, Aggregate, Split Out, Merge, Sort + Limit, Date & Time, Crypto).
3. A short expression in the field that needs it.
4. A Code node, only for the closed list (loops/recursion no node expresses, state across runs, parsing no node handles, an allowlisted library, heavy all-items work, or one short Code node replacing 4+ glue nodes — with a `Why Code:` note).

If the right answer is step 1, 2 or 4, say so and write *that* instead of an expression. Do not force an expression where a node belongs.

### 2. Write the fix — one field, one expression

- Keep it short: property access, method chains (`.map().filter().join()`), a ternary, string building, Luxon date math, one `$jmespath()` call. No `const`, `if`, `return`, no `(() => { ... })()` wrapper — that is code, and it goes in a Code node.
- Apply the diagnosed fix and nothing else. Do not "improve" unrelated parts of the expression in the same edit; a second change hides whether the first one worked.
- At most **2 candidate expressions** per field. If neither fits in one short expression, escalate per the gatekeeper.
- Quote discipline: node names with spaces in double quotes (`$node["HTTP Request"]`), field names with spaces in brackets (`$json['first name']`), node names matched exactly, case included.
- Webhook data: always `.body`. Cross-node reads after a branch: prefer `$('Node Name').item.json.x` over deep `$json.x`; after a convergence, reference the named NoOp anchor.
- The `=` prefix belongs only in JSON mode / when the whole field value is the expression (`"email": "={{ $json.body.email }}"`). In a text field it prints literally — leave it out.

### 3. JMESPath — apply the quoting rules, don't improvise

- Object first: `$jmespath($json, "query")`.
- Strings in single quotes, numbers/booleans in backticks, `&&` `||` `!` `==` (never `and`/`or`/`=`).
- Hyphenated keys quoted inside the query string.
- Over `.all()`: keep the `json.` prefix (`[?json.country=='PL'].json.name`) or map first (`$input.all().map(i => i.json)`).
- Remember it returns a value, not items — fine for one field, wrong when downstream needs one item per match (then Edit Fields + Split Out).

### 4. Dates and helpers — use the cheatsheet, don't guess

- Dates: Luxon on `$now` / `$today` / `.toDateTime()` — `.toFormat('yyyy-MM-dd')`, `.plus({days: 7})`, `.diffTo()`. Note the sign: `.diffTo()` is receiver minus argument; `.diffToNow('days')` is **negative** for past dates. Helpers exist only in expressions, not in Code nodes — inside Code use plain JavaScript (`toFormat()` instead of `format()`).
- Helpers: `$ifEmpty(x, 'default')` (exactly two arguments), `.pluck()`, `.sum()` (throws on non-numbers — map with `Number` first), `.unique()`, `.chunk()`, `.compact()`, `.extractEmail()` / `.extractDomain()`, `.hash()`. Guard a helper on a possibly-missing value with `?.` or `$ifEmpty()` — a helper called on `null`/`undefined` throws and fails the node.
- Full table: `references/helpers-cheatsheet.md`.

### 5. If it is a Code node, translate — don't patch

- Strip all `{{ }}` and `=` prefixes. Direct access: `$json.email`, `$input.item.json.email`, `$input.all()`.
- Return items in n8n format: `return [{ json: { ... } }]`.
- Keep the Code node short (~15 lines) or split it. Add the `Why Code:` note when the gatekeeper required it.

### 6. Return the fix

Use the main skill's return schema: context, data shape used, **Wrong** (verbatim, catalog #), **Correct** (verbatim, ready to paste), **Why** (one sentence), Code-node equivalent or "n/a", test steps for the user, and status **unchecked in n8n**. Never mark it verified — that is the verify phase's job, after a live test.

## Rules that never bend

- Never write a fix without the diagnosis and the data shape in front of you. A fix written from the expression text alone is a guess.
- Never put a real secret, key, or credential value in an expression or an example. Placeholders only.
- Never grow an expression into a function body. Never nest `{{ }}`.
- Never claim the fix works. It is a candidate until the verify phase (and the user's test run) says otherwise.
