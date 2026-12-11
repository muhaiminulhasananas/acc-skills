---
name: sql-queries
description: "Use when the user asks to write, fix, translate, or optimize a SQL query across Snowflake, BigQuery, Databricks, or PostgreSQL — including analytical queries with CTEs, window functions, or aggregations, translating a query from one of those dialects to another, or checking a query for correctness before it is run. Use when the user says 'write this query', 'why is this SQL slow', 'translate this to BigQuery', or 'check this query'. Do NOT use to run SQL against a live database (this skill designs and writes SQL only and never executes it), to design a Postgres schema, RLS policies, or migrations (use supabase-postgres-best-practices), or for app code that is not SQL."
---

# SQL Queries (Muse)

Write correct, performant, readable SQL across Snowflake, BigQuery, Databricks, and PostgreSQL — with the dialect differences handled explicitly instead of guessed.

Built from Anthropic's `sql-queries` skill in `anthropics/knowledge-work-plugins` (`data/skills/sql-queries/SKILL.md`, read in full 2026-11-16; safety-scanned, clean — a reference doc with no code, credentials, or network calls). The original is one flat reference file: dialect sections, common patterns, and six debugging notes, with no intake, no method, no verification step, and no statement of what it cannot run. This version keeps its dialect reference and pattern library and adds what it lacks: a deterministic four-phase method, a side-by-side dialect-difference table, a per-dialect verification checklist, a rule never to deliver unreviewed SQL, and an honest execution limit.

## The hard limit — read this first

There is **no database connector here and no live database access**. This skill **designs and writes SQL only**. It never runs a statement, never connects to a database, never reads live rows, and never claims a query was tested against real data. Every delivery ends with exact SQL in fenced blocks plus where to run it (Snowflake worksheet, BigQuery console, Databricks SQL editor, Supabase Dashboard → SQL Editor, or `psql`), and a list of checks the user must run there. If the user asks "run it for me", say plainly that it cannot run here and hand over the statements.

## When to use

- The user asks for a query in plain language ("top 5 shops by orders in the last 30 days").
- The user pastes a query and asks whether it is correct, why it is slow, or how to improve it.
- The user asks to translate a query from one of the four dialects to another.
- The user asks for a reusable analytical pattern: ranking, running totals, cohort retention, funnel, deduplication.

## When NOT to use

- Running SQL against a live database — no connector exists here for that.
- Designing a Postgres schema, choosing column types, writing migrations, adding RLS policies, or diagnosing a slow Postgres query from an `EXPLAIN ANALYZE` plan — use `supabase-postgres-best-practices` for those; this skill writes the query, that skill owns the Postgres database around it.
- App code that is not SQL.
- Redshift, MySQL, SQL Server, or SQLite queries: the dialect-difference table covers Snowflake, BigQuery, Databricks, and PostgreSQL only. If the user asks for another dialect, say the table does not cover it, write the query in standard SQL, and mark every dialect-specific function as unverified.

## The loop

1. **Route** — read the request and name the job: write (new query from plain language), review (existing query, correctness or performance), translate (one dialect to another), or pattern (a named analytical pattern). List the phases the job needs from the table below. A one-off fix needs intake + verification only; a new analytical query needs all four; a translation needs dialect-selection + writing + verification.
2. **Run the phases** — dispatch one `subagent.spawn` per phase, brief = the sub-skill file path + the task + the exact tables, columns, and target dialect. Phases run in order: each phase reads the previous phase's return before starting.
3. **Verify** — before delivering, the verification phase re-reads every statement against the correctness checklist and the per-dialect checklist. No SQL leaves this skill unreviewed.
4. **Deliver** — return per the return contract below.

## Phases — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Query-intent intake | `skills/intake/SKILL.md` | Turns plain language into a written intent: grain, tables, filters, output columns, ordering, limit; asks at most 3 clarifying questions, then proceeds on stated assumptions |
| 2. Dialect selection | `skills/dialect-selection/SKILL.md` | Picks the target dialect (or the pair for a translation), applies the dialect-difference table, maps every function the query needs |
| 3. Writing | `skills/writing/SKILL.md` | Writes the SQL: CTE structure, join and filter placement, aggregation rules, per-dialect function spellings, performance rules |
| 4. Verification | `skills/verification/SKILL.md` | Runs the correctness checklist (joins, filters, aggregation, limits) and the per-dialect checklist; returns PASS, or a fix list with corrected SQL |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the files and the SQL on disk before the next phase starts.

## Dialect-difference table

The four dialects agree on the shape of SQL and disagree on the spelling. Every difference below is checked again in the verification phase. Full per-dialect function tables live in `references/dialect-reference.md`.

| Operation | PostgreSQL | Snowflake | BigQuery | Databricks |
|---|---|---|---|---|
| Current date | `CURRENT_DATE` | `CURRENT_DATE()` | `CURRENT_DATE()` | `CURRENT_DATE()` |
| Add days | `d + INTERVAL '7 days'` | `DATEADD(day, 7, d)` | `DATE_ADD(d, INTERVAL 7 DAY)` | `DATE_ADD(d, 7)` |
| Date difference | `d2 - d1` (interval) | `DATEDIFF(day, d1, d2)` | `DATE_DIFF(d2, d1, DAY)` | `DATEDIFF(d2, d1)` |
| Truncate to month | `DATE_TRUNC('month', d)` | `DATE_TRUNC('month', d)` | `DATE_TRUNC(d, MONTH)` — argument order reversed | `DATE_TRUNC('MONTH', d)` |
| Day of week | `EXTRACT(DOW FROM d)` — 0=Sunday | `DAYOFWEEK(d)` — 0=Sunday | `EXTRACT(DAYOFWEEK FROM d)` — 1=Sunday | `DAYOFWEEK(d)` — 1=Sunday |
| Case-insensitive match | `col ILIKE '%p%'` | `col ILIKE '%p%'` | No `ILIKE` — `LOWER(col) LIKE '%p%'` | No `ILIKE` — `LOWER(col) LIKE '%p%'` or `col RLIKE 'p'` |
| Concatenation | `a \|\| b`, `CONCAT(a, b)` | `a \|\| b`, `CONCAT(a, b)` | `CONCAT(a, b)` | `CONCAT(a, b)` |
| JSON access | `data->>'key'` | `data:key::STRING` | `JSON_VALUE(data, '$.key')` | `data:key` / `get_json_object(data, '$.key')` |
| Array handling | `ARRAY_AGG(x)`, `ANY(arr)` | `ARRAY_AGG(x)`, `FLATTEN` | `ARRAY_AGG(x)`, `UNNEST(arr)` | `COLLECT_LIST(x)`, `EXPLODE(arr)` |
| Safe division | `x / NULLIF(y, 0)` | `x / NULLIF(y, 0)` | `SAFE_DIVIDE(x, y)` or `x / NULLIF(y, 0)` | `x / NULLIF(y, 0)` |
| String aggregation | `STRING_AGG(x, ', ')` | `LISTAGG(x, ', ')` | `STRING_AGG(x, ', ')` | `CONCAT_WS(', ', COLLECT_LIST(x))` |
| Row limit | `LIMIT n` | `LIMIT n` | `LIMIT n` | `LIMIT n` |
| Filter after window fn | Subquery or CTE | `QUALIFY` supported | `QUALIFY` supported | Subquery or CTE |
| Group by alias | Not allowed | Allowed | Allowed | Allowed |
| Quoted identifiers | `"MixedCase"` is case-sensitive | Unquoted folds to upper | Backticks `` `project.dataset.table` `` | Backticks `` `table` `` |

## Rules that never bend

- **Never deliver unreviewed SQL.** Every statement passes the verification phase before the user sees it. A query that skipped verification is labelled "UNREVIEWED — do not run" in its own block, never mixed into the final answer.
- **Never claim a query was run or tested.** No live database exists here. Say which checks were done by reading (checklist) and which checks the user must run (execute, `EXPLAIN`, row counts).
- **Name the dialect on every query.** A fenced block without a dialect label is a defect — the same text means different things in BigQuery and Postgres.
- **Explicit columns, never `SELECT *`, in any query meant to be kept.** `SELECT *` is allowed only in a one-off exploratory query, and the delivery says so.
- **Filter before aggregating.** `WHERE` trims rows before `GROUP BY`; `HAVING` trims groups after. A filter on a raw column in `HAVING` is a defect.
- **Qualify every column in a JOIN with its table alias.** An unqualified column in a multi-table query is a defect.
- **Divide by `NULLIF(denominator, 0)` (or BigQuery `SAFE_DIVIDE`).** A bare division by a column that can be zero is a defect.
- **Destructive statements get their own block.** `INSERT`, `UPDATE`, `DELETE`, `MERGE`, `TRUNCATE`, `DROP` are delivered in a separate fenced block labelled `DESTRUCTIVE`, with the `WHERE` clause quoted back and a `SELECT` preview statement that shows the affected rows first. Never bury a destructive statement inside a read query.
- **Never invent schema.** If a table or column name was not given by the user or read from a file in the workspace, write it as a clearly marked placeholder (`<table_name>`) and list it in the unverified list. Never guess a column name and present it as real.
- **Budgets and stop conditions.** Intake asks at most 3 clarifying questions, then proceeds on written assumptions. Verification makes at most 2 fix passes; if the query still fails a checklist item after 2 passes, deliver the best version with the failing item named in the unverified list instead of looping again.

## Return contract

Every delivery contains, in this order:

1. **Intent restated** — one paragraph: grain, tables, filters, output, ordering, limit, dialect.
2. **SQL** — fenced `sql` blocks, one per statement, each labelled with its dialect. One block per step, in run order.
3. **Where to run it** — Snowflake worksheet, BigQuery console, Databricks SQL editor, Supabase SQL Editor, or `psql`, named explicitly.
4. **Checklist result** — each checklist item PASS or FAIL, with the failing line quoted when a fix was applied.
5. **Unverified list** — every claim that needs a live check (schema names not confirmed, row counts, performance), each with the exact statement to run.
6. **What this skill cannot do here** — one line: no live execution, no live data read.

A review of existing SQL returns findings ranked CRITICAL / HIGH / MEDIUM, each with the offending line quoted, the rule broken, and the corrected SQL. A translation returns the source and target SQL side by side plus the mapping table of every function that changed spelling.

## Examples

**Example 1 — write (ShopExample orders, Postgres).** Input: "top 5 shops by orders in the last 30 days" for the ShopExample Supabase database, tables `orders (id, shop_id, created_at, status)` and `shops (id, name)`. Intake fixes the grain (one row per shop), the filter (`status = 'completed'`, `created_at >= now() - interval '30 days'`), the output (shop name, order count), and the limit (5). Dialect-selection picks PostgreSQL. Writing produces a CTE plus `GROUP BY`, `ORDER BY order_count DESC`, `LIMIT 5`. Verification passes the Postgres checklist (`INTERVAL` spelling, `LIMIT`, qualified columns). Delivery: the SQL block labelled PostgreSQL, where to run it (Supabase SQL Editor), and the unverified list ("confirm `orders.status` values include `'completed'`").

```sql
-- PostgreSQL
WITH recent_orders AS (
    SELECT shop_id
    FROM orders
    WHERE status = 'completed'
      AND created_at >= CURRENT_DATE - INTERVAL '30 days'
)
SELECT
    s.name AS shop_name,
    COUNT(*) AS order_count
FROM recent_orders o
JOIN shops s ON s.id = o.shop_id
GROUP BY s.id, s.name
ORDER BY order_count DESC
LIMIT 5;
```

**Example 2 — translate (Postgres → BigQuery).** Input: the query above, translated to BigQuery. Dialect-selection maps each spelling through the difference table: `CURRENT_DATE - INTERVAL '30 days'` becomes `DATE_SUB(CURRENT_DATE(), INTERVAL 30 DAY)`, and the `DATE_TRUNC` argument order (if used) flips. Writing re-spells the query; verification runs the BigQuery checklist (no `ILIKE`, `DATE_ADD`/`DATE_SUB` spelling, backtick table names if a project is named). Delivery: source and target side by side, the mapping table of changed functions, and the unverified list ("confirm the dataset name for the backticked table reference").

```sql
-- BigQuery
WITH recent_orders AS (
    SELECT shop_id
    FROM `project.dataset.orders`
    WHERE status = 'completed'
      AND created_at >= DATE_SUB(CURRENT_DATE(), INTERVAL 30 DAY)
)
SELECT
    s.name AS shop_name,
    COUNT(*) AS order_count
FROM recent_orders o
JOIN `project.dataset.shops` s ON s.id = o.shop_id
GROUP BY s.id, s.name
ORDER BY order_count DESC
LIMIT 5;
```

## What this skill is not

- It is not a database client: it cannot run SQL, read live rows, or apply a change.
- It is not Postgres schema, RLS, migration, or `EXPLAIN` plan work — that is `supabase-postgres-best-practices`.
- It is not a data-warehouse cost estimator: it cannot state what a BigQuery or Snowflake query will cost without the warehouse's own dry-run or cost preview, and it never invents a price.
- It does not cover Redshift, MySQL, SQL Server, or SQLite dialects: the difference table names four dialects only.

## Overlap

- `supabase-postgres-best-practices` designs and reviews Postgres schemas, indexes, RLS, and migrations, and diagnoses slow Postgres queries from `EXPLAIN ANALYZE` output. This skill writes queries in four dialects and translates between them. When a task touches both (a slow Postgres query that needs rewriting), run this skill for the rewrite and hand the result to `supabase-postgres-best-practices` for the index and plan check.
