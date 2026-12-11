---
name: sql-queries-writing
description: "Phase 3 of sql-queries — write the SQL from the intent record and the dialect mapping, covering CTE structure, join and filter placement, aggregation rules, per-dialect function spellings, and performance rules. Use when the intent and dialect mapping are in hand and the query itself must be written, rewritten, or translated."
---

# Writing (SQL Queries, Phase 3)

Write the query the intent record describes, in the dialect the mapping prescribes, in a shape a reader can follow. Read `references/dialect-reference.md` before writing — do not spell a function from memory when the reference lists it.

## Inputs

- The intent record from the intake phase.
- The dialect decision and mapping table from the dialect-selection phase.
- The pasted source SQL, for review and translate jobs.

## Steps

1. **Choose the shape.** One CTE per logical step, named for what it does (`base_users`, `user_metrics`, `summary`). A query with more than two logical steps uses CTEs; a single-step query is a flat `SELECT`. Never nest a subquery inside a subquery when a named CTE says the same thing.
2. **Write the grain first.** The `SELECT` list and `GROUP BY` must produce exactly one row per grain entity from the intent record. When the grain is "one row per shop", the `GROUP BY` contains the shop key and nothing coarser.
3. **Place filters before aggregation.** Row filters go in `WHERE` on the base CTE; group filters go in `HAVING` after `GROUP BY`. A filter on a raw column in `HAVING` is rewritten into `WHERE`.
4. **Write the joins.** Choose the join type from the intent: `INNER JOIN` when unmatched rows must be dropped, `LEFT JOIN` when they must be kept with NULLs. Qualify every column with its table alias. Join on the key the intent names; when the intent names no key, stop and return a blocker naming the missing key instead of guessing one.
5. **Spell every function from the mapping table.** Copy the target spelling exactly. When the mapping flags an operation `UNMAPPED`, write the standard-SQL spelling, mark it `UNMAPPED` in a comment on that line, and list it in the return.
6. **Apply the aggregation rules.** Every non-aggregated column in the `SELECT` list appears in the `GROUP BY` (except in BigQuery, which allows grouping by alias — and then the alias is used deliberately, not by accident). Division uses `NULLIF(denominator, 0)`, or BigQuery `SAFE_DIVIDE`. Percentages divide by `NULLIF(SUM(...), 0)`.
7. **Apply the performance rules.** List explicit columns, never `SELECT *` (the dedup pattern in `references/dialect-reference.md` is the one sanctioned exception, and it is labelled as such). Filter on partition or clustering columns first in BigQuery and Snowflake. Prefer `EXISTS` over `IN` for correlated subqueries. Add `LIMIT n` to any exploratory query from the intent record.
8. **Handle destructive statements separately.** When the job needs `INSERT`, `UPDATE`, `DELETE`, `MERGE`, `TRUNCATE`, or `DROP`, write it in its own fenced block labelled `DESTRUCTIVE`, quote its `WHERE` clause back, and write a `SELECT` preview statement that returns the rows it will affect. Never mix a destructive statement into a read query.
9. **Hand off.** Return the SQL and the writing notes to the coordinator. Do not deliver the SQL to the user — the verification phase reads it first.

## Writing rules per dialect

- **PostgreSQL:** `INTERVAL '7 days'` arithmetic; `DATE_TRUNC('month', x)`; `ILIKE` allowed; `->>` for JSON text; `STRING_AGG(x, ', ')`; `GROUP BY` needs every non-aggregated column, aliases not allowed.
- **Snowflake:** `DATEADD` / `DATEDIFF` with the unit first; `data:key::STRING` for VARIANT; `LATERAL FLATTEN` for arrays; `QUALIFY` allowed for window-function filters; `LISTAGG(x, ', ')`.
- **BigQuery:** `DATE_ADD(x, INTERVAL n DAY)` / `DATE_SUB`; `DATE_TRUNC(x, MONTH)` — argument order reversed; no `ILIKE`, use `LOWER(col) LIKE`; `JSON_VALUE(data, '$.key')`; `UNNEST` for arrays; `SAFE_DIVIDE`; backtick project-qualified tables; `QUALIFY` allowed; `GROUP BY` alias allowed.
- **Databricks:** `DATE_ADD(x, n)` takes an integer count of days; `DATEDIFF(end, start)`; `DATE_TRUNC('MONTH', x)`; no `ILIKE`, use `LOWER(col) LIKE` or `RLIKE`; `CONCAT_WS(', ', COLLECT_LIST(x))` for string aggregation; `EXPLODE` for arrays; Delta `MERGE INTO` for upserts; time travel with `TIMESTAMP AS OF` / `VERSION AS OF` when the intent asks for a past state.

## Return contract

Return to the coordinator:

- `sql:` the full statement(s), one fenced `sql` block each, each labelled with its dialect, in run order.
- `structure:` the CTE names and what each one does, one line each.
- `decisions:` each join type chosen and why, each filter placement (WHERE vs HAVING) and why.
- `unmapped:` each operation written in standard SQL because the mapping had no row for it, with the line quoted.
- `destructive:` each destructive statement, with its preview `SELECT` and its `WHERE` clause quoted back — or "none".
- `blockers:` a missing join key or a missing table that stopped the write, named exactly — or "none".
