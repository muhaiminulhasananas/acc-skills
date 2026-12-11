---
name: sql-queries-dialect-selection
description: Phase 2 of sql-queries — pick the target dialect (or the source-target pair for a translation) and map every function the query needs through the dialect-difference table, so no function spelling is guessed. Use when the intent record names a dialect, when a query must be translated, or when the user named a warehouse without naming its dialect.
---

# Dialect Selection (SQL Queries, Phase 2)

The same SQL text means different things in different dialects. This phase names the dialect once, maps every function the query needs, and hands the writing phase a spelling list it can follow without guessing.

## Inputs

- The intent record from the intake phase.
- The pasted source SQL, for translate jobs.

## Steps

1. **Pick the target dialect.** Use the dialect named in the intent record. When the user named a warehouse or product instead of a dialect, map it: Snowflake → Snowflake; BigQuery / Google Cloud → BigQuery; Databricks / Delta Lake / Spark SQL → Databricks; Postgres / Supabase / Neon / Aurora PostgreSQL / RDS PostgreSQL → PostgreSQL. When the user named nothing, default to PostgreSQL and record that default as an assumption.
2. **For translate jobs, confirm the source dialect.** Read the pasted SQL for dialect tells: `ILIKE` or `->>` points to PostgreSQL; `DATEADD` / `DATEDIFF(day, ...)` / `FLATTEN` points to Snowflake; `DATE_ADD(x, INTERVAL ...)` with `DATE_TRUNC(x, MONTH)` argument order points to BigQuery; `DATE_ADD(x, 7)` with an integer or `MERGE INTO ... UPDATE SET *` points to Databricks. When the tells conflict, ask the user once, then proceed on the best-supported reading and record it as an assumption.
3. **List the functions the query needs.** From the intent record, list each operation: current date, date arithmetic, truncation, extraction, string match, concatenation, JSON access, array handling, division, string aggregation, window-function filtering, grouping by alias.
4. **Map each function through the dialect-difference table** in the main skill (`sql-queries/SKILL.md`, "Dialect-difference table") and the full tables in `references/dialect-reference.md`. Write the mapping as a table: operation → source spelling → target spelling. Every operation in step 3 appears in the mapping; an operation with no row in the difference table is flagged `UNMAPPED` and goes to the unverified list.
5. **Flag the dialect traps.** Check the query against the trap list below and record each trap that applies.
6. **Hand off.** Return the dialect decision and the mapping table to the coordinator. Do not write the final SQL in this phase.

## Dialect traps — check every job against this list

- **BigQuery `DATE_TRUNC` argument order is reversed** vs the other three: `DATE_TRUNC(x, MONTH)`, not `DATE_TRUNC('month', x)`.
- **BigQuery has no `ILIKE`.** Any case-insensitive match becomes `LOWER(col) LIKE '%p%'`.
- **Databricks has no `ILIKE`.** Any case-insensitive match becomes `LOWER(col) LIKE '%p%'` or `col RLIKE 'p'`.
- **Day-of-week numbering differs.** PostgreSQL and Snowflake: 0=Sunday. BigQuery and Databricks: 1=Sunday. A query that compares a weekday number must state which numbering it uses.
- **`GROUP BY` alias is allowed in Snowflake, BigQuery, and Databricks, but not in PostgreSQL.** A translated query that groups by an alias fails in Postgres.
- **`QUALIFY` exists in Snowflake and BigQuery only.** Filtering on a window function in Postgres or Databricks needs a subquery or CTE.
- **Quoted identifiers differ.** PostgreSQL folds unquoted identifiers to lower and treats `"MixedCase"` as case-sensitive; Snowflake folds unquoted identifiers to upper; BigQuery and Databricks use backticks for project-qualified names.
- **BigQuery table names are project-qualified.** A bare `orders` reference needs a dataset, written `` `project.dataset.orders` `` — when the project or dataset is unknown, write it as a placeholder and flag it.
- **Division by zero differs.** BigQuery offers `SAFE_DIVIDE`; the other three need `NULLIF(denominator, 0)`.

## Return contract

Return to the coordinator:

- `dialect:` the target dialect, and the source dialect for translate jobs.
- `mapping:` operation → source spelling → target spelling, one row per operation the query needs; `UNMAPPED` rows flagged.
- `traps:` each trap from the list above that applies, with the affected operation named.
- `assumptions:` each default or best-supported reading, marked ASSUMED.
- `unverified:` each `UNMAPPED` operation and each placeholder (e.g. unknown BigQuery project/dataset), one line each.
