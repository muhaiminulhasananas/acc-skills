---
name: postgres
description: "Use when the user asks to query a PostgreSQL database, run a SELECT query against a live Postgres database, list tables and explore the database schema, check what is in a table, find why a Postgres query is slow, or review SQL before it runs. Use when they say 'query my database', 'run this SELECT', 'what tables do we have', 'show me the orders from last week', 'why is this query slow', or 'check this SQL'. Do NOT use to design a schema, write migrations, or set up RLS policies (use supabase-postgres-best-practices for that), to translate SQL between dialects (use sql-queries), to run any write (INSERT, UPDATE, DELETE, DROP), or when no database connection exists — this skill alone cannot execute queries without one."
---

# Postgres (Muse)

Write, review, and tune PostgreSQL queries — and run them read-only against a
live database when a connection exists. Four phases, one dedicated agent per
phase, with a read-only guard that cannot be talked around.

## The hard limit — read this first

**This skill alone cannot execute queries.** Running SQL needs a real
PostgreSQL connection: a `connections.json` the user created themselves, a
`DATABASE_URL` they supplied through the secure connection flow, or a
Supabase project's direct Postgres connection string. There is **no
Supabase connector here and no psql access to the user's project** — if no
connection exists, say so plainly, hand over the exact SQL, and stop. Never
claim a query ran when it did not.

**Read-only execution only.** The runner (`scripts/query.py`) opens every
connection with `readonly=True`, enforces a 30-second statement timeout, caps
results at 10,000 rows, and rejects every write before it reaches the
database. No `INSERT`, `UPDATE`, `DELETE`, `DROP`, `TRUNCATE`, `CREATE`,
`ALTER`, `GRANT`, `COPY`, `VACUUM`, or data-modifying CTE
(`WITH ... INSERT/UPDATE/DELETE`). `EXPLAIN ANALYZE` is blocked by default —
it executes the query — and runs only with the user's explicit approval for
that one statement.

**No passwords or tokens in chat or in skill files, ever.** The user creates
their own `connections.json` (template:
`references/connections.example.json`) and sets `chmod 600` on it. Never ask
them to paste a password, never print one, never put one in a file the agent
writes. If a config file is readable by anyone but its owner, the runner
refuses to use it.

## How it differs from the GitHub original

The source skill (sanjay3290/ai-skills, `skills/postgres`, v1.0) is a single
flat `SKILL.md` plus one script. It only executes queries; it does not teach
writing, reviewing, or tuning them, and its safety check has real holes: it
allows `WITH` with no check for data-modifying CTEs, allows `DESCRIBE` and
`\d` (not valid PostgreSQL), allows `EXPLAIN ANALYZE` (which executes the
query) with no warning, only warns on loose config permissions, and appends
`LIMIT` with a regex that misfires on subqueries. This version keeps the
original's good ideas (read-only session as primary protection, single
statement, row cap, timeout, credential sanitization) and fixes every hole,
adds query-writing and tuning phases with return contracts, and grounds each
phase in Muse's real tools and the user's stack (Vercel + Supabase, ShopExample
orders data). Nothing from the original was copied into this skill — the
runner script was rewritten from the safety requirements.

## When to use

- The user asks to query, explore, or check the contents of a PostgreSQL
  database, or hands over a query to run.
- The user asks to write or review SQL for Postgres.
- The user asks why a query is slow, or pastes an `EXPLAIN` / `EXPLAIN
  ANALYZE` plan.
- The user asks what tables or columns exist in their database.

## When NOT to use

- Designing a schema, writing a migration, or setting up RLS policies —
  use `supabase-postgres-best-practices` instead (this skill defers to it and
  does not duplicate its rules).
- Translating SQL between dialects (Snowflake, BigQuery, Databricks,
  PostgreSQL) — use `sql-queries`; this skill owns live Postgres execution,
  not dialect translation.
- Any write operation — refuse it and offer the read-only equivalent (e.g.
  a `SELECT` that shows exactly which rows the write would touch).
- No database connection exists — deliver the SQL and the exact steps to run
  it, and say plainly nothing was executed here.
- The user asks about MySQL or SQL Server — those are separate skills
  (`mysql`, `mssql`), not this one.

## Phases — one subagent per phase

Dispatch one `subagent.spawn` per phase, brief = the sub-skill file path +
full task context (subagents don't inherit context). Sequential phases wait
for the previous handoff. A subagent's "success" report is never evidence on
its own — verify the files and the query output before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Connect | `skills/connect/SKILL.md` | Confirm or set up the connection, pre-flight checks, read-only guard |
| 2. Explore | `skills/explore/SKILL.md` | List databases, tables, columns; map the schema the question needs |
| 3. Query | `skills/query/SKILL.md` | Write, review, and run the read-only query; return rows with counts |
| 4. Tune | `skills/tune/SKILL.md` | Read EXPLAIN plans, name the cause of slowness, propose indexes |

Not every job needs all four phases. A "run this SELECT" job needs Connect +
Query. A "why is this slow" job needs Connect + Query + Tune. A "what is in
my database" job needs Connect + Explore. Never run a phase the job does not
need.

## Fixed budgets

| Budget | Value |
|---|---|
| Statement timeout | 30 seconds (enforced by the runner) |
| Connection timeout | 10 seconds |
| Max rows returned | 10,000 (runner truncates and says so) |
| Max column width in table output | 100 characters, truncated with `...` |
| Default LIMIT added to a SELECT with none | 100 rows |
| Max tables listed in one Explore return | 200 (then group by schema) |
| Max query-review findings in one return | 10, ranked CRITICAL / HIGH / MEDIUM |

## Rules that never bend

- **Read-only, always.** A query that writes is refused before it runs. The
  refusal names the forbidden keyword and offers the read-only equivalent.
- **Never claim what was not run.** If no connection exists, if the query
  failed, or if only a dry-run validation happened, say exactly that. Row
  counts, timings, and plan lines come only from output actually seen.
- **One statement per execution.** Multi-statement input is rejected; run
  statements separately so a `SELECT` cannot smuggle a `DROP` behind a
  semicolon.
- **Strip comments and string literals before validating.** A `-- comment`
  or a quoted string must never change what the guard sees.
- **Parameterize user input.** Values from the user go in as parameters
  (`%s` placeholders), never interpolated into the SQL string.
- **Every SELECT gets a LIMIT.** A query with no LIMIT gets `--limit 100`
  applied by the runner; a query the user wants unbounded must be approved
  by the user and still stops at 10,000 rows.
- **Never invent a measurement.** If no `EXPLAIN ANALYZE` output or
  `pg_stat_statements` row is in front of you, the cause of slowness is
  unconfirmed — give the exact statement that would confirm it.
- **Schema design, RLS, and migrations belong to
  supabase-postgres-best-practices.** This skill never re-decides those
  rules; it hands the DDL question over with the exact context.
- **Approval before any outward action.** No email, message, or post is
  ever sent as part of a database job without the user's explicit approval.

## Return contract

Every delivery contains, in this order:

1. **What was run** — the exact SQL (fenced `sql` block), the database name,
   and whether it executed live or was validated only (`--dry-run`).
2. **Result** — rows in a table (or JSON when the user asked for it), row
   count, and a `[truncated at 10,000]` flag when the cap hit.
3. **What it means** — one or two sentences answering the user's actual
   question, in the user's language.
4. **Unverified list** — every claim that needs a live check, each with the
   exact statement to run.
5. **What this skill cannot do here** — one line when no connection exists:
   no live execution, no live data read.

A review of existing SQL returns findings ranked CRITICAL / HIGH / MEDIUM,
each with the offending line quoted, the rule broken, and the corrected SQL.

## Worked examples

**Example 1 — run a SELECT (ShopExample).** User: "How many orders did
ShopExample have yesterday, by status?" Connect confirms the `shop-example`
database is configured. Explore is skipped — the table is named. Query runs:
`SELECT status, count(*) FROM orders WHERE created_at >= current_date - 1
GROUP BY status ORDER BY count(*) DESC LIMIT 100;` Returns 4 rows
(delivered 312, pending 41, cancelled 9, refunded 2). The answer states the
counts, the database, and that the query ran live.

**Example 2 — no connection.** User: "Show me the users table." No
`connections.json` and no `DATABASE_URL` exist. The skill does not invent
rows. It returns the exact SQL (`SELECT * FROM users LIMIT 100;`), the
one-page setup steps from the Connect phase, and the line "nothing was
executed here — no database connection is configured."

**Example 3 — slow query.** User: "This query is slow" with a 3-table JOIN
and no index on the join column. Tune reads the pasted `EXPLAIN ANALYZE`
plan, finds `Seq Scan on orders` with `Rows Removed by Filter: 980,000`,
names the cause (missing index on `orders.shop_id`), and proposes
`CREATE INDEX CONCURRENTLY idx_orders_shop_id ON orders (shop_id);` with the
note to confirm with a second `EXPLAIN ANALYZE` after applying it — and
defers the index decision to supabase-postgres-best-practices if the
database is Supabase.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase; phases run in order when one feeds
  the next (Connect before Query, Query before Tune).
- `muse.exec` — run `scripts/query.py` (the only way SQL executes here) and
  `psql` only when the user explicitly asks for it and supplies the
  connection themselves.
- `muse.read` / `muse.write` — read the schema and query files the user
  pasted; write the SQL and the report into `~/workspace/` when the user
  asked for a file.
- `muse.skill_search` — find `supabase-postgres-best-practices` when the job
  turns into schema design, RLS, or migrations.
- `browser.search` / `browser.open` — PostgreSQL documentation only, when a
  function's exact behaviour needs a primary source; docs never replace a
  live plan.
