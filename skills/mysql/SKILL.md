---
name: mysql
description: "Use when the user asks to write, review, tune, or run a MySQL query or schema, explore a MySQL database, or find out why a MySQL query is slow — for example 'write a query that lists last month's orders', 'is this query using its index?', 'design the tables for a shop', or 'show me the users table'. Do NOT use for PostgreSQL or Supabase work (use the postgres skill instead), for running a query when no database connection is configured, or for any write operation such as INSERT, UPDATE, DELETE, or DROP — this skill is read-only by design and never executes writes."
---

# MySQL (Muse)

Write, review, tune, and run MySQL queries and schemas — safely, read-only, one phase at a time.

## What this skill is

A five-phase workflow for MySQL work. It covers the full job the GitHub original
(`sanjay3290/ai-skills`, mysql skill) only half covers: that skill is a single
read-only query runner with no guidance on writing a good query, reviewing a
schema, or tuning a slow query. This skill adds those three phases, hardens the
runner, and grounds every step in Muse's real tools.

## Rules that never bend

- **Read-only, always.** This skill never executes INSERT, UPDATE, DELETE,
  DROP, ALTER, TRUNCATE, CREATE, GRANT, or any other write. A request to write
  data is refused with a one-line explanation and a read-only alternative
  (for example, a SELECT that shows exactly which rows the write would touch).
- **No database connection, no execution.** The skill alone cannot run a query.
  A live MySQL connection must already exist (see the connect phase). If none
  exists, stop after the connect phase and tell the user what to set up.
- **Never ask for a password in chat.** The user creates `connections.json`
  themselves and never pastes a password, token, or secret to the agent. The
  agent never reads, prints, or repeats a password. Config files stay at
  `chmod 600`.
- **Never claim a result that was not run.** A query result is reported only
  from actual script output. An EXPLAIN plan is reported only from an actual
  EXPLAIN run. A row count is reported only from an actual count.
- **Approval before any outward action.** Nothing in this skill sends email,
  posts a message, changes a server, or touches a production database beyond a
  read-only query — and even a read-only query against production runs only
  after the user names the database.
- **Default LIMIT 100, hard cap 10,000 rows, 30-second query timeout,
  10-second connection timeout.** No query runs without a LIMIT unless the
  user explicitly asks for the full result and the explore phase has confirmed
  the row count is small.

## When NOT to use

- The database is PostgreSQL or Supabase (the user's usual stack is Vercel +
  Supabase, which is Postgres) — use the postgres skill instead. Use this
  skill only when the database is actually MySQL or MariaDB.
- The user asks for a write (INSERT, UPDATE, DELETE, schema change) — refuse
  the write, offer the read-only alternative.
- No MySQL server exists anywhere for the task — say so plainly instead of
  inventing a connection.
- A single quick fact about SQL syntax with no database involved — answer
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
| 3. Write | `skills/write/SKILL.md` | Turn the request into a correct, readable, read-only query |
| 4. Review | `skills/review/SKILL.md` | Check the query or schema for correctness, safety, and design flaws before it runs |
| 5. Tune | `skills/tune/SKILL.md` | Run EXPLAIN, find the slow part, fix it, and prove the fix with before/after numbers |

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
6. Run the script with the reviewed query and the default LIMIT.
7. Run the tune phase when the query is slow or the user asks why.
8. Return the result in the return contract below, with the exact query text,
   the row count, and what was not checked.

## Budgets

| Limit | Value |
|---|---|
| Default LIMIT per query | 100 rows |
| Hard row cap | 10,000 rows |
| Query timeout | 30 seconds (`max_execution_time`) |
| Connection timeout | 10 seconds |
| Column display width | 100 characters |
| EXPLAIN rows examined that trigger tuning | 10x the rows returned, or a full table scan on a table over 10,000 rows |

## Worked examples

**Example 1 — ShopExample orders.** User: "Show me the 10 highest-value orders
from last month." Connect confirms the `shop-example` database exists. Explore
finds the `orders` table (`id`, `total_amount`, `created_at`, `status`) with
41,208 rows. Write produces
`SELECT id, total_amount, status, created_at FROM orders WHERE created_at >=
'2026-10-01' AND created_at < '2026-11-01' ORDER BY total_amount DESC LIMIT 10`.
Review passes it (read-only, indexed `created_at`, explicit columns). The
script runs it and returns 10 rows with the exact totals. No tuning phase:
EXPLAIN shows the index on `created_at` is used.

**Example 2 — a slow query.** User: "This query takes 8 seconds, why?"
`SELECT * FROM order_items WHERE product_name LIKE '%phone%'`. Explore finds
`order_items` has 512,000 rows and no index on `product_name`. Tune runs
EXPLAIN: `type: ALL`, `rows: 512,000` — a full table scan, and the leading
wildcard makes an index unusable. The fix: a `FULLTEXT` index on
`product_name` plus `MATCH(product_name) AGAINST ('phone')`, or a separate
product lookup table. The report gives the before/after EXPLAIN numbers and
states the fix is a recommendation — the skill never applies it.

## Edge cases

- **No connection configured:** stop after the connect phase with the exact
  setup steps; never invent a host or a database name.
- **Ambiguous database:** two configured databases match the request — list
  both with their descriptions and ask the user to pick one.
- **Query returns 0 rows:** report "0 rows" with the exact query and the
  filter values; check whether a date range or a status value is wrong before
  declaring the data absent.
- **Write disguised as a read:** `SELECT ... INTO OUTFILE`, `SELECT ...
  INTO @var`, `LOAD_FILE()`, or a `WITH` clause hiding a second statement —
  all rejected by the runner's validation; report the rejection and why.
- **Semicolons inside string literals:** the runner's single-statement check
  ignores them, so `WHERE name = 'a;b'` runs; a real second statement after
  a semicolon is still rejected.
- **MariaDB instead of MySQL:** `max_execution_time` behaves the same from
  MariaDB 10.1.1; `EXPLAIN ANALYZE` needs MariaDB 10.1.0+ or MySQL 8.0.18+ —
  the tune phase checks `SELECT VERSION()` first and picks the supported form.
- **Small table, full scan:** a full table scan on a table under 1,000 rows is
  normal and not a tuning finding; say so instead of flagging it.
- **Bengali delivery:** when the task is study or exam work, deliver the
  explanation in Bengali script; SQL keywords stay in English.

## Return contract

Return exactly this, in the user's language:

- **query:** the exact SQL that ran (or "none — no execution").
- **database:** the configured database name that was used.
- **rows:** the row count returned, plus the LIMIT applied.
- **result:** the table of results, or a summary with the key values.
- **explain:** the EXPLAIN summary when the tune phase ran (access type,
  key used, rows examined).
- **findings:** review or tuning findings, each with the evidence behind it.
- **not_checked:** what was not verified (for example, "index creation was
  recommended, not applied").

## Tool map (Muse)

- `subagent.spawn` — one agent per phase, briefed with the sub-skill file.
- `muse.exec` — run `python3 scripts/query.py` with the reviewed query; run
  `pip install mysql-connector-python` only when the user approves the install.
- `muse.read` / `muse.write` — read the config example, write the reviewed
  query to `~/workspace/` for the record; never write a password to any file.
- `muse.memory_search` — check what is already known about the user's
  databases before asking the user to describe them again.
- `browser.search` — MySQL documentation and version-specific behaviour only;
  never as a substitute for running EXPLAIN on the real database.
