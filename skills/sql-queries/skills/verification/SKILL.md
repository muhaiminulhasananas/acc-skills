---
name: sql-queries-verification
description: Phase 4 of sql-queries — run the correctness checklist (joins, filters, aggregation, limits) and the per-dialect checklist over every statement, returning PASS or a fix list with corrected SQL; no SQL reaches the user without this phase. Use when SQL has been written, rewritten, or translated and must be reviewed before delivery.
---

# Verification (SQL Queries, Phase 4)

No SQL leaves this skill unreviewed. This phase reads every statement against two checklists and either passes it or returns the exact fixes. It never runs the query — there is no live database here — so every check is a reading check, and every check that needs execution goes on the unverified list with the exact statement to run.

## Inputs

- The SQL and writing notes from the writing phase.
- The intent record from the intake phase.
- The dialect decision and mapping table from the dialect-selection phase.

## Steps

1. **Run the correctness checklist** below against every statement, line by line. Record PASS or FAIL per item, quoting the failing line.
2. **Run the per-dialect checklist** for the statement's dialect, below. Record PASS or FAIL per item, quoting the failing line.
3. **Fix what fails, at most 2 passes.** Rewrite each failing line and re-run both checklists on the rewritten statement. After 2 passes, a still-failing item is not rewritten a third time — it is delivered with the failing item named in the unverified list.
4. **Check the delivery shape.** Every fenced block carries its dialect label. Destructive statements sit in their own block labelled `DESTRUCTIVE` with a preview `SELECT`. Placeholders (`<table_name>`) are listed, never silently left in the SQL.
5. **Hand off.** Return PASS with the verified SQL, or the fix list with corrected SQL, to the coordinator. The coordinator delivers only what this phase passed.

## Correctness checklist — all dialects

| # | Check | Fail example |
|---|---|---|
| C1 | Grain: the `SELECT` list and `GROUP BY` produce exactly one row per grain entity in the intent record | Grain is "one row per shop" but `GROUP BY` includes `order_id` |
| C2 | Every column in a multi-table query is qualified with its table alias | `WHERE status = 'completed'` with two tables that both have `status` |
| C3 | Join type matches the intent: `INNER JOIN` drops unmatched rows, `LEFT JOIN` keeps them | Intent says "all shops, even with zero orders" but the query uses `INNER JOIN` |
| C4 | Join condition is on the key the intent names, and the join is not a Cartesian product | `FROM orders, shops` with no `ON` clause |
| C5 | Row filters are in `WHERE`; group filters are in `HAVING` | A filter on a raw column sits in `HAVING` |
| C6 | Every non-aggregated column in the `SELECT` list appears in the `GROUP BY` (BigQuery alias exception: the alias is used deliberately and noted) | `SELECT shop_name, COUNT(*)` with `GROUP BY shop_id` only |
| C7 | Division is guarded: `NULLIF(denominator, 0)` or BigQuery `SAFE_DIVIDE` | `revenue / total` where `total` can be zero |
| C8 | `SELECT *` appears only in a one-off exploratory query or the labelled dedup pattern | `SELECT *` in a query meant to be kept |
| C9 | A `LIMIT` is present on exploratory queries, and the limit matches the intent record | Intent says "top 5" but the query has no `LIMIT 5` |
| C10 | `ORDER BY` matches the intent record's ordering, and a `LIMIT` without `ORDER BY` is flagged | `LIMIT 5` with no `ORDER BY` — the 5 rows are arbitrary |
| C11 | Window functions have an explicit frame when the default frame would mislead (`ROWS BETWEEN ...` on running totals and `FIRST_VALUE` / `LAST_VALUE`) | `LAST_VALUE(status) OVER (...)` with no frame — returns the current row, not the last |
| C12 | Destructive statements are in their own `DESTRUCTIVE` block with a preview `SELECT` and a quoted `WHERE` clause | An `UPDATE` with no `WHERE` clause, or a `DELETE` buried in a read query |

## Per-dialect checklist

### PostgreSQL

- P1: Date arithmetic uses `INTERVAL 'n unit'` spelling.
- P2: `DATE_TRUNC('month', x)` — unit first, as a string.
- P3: No `GROUP BY` on a select alias.
- P4: No `QUALIFY` — window-function filters use a subquery or CTE.
- P5: JSON access uses `->` / `->>` / `#>>`, not dot-colon notation.
- P6: `LIMIT n` is present where the intent sets a limit.

### Snowflake

- S1: `DATEADD` / `DATEDIFF` carry the unit as the first argument.
- S2: VARIANT access uses `data:key::TYPE` or `GET_PATH`, not `->>`.
- S3: Array flattening uses `LATERAL FLATTEN`, not `UNNEST`.
- S4: `DAYOFWEEK` numbering is stated when a weekday number is compared (0=Sunday).
- S5: `QUALIFY`, when used, follows a window function directly.

### BigQuery

- B1: `DATE_TRUNC(x, MONTH)` — column first, unit second, unquoted.
- B2: No `ILIKE` anywhere in the statement.
- B3: Date arithmetic uses `DATE_ADD` / `DATE_SUB` with `INTERVAL n UNIT`.
- B4: Table references are project-qualified with backticks when a project or dataset was named; when it was not named, the reference is a placeholder and is listed.
- B5: `DAYOFWEEK` numbering is stated when a weekday number is compared (1=Sunday).
- B6: `SAFE_DIVIDE` or `NULLIF` guards every division.

### Databricks

- D1: `DATE_ADD(x, n)` takes an integer count of days, not an `INTERVAL`.
- D2: No `ILIKE` anywhere in the statement.
- D3: `DATE_TRUNC('MONTH', x)` — unit as a quoted string, first.
- D4: String aggregation uses `CONCAT_WS(', ', COLLECT_LIST(x))`, not `STRING_AGG` or `LISTAGG`.
- D5: `DAYOFWEEK` numbering is stated when a weekday number is compared (1=Sunday).
- D6: A `MERGE INTO` carries both `WHEN MATCHED` and `WHEN NOT MATCHED` clauses when the intent asks for an upsert.

## Return contract

Return to the coordinator:

- `verdict:` PASS or FAIL (with the fix list below).
- `correctness:` C1–C12, each PASS or FAIL with the failing line quoted.
- `dialect:` the dialect checklist items, each PASS or FAIL with the failing line quoted.
- `fixes:` the corrected SQL, one fenced `sql` block per statement, each labelled with its dialect — or "no fixes needed".
- `passes_used:` 1 or 2, and the items still failing after 2 passes, if any.
- `unverified:` every check that needs execution (row counts, performance, schema confirmation), each with the exact statement the user must run.
