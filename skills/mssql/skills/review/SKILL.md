---
name: mssql-review
description: "Phase 4 of the mssql skill — check a T-SQL query or schema for correctness, safety, and design flaws before it runs or ships. Use when a query is written, a schema is proposed, or a query must run against production."
---

# Review (MSSQL, Phase 4)

Check the query or schema before it runs. Review catches the wrong date
range, the missing join condition, and the write disguised as a read — all
cheaper to catch here than in production output.

## Inputs

- The query text from the write phase, or the schema text the user supplied.
- The explore phase return: tables, columns, indexes, row counts.

## Steps

1. Run the safety checklist on the query text:
   - Starts with SELECT or WITH ... SELECT, and the WITH block ends in
     SELECT.
   - Holds one statement (string literals stripped before the check).
   - Holds no INSERT, UPDATE, DELETE, MERGE, DROP, ALTER, TRUNCATE,
     CREATE, GRANT, EXEC, xp_cmdshell, OPENROWSET, OPENDATASOURCE, BULK
     INSERT, or `SELECT ... INTO`.
   - Holds a TOP or FETCH limit, or a written reason the full result is
     wanted and the row count is small.
2. Run the correctness checklist:
   - Every column named exists in the explore return.
   - Every table in FROM and JOIN exists, and every JOIN has an ON
     condition (a missing ON is a cross join until proven otherwise).
   - Date filters use half-open ranges, not `BETWEEN` on datetime columns.
   - Aggregates group by every non-aggregated selected column.
   - `NULL` comparisons use `IS NULL` / `IS NOT NULL`, never `= NULL`.
3. Run the design checklist on a schema:
   - Every table has a primary key (identity, uniqueidentifier with
     NEWSEQUENTIALID, or a natural key the data supports).
   - Foreign keys exist where tables reference each other; no orphan
     reference column without a constraint.
   - Money uses `decimal(19,4)`, never `float`; dates use `datetime2`,
     never `varchar`.
   - No `nvarchar(max)` or `varchar(max)` for a column that holds short
     values; no `text`/`ntext`/`image` types (removed in current versions).
   - Sensitive values (passwords, tokens) are never stored in plain text.
4. Flag `WITH (NOLOCK)` wherever it appears, with the dirty-read warning.
5. Record each finding as pass, warning, or block. A block (safety failure,
   missing column, missing join condition) stops the query from running.

## Return contract

Return to the coordinator:

- `verdict:` "pass", "pass with warnings", or "blocked".
- `findings:` each finding with severity, the exact line or clause, and the
  evidence behind it.
- `fixed_query:` the corrected query text when a fix is a one-line change
  (or "none — needs the write phase again").

## Rules

- A safety failure is a block, never a warning.
- Never approve a query against production that the explore phase has not
  mapped.
- Never rewrite a query's intent during review — fix the defect, keep the
  question the user asked.
