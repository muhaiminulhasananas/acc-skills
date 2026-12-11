---
name: mssql-write
description: "Phase 3 of the mssql skill — turn a request into a correct, readable, read-only T-SQL query with explicit columns, TOP limits, and sargable filters. Use when the schema is mapped and the query text still has to be produced."
---

# Write (MSSQL, Phase 3)

Turn the request into one correct, readable, read-only T-SQL query. The
query must run unchanged through the runner's validation — SELECT or a
WITH ... SELECT only, one statement, no write hidden inside it.

## Inputs

- The explore phase return: tables, columns, keys, indexes, row counts,
  filter values.
- The user's request in their own words.
- `~/.claude/skills/mssql/references/tsql-cheatsheet.md` for
  T-SQL syntax that differs from other dialects.

## Steps

1. Name the tables, columns, and filter values the query needs, taken from
   the explore return — never from memory of a different database.
2. Write the SELECT with explicit column names, never `SELECT *`, unless
   the user explicitly asks for every column and the table has fewer than
   20 columns.
3. Add `TOP 100` after SELECT (or `TOP <n>` when the user names a count).
   For paging, use `ORDER BY <key> OFFSET <n> ROWS FETCH NEXT <m> ROWS
   ONLY` instead of TOP.
4. Write filters so the index can be used: compare the bare column to a
   value (`created_at >= '2026-10-01'`), never wrap the column in a
   function (`YEAR(created_at) = 2026` blocks the seek — use a date range).
5. Prefer `EXISTS` over `IN (SELECT ...)` for semi-joins, and `JOIN` over a
   correlated subquery in the SELECT list.
6. Use `TRY_CAST` / `TRY_CONVERT` for conversions that can fail, `COALESCE`
   for null defaults, and `STRING_AGG` for concatenating rows.
7. Write dates as ISO literals (`'2026-11-01'`) and ranges as half-open
   intervals (`>= start AND < end`) so no row is lost to a time component.
8. Run the query through the runner's validation in dry-run form: confirm
   it starts with SELECT or WITH ... SELECT, holds one statement, and holds
   no `SELECT ... INTO`, `EXEC`, `OPENROWSET`, or second statement.

## Return contract

Return to the coordinator:

- `query:` the exact T-SQL text.
- `top:` the TOP or FETCH limit applied.
- `tables_used:` the tables and columns the query reads.
- `validation:` "passed" with the checks from step 8, or the exact reason
  it failed.

## Rules

- T-SQL uses TOP, not LIMIT — a query with LIMIT is invalid and is
  rewritten before it is returned.
- Never add `WITH (NOLOCK)` unless the user explicitly asks for it; when it
  is added at the user's request, note that it reads uncommitted rows.
- Never write a query that the explore phase has no row count for; ask for
  the explore phase first.
- Keep the query readable: one clause per line, aliases that name the
  table (`o.total_amount`, not `a.x`).
