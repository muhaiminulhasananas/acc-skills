---
name: n8n-expression-syntax
description: "Write, fix and verify n8n expressions — {{ }} syntax, $json/$node/$workflow, dates, JMESPath and Code-node patterns — with a correctness checklist. Use when writing an n8n expression, using {{ }} syntax, accessing $json/$node variables, troubleshooting an expression error or an undefined/null field, mapping data between nodes, referencing webhook data, or deciding between an expression and a Code node. Do NOT use for building a whole n8n workflow from scratch or for running a workflow — this skill writes and checks expressions as text."
---

# n8n Expression Syntax (Muse)

Write correct n8n expressions, fix broken ones, and prove they work — one phase at a time, one dedicated agent per phase, with a correctness checklist at the end.

Built from the `n8n-expression-syntax` skill in czlonkowski/n8n-skills (read in full, 2026-11-16: SKILL.md, COMMON_MISTAKES.md, EXAMPLES.md, README.md, plus its 6 evaluation scenarios). That original is a flat knowledge dump; this version adds what it lacks: phased diagnosis → fix → verification, structured return schemas, a sign-off checklist, and honest limits about what Muse can and cannot run. Nothing is copied verbatim — every rule is rewritten in Muse-native form.

## Honest limits — read first

- **There is no n8n connector here.** Muse cannot open, run, or validate a workflow in the user's n8n instance, and cannot see the user's workflows, executions, or credentials.
- **What this skill does:** it writes and checks expressions as text, explains why a broken one fails, and tells the user exactly where to paste it and how to test it in n8n (expression-editor preview, then a test run with real items).
- **What it needs to run anything:** an n8n instance the user can open (self-hosted or n8n Cloud) with the workflow in question, plus real sample data. Until the user pastes the expression into n8n and runs it, every expression here is **unverified text, not a tested result** — say so plainly.
- **Never invent a workflow, node name, or data shape.** If the user has not given the actual JSON a node outputs, ask for it (or for a screenshot / pasted sample) before writing a path expression. A guessed path is the most common way this skill produces a wrong answer.
- **No secrets in expressions or examples.** Use placeholders (`YOUR_API_KEY`, `sk_live_...` never). `$env` values and credentials are never pasted into chat or into skill files. If `$env` returns errors, the instance probably has `N8N_BLOCK_ENV_ACCESS_IN_NODE` on — use the n8n credential system instead.

## When to use

- Writing an expression for a node field (`{{ ... }}`), a URL, a message, a JSON body, an IF/Filter condition.
- An expression shows as literal text, returns `undefined`/`null`, returns `[]`, or drops every item in a Filter/IF while the run stays green.
- Mapping data between nodes, referencing webhook data, or referencing another node by name.
- Choosing between a short expression, `$jmespath()`, a native node, and a Code node.
- Date math, string/array transforms, defaults and conditionals inside a field.

## When NOT to use

- Building a whole workflow from scratch (node choice, triggers, credentials) — that is workflow design, not expression syntax.
- Running or debugging a live execution end-to-end — Muse cannot reach the n8n instance; hand the user the exact check to run there.
- A Code node that needs real logic (loops, state, parsing) — write the Code-node JavaScript directly; expressions do not belong inside it.

## The core rules (the whole skill in seven lines)

1. **Wrap it:** dynamic content goes in `{{ ... }}` — one pair only, never `{{{ }}}`, never bare `$json.x`.
2. **Webhook data lives under `.body`:** `{{ $json.body.name }}`, never `{{ $json.name }}` on a Webhook node.
3. **Quote names with spaces:** `{{ $node["HTTP Request"].json.data }}`, `{{ $json['first name'] }}`. Node names are case-sensitive and must match exactly.
4. **No `{{ }}` in Code nodes:** there it is plain JavaScript — `$json.email`, `$input.item.json.email`.
5. **No `{{ }}` in webhook paths or credential fields:** static paths only; credentials come from the n8n credential system.
6. **A green run proves nothing:** at runtime most JavaScript errors inside `{{ }}` resolve silently to `null` and the node still reports success. Check the editor preview *and* the output values after a test run.
7. **JMESPath quoting is backwards from what you expect:** strings in single quotes (`country=='PL'`), numbers/booleans in backticks (`` revenue > `100000` ``), double quotes mean a *field name* — and the object comes first: `$jmespath($json, "query")`.

## Variables map

| Variable | What it is | Example |
|---|---|---|
| `$json` | Current node's output for the current item | `{{ $json.email }}` |
| `$node["Name"]` | Another node's output (all items) | `{{ $node["HTTP Request"].json.data }}` |
| `$('Name').item` | The paired item from another node — survives inserted nodes and branch merges; prefer over deep `$json.x` | `{{ $('Webhook').item.json.body.order_id }}` |
| `$input` | Code-node input API | `$input.item.json.email`, `$input.all()` |
| `$now` | Current time (Luxon DateTime) | `{{ $now.toFormat('yyyy-MM-dd') }}` |
| `$today` | Start of today (Luxon DateTime) | `{{ $today.plus({days: 7}) }}` |
| `$workflow` | Workflow metadata | `{{ $workflow.id }}`, `{{ $workflow.name }}` |
| `$execution` | Execution metadata | `{{ $execution.id }}` |
| `$vars` | Workflow-level variables | `{{ $vars.base_url }}` |
| `$env` | Environment variables — blocked on instances with `N8N_BLOCK_ENV_ACCESS_IN_NODE` | `{{ $env.API_KEY }}` (placeholder only; never a real value) |

Full helper table (string/array/date/number methods, `$ifEmpty`, `.pluck()`, `.sum()`, `.unique()`, `.chunk()`, `.compact()`, `.extractEmail()`, `.hash()`) lives in `references/helpers-cheatsheet.md`.

## The transform gatekeeper

Before adding a node — or writing any code — to transform data, walk this order and stop at the first that fits:

1. **The service's own node** does it in its own fields. HTTP Request only when no node covers the operation.
2. **A native node for the job:** Filter, IF / Switch, Summarize, Aggregate, Split Out, Merge, Compare Datasets, Remove Duplicates, Sort + Limit, Date & Time, XML / HTML / Extract From File, Crypto.
3. **A short expression** (`{{ ... }}`) inside that node's field — property access, method chains, a ternary, string building, Luxon date math, `$jmespath()` for querying nested JSON for one field.
4. **A Code node**, only for the closed list: loops or recursion no node expresses, state across runs, parsing no node handles, an allowlisted library, heavy all-items work (thousands of items), or one short Code node (~15 lines) replacing 4+ glue nodes. Give it a `Why Code:` note.

**A function body is code.** When the logic needs `const`, `if`, `return` or several statements — an `(() => { ... })()` wrapped in `{{ }}` — it has outgrown an expression. Split it into a native node plus short expressions, or move it into a Code node. A long expression is harder to read than either, and a runtime error inside it resolves silently to `null`.

## `$jmespath()` — query nested JSON in one expression

```
{{ $jmespath($json, "customers[?country=='PL' && revenue > `100000`].name") }}  →  ["Acme"]
```

| Write | Not | What the wrong form does |
|---|---|---|
| `$jmespath(object, "query")`, object first | `$jmespath("query", object)` | throws `expected two arguments (Object, string)` |
| strings in single quotes: `country=='PL'` | `country=="PL"` | double quotes mean a **field name** → returns `[]`, no error |
| numbers/booleans in backticks: `` revenue > `100000` `` | `revenue > 100000` | parse error → whole expression becomes `null` |
| `&&` `\|\|` `!` `==` | `and` `or` `=` | parse error → `null` |
| hyphenated keys quoted: `'customers[*].contact."first-name"'` | `contact.first-name` | parse error → `null` |
| over items, keep the wrapper: `$jmespath($('Node').all(), "[?json.country=='PL'].json.name")` | `"[?country=='PL'].name"` on `.all()` | items are `{json: …}` wrappers → `[]` |

Results: missing path or index → `null`; filter with no match → `[]`; `sum()` over an empty projection → `0`. First argument must be an object or array — a string or `undefined` throws. It returns a value, not items: use it where the result feeds one field (message text, HTTP body, IF/Filter condition). When downstream needs one item per match, narrow with `$jmespath` in Edit Fields and follow with a single Split Out on that field. Available in expressions and JavaScript Code nodes, not in native Python Code nodes.

## Branch convergence — anchor with a NoOp

After IF/Switch/Merge, `$json` becomes "whichever branch fired last" — non-deterministic, and a silent source of wrong data. Insert a **NoOp** node at the convergence, name it descriptively (`Combine Inputs`), and have downstream nodes reference it by name: `{{ $('Combine Inputs').item.json.x }}`. If the branches produce *different* shapes, use a Set/Edit Fields node instead to normalise both into one shape.

## The Set-node antipattern

A Set / Edit Fields node whose only job is to copy or rename fields so the **next** node can read them is dead weight — inline its expressions at the consumer (`{{ $('Webhook').item.json.body.customer_id }}`). Keep Edit Fields when it creates a constant, builds an error/return item or a payload several nodes share, is read by 2+ consumers, is a sub-workflow's final Return node (whitelisting the output shape), or renames/whitelists fields visibly in one place.

## Phases — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Diagnose | `skills/diagnose/SKILL.md` | Take the broken expression + the real data shape, classify the failure against the 17-mistake catalog, return a diagnosis |
| 2. Fix | `skills/fix/SKILL.md` | Write the corrected expression (or the Code-node equivalent), apply the gatekeeper, return wrong → correct with a why |
| 3. Verify | `skills/verify/SKILL.md` | Run the correctness checklist against the fix, give the user the exact preview + test-run checks for their n8n instance, sign off or send back |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases run in order; a phase's "success" report is never evidence on its own — verify the files and the expression text on disk before the next phase starts. Single quick question (one expression, data shape already given) may run diagnose + fix in one pass, but verify is never skipped.

## Budgets and stop conditions

- **Diagnose:** at most 2 rounds of asking for the real data shape. If the user cannot provide it, write the fix against a clearly labelled *assumed* shape and say which lines change if the shape differs. Never guess silently.
- **Fix:** at most 2 candidate expressions per field. If neither fits in one short expression, escalate to a native node or a Code node per the gatekeeper — do not grow the expression into a function body.
- **Verify:** the checklist in `skills/verify/SKILL.md` is the gate. An expression that passes the checklist without a live n8n test is labelled **unchecked in n8n**, never "working".

## Return schema (every fix)

```markdown
## Expression fix — <field / node>
- **Context:** <node, field, what the expression should produce>
- **Data shape used:** <pasted sample JSON, or "assumed: ..." with the assumption stated>
- **Wrong:** `<broken expression>` — <one-line cause, catalog #>
- **Correct:** `<fixed expression>`
- **Why:** <the rule, in one sentence>
- **If this is a Code node instead:** <plain-JS equivalent, or "n/a">
- **To test in n8n:** <preview check + test-run check, exact steps>
- **Status:** ☐ unchecked in n8n | ☑ verified in n8n (only after the user confirms the test run)
```

## Worked examples

Ten real examples (webhook → Slack, HTTP → database, multi-node order flow, dates, arrays, conditionals, strings, spaced field names, Code node, env vars) live in `references/examples.md`, re-grounded where useful in the user's world — a ShopExample order webhook, a Stripe payment lookup, a customer message. The full 17-mistake catalog lives in `references/mistake-catalog.md`.

## Rules that never bend

- Never claim an expression works until it has been tested in n8n with real items. A green run alone is not proof — runtime errors become `null` silently.
- Never paste a real secret, API key, credential, or token into an expression, an example, or a file. Placeholders only.
- Never invent node names, field names, or data shapes. Ask for the real sample, or label the assumption.
- Never use `{{ }}` inside a Code node, a webhook path, or a credential field.
- Never grow an expression into a function body — split it or move it to a Code node.
- A fix with no data shape behind it is a guess: label it as one.
- Estimates and version claims are labelled with their source (e.g. "per the original, verified on n8n 2.38") — never restated as Muse's own measurement.
```

## Tool map (Muse)

- `subagent.spawn` — one agent per phase, in order; diagnose → fix → verify.
- `muse.read` / `muse.exec` — read the user's pasted workflow JSON or sample data from a file; never execute anything against a live n8n instance (there is no connector for it).
- `browser.search` / `browser.open` — only to check a current n8n-docs fact (helper name, version behaviour) when the skill text does not settle it; copy URLs verbatim, never guess them.
- Artifact tools — write the fixed expressions + checklist as a document when the user asked for a file.
