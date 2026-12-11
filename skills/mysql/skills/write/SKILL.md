---
name: write
description: "Use when a MySQL query must be produced from a request: turn the intent and the explored schema into one correct, readable, read-only SELECT query with explicit columns and a LIMIT."
---

# Write (MySQL, Phase 3)

Your job: turn the request and the explore phase's schema map into one
correct, readable, read-only query. You write the query; you do not run it
(the review phase checks it first, then the orchestrator runs it).

## What you receive

The user's request in their own words, plus the explore phase's return
(schema, profile, relationships).

## Steps

### 1. Restate the intent in one line

- Write the request as a single sentence naming the tables, the filter, the
  ordering, and the number of rows wanted. If any of those four is missing
  from the request, ask the user for it — do not fill it in with a guess.
- Example: "From `orders`, rows created in October 2026, ordered by
  `total_amount` descending, 10 rows."

### 2. Pick the tables and columns

- Use only tables and columns the explore phase confirmed. A column that was
  not confirmed does not go in the query.
- Name every column explicitly. `SELECT *` is not allowed in a query this
  phase produces.
- Use table aliases that match the table name (`o` for `orders`,
  `oi` for `order_items`) and qualify every column with its alias when the
  query joins two or more tables.

### 3. Write the filter

- Put the date or range filter first in the WHERE clause, then the equality
  filters, then the remaining conditions.
- Compare dates as dates: `created_at >= '2026-10-01' AND created_at <
  '2026-11-01'`. Never wrap an indexed column in a function
  (`DATE(created_at) = '2026-10-01'` defeats the index).
- Never compare a number column to a quoted string, and never compare a
  string column to an unquoted number — implicit conversion defeats the
  index and changes the result.
- Use `IN (...)` with a short explicit list instead of a chain of `OR`
  conditions on the same column.

### 4. Write the JOINs

- Join on the columns the explore phase confirmed, with the join type the
  request implies: `INNER JOIN` when rows without a match must be excluded,
  `LEFT JOIN` when they must be kept.
- Put the join condition in the ON clause and the row filter in the WHERE
  clause. Never put a filter on the right table of a `LEFT JOIN` in the
  WHERE clause — that turns it into an `INNER JOIN`.
- One JOIN per relationship. A query that joins the same table twice uses a
  different alias for each join and says why.

### 5. Write the grouping and ordering

- Every non-aggregated column in the SELECT list appears in the GROUP BY.
- Use window functions (`ROW_NUMBER()`, `RANK()`, `SUM() OVER (...)`) for
  per-row rankings instead of a correlated subquery.
- Order by an indexed column when the request allows it. State the ORDER BY
  explicitly — a query without ORDER BY returns rows in no guaranteed order.

### 6. Apply the limits

- Append a LIMIT. Default 100. Use the exact number the user asked for when
  they named one, up to the 10,000-row hard cap.
- When the query aggregates the whole table (`COUNT(*)`, `SUM(...)` with no
  GROUP BY), no LIMIT is needed — say so in the return.

## Anti-patterns this phase refuses

- `SELECT *`
- A function wrapped around an indexed column in a WHERE clause
- A number compared to a quoted string, or a string compared to a number
- A `LEFT JOIN` with a filter on the right table in the WHERE clause
- A correlated subquery where a window function or a JOIN gives the same
  result
- A query with no ORDER BY that claims to return "the top N" or "the latest"
- A second statement after a semicolon

## Return contract

Return exactly this, nothing else:

- **intent:** the one-line restatement from step 1.
- **query:** the full SQL text, in one code block.
- **tables:** each table used, with its alias.
- **filter:** the WHERE conditions, one per line, with the reason each exists.
- **limit:** the LIMIT value and why (user asked / default 100 / aggregate).
- **assumptions:** anything the request left open and how this query resolved
  it (or "none").
- **needs_review:** yes, always — the review phase runs next.

## Rules

- Produce read-only queries only: SELECT, WITH, SHOW, DESCRIBE, EXPLAIN.
- Never produce INSERT, UPDATE, DELETE, DROP, ALTER, TRUNCATE, CREATE, or
  GRANT — a request for one is refused, with the read-only alternative named.
- Never invent a table, a column, or a value. Every identifier comes from the
  explore phase or from the user.
- Never claim the query returns a specific result before it runs.
