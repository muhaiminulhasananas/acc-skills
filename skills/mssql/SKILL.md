---
name: mssql
description: "Use when the user asks to write, review, tune, or run a Microsoft SQL Server query, explore a SQL Server database, or find out why a SQL Server query is slow — for example 'write a T-SQL query that lists last month's orders', 'is this T-SQL query using its index?', 'show me the execution plan', 'design the tables for a shop in T-SQL', or 'show me the users table in SQL Server'. Do NOT use for PostgreSQL, Supabase, or MySQL work (use the postgres or mysql skill instead), for running a query when no database connection is configured, or for any write operation such as INSERT, UPDATE, DELETE, MERGE, or DROP — this skill is read-only by design and never executes writes."
---

# MSSQL (Muse)

Write, review, tune, and run Microsoft SQL Server (T-SQL) queries and schemas — safely, read-only, one phase at a time.

## What this skill is

A five-phase workflow for SQL Server work. It covers the full job the GitHub
original (`sanjay3290/ai-skills`, mssql skill) only half covers: that skill is
a single read-only query runner with no guidance on writing a good T-SQL
query, reviewing a schema, or tuning a slow query. This skill adds those
three phases, hardens the runner (the original accepts `SHOW`, `DESCRIBE`,
and `EXPLAIN`, which are not T-SQL at all, and its README claims a
read-uncommitted transaction its code never sets), and grounds every step in
Muse's real tools.

## Rules that never bend

- **Read-only, always.** This skill never executes INSERT, UPDATE, DELETE,
  MERGE, DROP, ALTER, TRUNCATE, CREATE, GRANT, EXEC xp_cmdshell, or any
  other write. A request to write data is refused with a one-line explanation
  and a read-only alternative (for example, a SELECT that shows exactly which
  rows the write would touch).
- **No database connection, no execution.** The skill alone cannot run a
  query. A live SQL Server connection must already exist (see the connect
  phase). If none exists, stop after the connect phase and tell the user what
  to set up.
- **Never ask for a password in chat.** The user creates `connections.json`
  themselves and never pastes a password, token, or secret to the agent. The
  agent never reads, prints, or repeats a password. Config files stay at
  `chmod 600`.
- **Never claim a result that was not run.** A query result is reported only
  from actual script output. An execution plan is reported only from an
  actual plan run. A row count is reported only from an actual count.
- **Approval before any outward action.** Nothing in this skill sends email,
  posts a message, changes a server, or touches a production database beyond
  a read-only query — and even a read-only query against production runs only
  after the user names the database.
- **Default TOP 100, hard cap 10,000 rows, 30-second query timeout,
  10-second connection timeout.** No query runs without TOP unless the user
  explicitly asks for the full result and the explore phase has confirmed the
  row count is small.

## When NOT to use

- The database is PostgreSQL or Supabase (the user's usual stack is Vercel +
  Supabase, which is Postgres) — use the postgres skill instead. Use this
  skill only when the database is actually SQL Server or Azure SQL.
- The database is MySQL or MariaDB — use the mysql skill instead.
- The user asks for a write (INSERT, UPDATE, DELETE, MERGE, schema change)
  — refuse the write, offer the read-only alternative.
- No SQL Server instance exists anywhere for the task — say so plainly
  instead of inventing a connection.
- A single quick fact about T-SQL syntax with no database involved — answer
  directly, without running the phases.

## Phases — one subagent per phase

Dispatch one `subagent.spawn` per phase, brief = the sub-skill file path + full
task context (subagents do not inherit context). Phases run in order; a phase's
report is never evidence on its own — verify the files and outputs on disk
before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Connect | `skills/connect/SKILL.md` | Confirm a connection exists, set up the config with the user, enforce the read-only guardrails |
| 2. Explore | `skills/explore/SKILL.md` | Map tables, columns, keys, and row counts; profile the data the query will touch |
| 3. Write | `skills/write/SKILL.md` | Turn the request into a correct, readable, read-only T-SQL query |
| 4. Review | `skills/review/SKILL.md` | Check the query or schema for correctness, safety, and design flaws before it runs |
| 5. Tune | `skills/tune/SKILL.md` | Run the execution plan, find the slow part, fix it, and prove the fix with before/after numbers |

Skip phases that the request does not call for: a pure schema-design question
runs review only; a "why is this slow?" question runs explore (light) → tune.
Never skip connect when a query must actually run. Never skip review before
running a query against production.

## Workflow

1. Read the request and name the phase it starts in.
2. Run the connect phase when execution is requested.
3. Run the explore phase when the schema is unknown.
4. Run the write phase to produce the query.
5. Run the review phase on the query before it runs.
6. Run the script with the reviewed query and the default TOP.
7. Run the tune phase when the query is slow or the user asks why.
8. Return the result in the return contract below, with the exact query text,
   the row count, and what was not checked.

## Budgets

| Limit | Value |
|---|---|
| Default TOP per query | 100 rows |
| Hard row cap | 10,000 rows |
| Query timeout | 30 seconds |
| Connection timeout | 10 seconds |
| Column display width | 100 characters |
| Plan cost that triggers tuning | A clustered index scan or table scan on a table over 10,000 rows, or a query whose logical reads exceed 10x the rows returned |

## Worked examples

**Example 1 — ShopExample orders.** User: "Show me the 10 highest-value orders
from last month." Connect confirms the `shop-example` database exists. Explore
finds the `orders` table (`id`, `total_amount`, `created_at`, `status`) with
41,208 rows. Write produces
`SELECT TOP 10 id, total_amount, status, created_at FROM orders WHERE
created_at >= '2026-10-01' AND created_at < '2026-11-01' ORDER BY
total_amount DESC`. Review passes it (read-only, indexed `created_at`,
explicit columns). The script runs it and returns 10 rows with the exact
totals. No tuning phase: the plan shows an index seek on `created_at`.

**Example 2 — a slow query.** User: "This query takes 8 seconds, why?"
`SELECT * FROM order_items WHERE product_name LIKE '%phone%'`. Explore finds
`order_items` has 512,000 rows and no index on `product_name`. Tune runs the
plan with `SET STATISTICS IO, TIME ON`: a clustered index scan, 512,000 rows
read, and the leading wildcard makes an index seek impossible. The fix: a
full-text index on `product_name` with `CONTAINS(product_name, 'phone')`, or
a separate product lookup table. The report gives the before/after plan
numbers and states the fix is a recommendation — the skill never applies it.

## Edge cases

- **No connection configured:** stop after the connect phase with the exact
  setup steps; never invent a host or a database name.
- **Ambiguous database:** two configured databases match the request — list
  both with their descriptions and ask the user to pick one.
- **Query returns 0 rows:** report "0 rows" with the exact query and the
  filter values; check whether a date range or a status value is wrong before
  declaring the data absent.
- **Write disguised as a read:** `SELECT ... INTO`, `WITH ... DELETE`,
  `EXEC xp_cmdshell`, `OPENROWSET`, or a second statement after a semicolon
  — all rejected by the runner's validation; report the rejection and why.
- **Semicolons inside string literals:** the runner's single-statement check
  strips string literals first, so `WHERE name = 'a;b'` runs; a real second
  statement after a semicolon is still rejected.
- **Azure SQL instead of on-premises:** `encrypt` must be true and the TDS
  version 7.4; cross-database queries and `USE` are restricted — the connect
  phase checks `SELECT @@VERSION` first and records which edition is in use.
- **Small table, full scan:** a scan on a table under 1,000 rows is normal
  and not a tuning finding; say so instead of flagging it.
- **NOLOCK hint:** `WITH (NOLOCK)` reads uncommitted rows and can return
  duplicate or missing rows; the review phase flags it and the write phase
  never adds it unless the user explicitly asks for it.
- **Bengali delivery:** when the task is study or exam work, deliver the
  explanation in Bengali script; T-SQL keywords stay in English.

## Return contract

Return exactly this, in the user's language:

- **query:** the exact T-SQL that ran (or "none — no execution").
- **database:** the configured database name that was used.
- **rows:** the row count returned, plus the TOP applied.
- **result:** the table of results, or a summary with the key values.
- **plan:** the execution-plan summary when the tune phase ran (operator,
  index used, rows read, logical reads).
- **findings:** review or tuning findings, each with the evidence behind it.
- **not_checked:** what was not verified (for example, "index creation was
  recommended, not applied").

## Tool map (Muse)

- `subagent.spawn` — one agent per phase, briefed with the sub-skill file.
- `muse.exec` — run `python3 scripts/query.py` with the reviewed query; run
  `pip install pymssql` only when the user approves the install.
- `muse.read` / `muse.write` — read the config example, write the reviewed
  query to `~/workspace/` for the record; never write a password to any file.
- `muse.memory_search` — check what is already known about the user's
  databases before asking the user to describe them again.
- `browser.search` — SQL Server documentation and version-specific behaviour
  only; never as a substitute for running the plan on the real database.
