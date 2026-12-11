---
name: supabase-postgres-best-practices
description: "Use when designing, reviewing, or fixing anything that lives in a Postgres database — Supabase or plain Postgres: creating or changing tables, choosing column types and primary keys, writing migrations, adding RLS policies, adding indexes, diagnosing a slow query, connection exhaustion, locking, or rows visible to the wrong user. Use when the user says 'design my schema', 'write the migration', 'why is this query slow', 'explain this query plan', 'add RLS', 'review my SQL', 'my app times out on the database', or before any database change for a Vercel + Supabase app. Do NOT use to run SQL against a live database (no Supabase connector exists here — this skill designs and reviews SQL and hands over exact statements for the user to run), for app code that is not SQL, or for Supabase Auth, Storage, or Edge Functions setup."
---

# Supabase Postgres Best Practices (Muse)

Postgres rules that stop the four expensive mistakes: a schema that cannot grow, an index that was never created, an RLS policy that leaks rows, and a migration that locks the table in production. Built from Supabase's official `supabase-postgres-best-practices` skill (34 rules across 8 categories), restructured into 5 phases with a return contract per phase — and with two things the original lacks: a migration-safety workflow and an honest execution limit (see below).

## The hard limit — read this first

There is **no Supabase connector here and no psql access to the user's project**. This skill **designs and reviews SQL only**. It never runs a statement, never connects to a database, never reads live data, and never claims a migration was applied. Every deliverable ends with exact SQL in fenced blocks plus where to run it (Supabase Dashboard → SQL Editor, Supabase CLI `supabase db push`, or `psql`), what it changes, and how to undo it. If the user asks "run it for me", say plainly that it cannot run here and hand over the statements.

## The loop

1. **Route** — read the request and name the job: design (new schema), review (existing schema or SQL), diagnose (a slow query or an incident). List the phases the job needs from the table below. A one-column change needs schema-design only; a new feature table needs schema-design + indexing + rls-security; a production deploy needs migrations on top.
2. **Design / Review** — dispatch one `subagent.spawn` per phase, brief = the sub-skill file path + the task + the exact tables, columns, and queries involved. Phases run in parallel when independent (schema-design and indexing read the same DDL), in order when one feeds the next (migrations reads schema-design's output).
3. **Verify** — re-read every SQL statement against the never-bend rules below before delivering. Check: every FK indexed, every user-facing table has RLS enabled with a policy, `auth.uid()` wrapped in `(select ...)`, no `serial`, no `varchar(n)` without a stated reason, no `timestamp` without timezone, no index built without `CONCURRENTLY` on a live table. If the user pasted an `EXPLAIN ANALYZE` plan, read the plan lines (Seq Scan on a large table, Rows Removed by Filter, Buffers read >> hit) and name the cause.
4. **Deliver** — return per the return contract. Never deliver SQL with a claim that it was tested against the live database.

## Phases — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Schema design | `skills/schema-design/SKILL.md` | Types, primary keys, constraints, naming, partitioning, FK indexes |
| 2. Indexing | `skills/indexing/SKILL.md` | Missing, composite, covering, partial indexes; index type choice; JSONB and full-text search |
| 3. RLS & security | `skills/rls-security/SKILL.md` | RLS enablement, policy writing, RLS performance, least privilege |
| 4. Migrations | `skills/migrations/SKILL.md` | Idempotent migrations, zero-downtime deploys, locking, connection pooling |
| 5. Query review | `skills/query-review/SKILL.md` | N+1, batching, pagination, upserts, EXPLAIN diagnosis, stats maintenance |

## Rules that never bend

- **RLS on every user-facing table.** `alter table <t> enable row level security;` plus at least one policy, before any row is written. A table with RLS enabled and no policy denies all access — that is the safe failure, not a bug.
- **Wrap `auth.uid()` in a subquery inside policies:** `using ((select auth.uid()) = user_id)`. A bare `auth.uid()` runs once per row.
- **Index every foreign key column.** Postgres does not index FKs for you; unindexed FKs make JOINs and `ON DELETE CASCADE` scan the table.
- **Use `bigint generated always as identity` for IDs.** Never `serial`. For distributed or exposed IDs use UUIDv7 (time-ordered), never random UUIDv4 as a PK on a large table.
- **Use `text`, not `varchar(n)`, unless a length limit is itself the rule.** Use `timestamptz`, never `timestamp`. Use `numeric` for money, never `float`.
- **Lowercase `snake_case` identifiers only.** Quoted mixed-case identifiers break ORMs, tools, and AI assistants.
- **Build indexes on a live table with `CONCURRENTLY` only.** A plain `create index` locks writes for the whole build.
- **Keep transactions short.** No HTTP call, no file read, no user wait inside a transaction. Set `statement_timeout`.
- **Never put the `service_role` key in client code.** It bypasses RLS. It lives in server code or Edge Functions only.
- **Never use `ADD CONSTRAINT IF NOT EXISTS`.** It is a syntax error; use the DO-block existence check (migrations phase).
- **Never invent a measurement.** If no `EXPLAIN ANALYZE` output or `pg_stat_statements` row is in front of you, say the cause is unconfirmed and give the exact statement that would confirm it.

## Return contract

Every delivery contains, in this order:

1. **What changed** — the tables, policies, or queries, one line each.
2. **SQL** — fenced `sql` blocks, ready to paste. One block per migration step, in apply order. `CREATE INDEX` statements use `CONCURRENTLY`.
3. **Where to run it** — SQL Editor, CLI, or `psql`, named explicitly.
4. **Undo** — the rollback statement for each destructive step (`drop index`, `drop policy`, `alter table ... disable row level security` is never an undo — removing RLS is a security change, not a rollback).
5. **Unverified list** — every claim that needs a live check (e.g. "confirm with EXPLAIN ANALYZE after applying"), each with the exact statement to run.
6. **What this skill cannot do here** — one line: no live execution, no live data read.

A review of existing SQL returns findings ranked CRITICAL / HIGH / MEDIUM, each with the offending line quoted, the rule broken, and the corrected SQL.

## Examples

**Example 1 — design (ShopExample orders table).** Input: "design the orders table for ShopExample: customer, shop, rider, status, total". Output: `orders` DDL with `bigint generated always as identity` PK, `timestamptz` timestamps, `numeric(10,2)` total, FKs to `customers`, `shops`, `riders` each with its own index, a partial index on `(created_at) where status = 'pending'`, RLS enabled with a policy `using ((select auth.uid()) = customer_id)` for customers and a separate rider policy, plus the SQL Editor paste block and the note that the statements were not run here.

**Example 2 — diagnose (slow query).** Input: "this query is slow" + the query `select * from orders where customer_id = 123 and status = 'pending'` + pasted `EXPLAIN ANALYZE` showing `Seq Scan on orders ... Rows Removed by Filter: 999950`. Output: cause named (no index on the filter columns), fix = `create index concurrently orders_customer_status_idx on orders (customer_id, status)`, the EXPLAIN line quoted as evidence, and the statement to re-run EXPLAIN after applying.

## What this skill is not

- It is not a database client: it cannot run SQL, read live rows, or apply a migration.
- It is not Supabase project administration: no Auth, Storage, Edge Functions, or dashboard settings.
- It is not a backend framework guide: it writes SQL, not the TypeScript that calls it (except the pooling notes in the migrations phase, which name the exact driver settings).
- It does not cover pg_cron, pgmq, pgvector, or `pg_restore`: the source skill lists them as triggers but ships no rules for them. If the user asks about one, say the rules are not in this skill and give the single safest starting point instead of inventing a full guide.

## Supabase + Vercel notes (the user's stack)

- Vercel serverless functions open many short-lived connections: use the Supavisor **transaction-mode pooler (port 6543)**, never the direct connection (port 5432) from serverless code. Session mode (5432) is for long-lived connections that need prepared statements or temp tables.
- In transaction mode, disable named prepared statements in the driver (Node `pg`: `prepare: false`; Prisma: `pgbouncer=true` in the connection string). Named prepared statements fail on a pooled connection that did not prepare them.
- RLS + `auth.uid()` is the tenant boundary for ShopExample shops, riders, and customers. A shop sees its own orders through a policy on `shop_id`, never through application filtering alone.
