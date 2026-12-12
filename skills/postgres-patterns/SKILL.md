---
name: postgres-patterns
description: PostgreSQL schema, indexing, query, and row-level-security patterns — composite/partial/covering indexes, safe types, cursor pagination, SKIP LOCKED queues, RLS performance traps, and diagnostics for slow queries, bloat, and unindexed foreign keys. Use when designing Postgres schemas or migrations, tuning a slow query, writing RLS policies, or setting pooling/timeouts.
---

# PostgreSQL Patterns

Design for the queries you actually run, prove it with `EXPLAIN ANALYZE`,
and keep the database boring: correct types, indexed foreign keys, bounded
statements.

## Types first

| Need | Use | Avoid |
|---|---|---|
| IDs | `bigint` (or UUIDv7-style sortable) | `int` overflow, random UUID index scatter |
| Strings | `text` (+ check constraint if a real limit exists) | `varchar(255)` by habit |
| Moments | `timestamptz` | `timestamp` (no zone = silent bugs) |
| Money | `numeric` | `float` |
| Flags | `boolean` | `int`/`varchar` encodings |

## Indexing workflow

1. Start from the query shape, not the table:
   - equality/range on one column → B-tree
   - `a = x AND b > y` → composite `(a, b)` — equality columns first, range last
   - `jsonb @>` containment or full-text `@@` → GIN
   - huge append-only time ranges → BRIN
   - hot subset only → partial index (`WHERE deleted_at IS NULL`)
   - index-only scans → `INCLUDE` the extra selected columns
2. Index every foreign key; Postgres does not do it for you, and deletes/
   joins on the parent will seq-scan the child.
3. `@unique` already builds an index — don't add a duplicate.
4. Confirm with `EXPLAIN (ANALYZE, BUFFERS)` on realistic data volume;
   a plan that's fine at 1k rows can flip at 10M. Watch for seq scans on
   large tables, sort spills, and row-estimate misses (stale stats →
   `ANALYZE`).
5. Create indexes on live tables with `CREATE INDEX CONCURRENTLY`.

## Query patterns

Cursor pagination beats `OFFSET` (which scans and discards):

```sql
SELECT * FROM products
WHERE (created_at, id) < ($1, $2)   -- last row seen; tuple keeps ties stable
ORDER BY created_at DESC, id DESC
LIMIT 20;
```

Upsert against a real unique constraint:

```sql
INSERT INTO settings (user_id, key, value) VALUES ($1, $2, $3)
ON CONFLICT (user_id, key) DO UPDATE SET value = EXCLUDED.value;
```

Job queue without double-claiming:

```sql
UPDATE jobs SET status = 'running', started_at = now()
WHERE id = (SELECT id FROM jobs WHERE status = 'pending'
            ORDER BY created_at LIMIT 1 FOR UPDATE SKIP LOCKED)
RETURNING *;
```

## Row Level Security

- Enable RLS and write policies per operation; default-deny is the point.
- Wrap stable functions so they're evaluated once, not per row:
  `USING ((SELECT auth.uid()) = user_id)` — the scalar subquery turns a
  per-row call into an InitPlan. Index the columns policies filter on.
- Test policies as the actual roles (anon/authenticated/service), including
  the bypass role you think is safe. RLS does not protect against a
  superuser or `BYPASSRLS` connection string leaking into app config.

## Diagnostics

```sql
-- slowest statements (needs pg_stat_statements)
SELECT query, calls, mean_exec_time FROM pg_stat_statements
ORDER BY mean_exec_time DESC LIMIT 20;

-- bloat / vacuum debt
SELECT relname, n_dead_tup, last_autovacuum FROM pg_stat_user_tables
WHERE n_dead_tup > 1000 ORDER BY n_dead_tup DESC;

-- unused indexes (candidates to drop, after checking replicas too)
SELECT indexrelname, idx_scan FROM pg_stat_user_indexes
WHERE idx_scan = 0 AND indexrelname NOT LIKE '%_pkey';
```

## Guardrails

- `statement_timeout` and `idle_in_transaction_session_timeout` set for app
  roles; a forgotten open transaction blocks vacuum and DDL.
- Pool connections (PgBouncer or provider pooler) — Postgres connections
  are processes, not cheap sockets. Size `work_mem` knowing it's per-sort,
  per-connection.
- Migrations: expand → backfill → contract; add constraints `NOT VALID`
  then `VALIDATE` to avoid long locks; never rename/drop in the same deploy
  that stops using the old shape.
- Parameterize everything; string-built SQL is an injection waiting for a
  caller.

## Verification gate

- [ ] `EXPLAIN ANALYZE` on production-like volume shows the intended plan.
- [ ] New FKs indexed; new indexes built concurrently on live tables.
- [ ] RLS tested under each role, including denied cases.
- [ ] Migration has a rollback/forward-fix path and lock impact stated.
