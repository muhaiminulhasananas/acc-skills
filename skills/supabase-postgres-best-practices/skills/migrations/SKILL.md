---
name: supabase-postgres-migrations
description: Phase 4 of supabase-postgres-best-practices — ship schema changes without downtime: idempotent migrations, zero-downtime deploy patterns, locking discipline, and connection pooling for serverless apps. Use when writing a migration, deploying a schema change to production, or when the app hits connection limits or deadlocks.
---

# Migrations (Supabase Postgres, Phase 4)

A migration that works on an empty database and locks a production table for ten minutes is a failed migration. This phase makes the change idempotent, non-blocking, and reversible.

## Inputs

- The schema change (DDL statements) and whether the target table already has rows in production.
- The deploy path: Supabase CLI (`supabase db push`), SQL Editor, or `psql`.
- The symptom when relevant: deadlock errors, connection exhaustion, timeouts.

## Rules

### 1. Idempotent constraints — never ADD CONSTRAINT IF NOT EXISTS

Postgres has no `ADD CONSTRAINT IF NOT EXISTS`; the statement is a syntax error. Check existence in a DO block:

```sql
do $$
begin
  if not exists (
    select 1 from pg_constraint
    where conname = 'profiles_birthchart_id_unique'
    and conrelid = 'public.profiles'::regclass
  ) then
    alter table public.profiles
    add constraint profiles_birthchart_id_unique unique (birthchart_id);
  end if;
end $$;
```

Check an existing constraint before editing it:

```sql
select conname, contype, pg_get_constraintdef(oid)
from pg_constraint
where conrelid = 'public.profiles'::regclass;
-- contype: 'p' primary key, 'f' foreign key, 'u' unique, 'c' check
```

### 2. Zero-downtime deploy: expand, then contract

Never rename or drop a column in the same deploy that removes its readers. Two deploys, in order:

1. **Expand:** add the new column (nullable, or with a default), add the new index with `CONCURRENTLY`, backfill in batches. Ship the app code that writes both columns and reads the new one.
2. **Contract (a later deploy):** drop the old column, drop the old index, remove the dual-write code.

For adding a `NOT NULL` column to a large table: add it nullable first, backfill in batches of ~1,000 rows, then add the constraint with `NOT VALID`, then `VALIDATE CONSTRAINT` (validation scans without blocking writes).

### 3. Indexes on live tables: CONCURRENTLY, always

```sql
create index concurrently orders_customer_id_idx on orders (customer_id);
```

A plain `create index` takes a write lock for the whole build. `CONCURRENTLY` takes longer but never blocks writes. Same for drops: `drop index concurrently`.

### 4. Keep transactions short

A transaction that waits on an HTTP call, a file, or a user holds its locks for the whole wait and blocks every other query on those rows.

Wrong:

```sql
begin;
select * from orders where id = 1 for update;  -- lock held
-- application calls a payment API (2-5 seconds): every other query on this row waits
update orders set status = 'paid' where id = 1;
commit;
```

Right: call the API outside the transaction, then hold the lock only for the update:

```sql
begin;
update orders
set status = 'paid', payment_id = $1
where id = $2 and status = 'pending'
returning *;
commit;  -- lock held for milliseconds
```

Cap runaway work: `set statement_timeout = '30s';` (or `set local statement_timeout = '5s';` per session).

### 5. Prevent deadlocks with consistent lock order

Two transactions that lock rows in different orders deadlock. Lock rows in one order first:

```sql
begin;
select * from accounts where id in (1, 2) order by id for update;
update accounts set balance = balance - 100 where id = 1;
update accounts set balance = balance + 100 where id = 2;
commit;
```

Or update all rows in a single statement, which acquires the locks atomically. Detect deadlocks in the logs with `select * from pg_stat_database where deadlocks > 0;` and `set log_lock_waits = on;`.

### 6. Queue pattern: SKIP LOCKED, never polling with plain FOR UPDATE

```sql
update jobs
set status = 'processing', worker_id = $1, started_at = now()
where id = (
  select id from jobs
  where status = 'pending'
  order by created_at
  limit 1
  for update skip locked
)
returning *;
```

Each worker claims a different row; no worker waits on another's lock.

### 7. Advisory locks for application-level coordination

When the lock is about a job, not a row, use an advisory lock instead of inventing a lock table:

```sql
select pg_advisory_lock(hashtext('daily_report'));
-- ... exclusive work ...
select pg_advisory_unlock(hashtext('daily_report'));

-- Non-blocking variant: returns true/false immediately
select pg_try_advisory_lock(hashtext('resource_name'));
```

### 8. Connection pooling for serverless (Vercel + Supabase)

Postgres connections cost 1–3 MB of RAM each. A serverless app that opens a connection per request exhausts the database under load.

- Use the Supavisor **transaction-mode pooler (port 6543)** from serverless code. Pool size rule: `(CPU cores * 2) + spindle_count` (4 cores → pool of ~10). 500 concurrent users then share 10 real connections.
- Session mode (port 5432) is for long-lived connections that need prepared statements or temp tables — not for serverless functions.
- In transaction mode, disable named prepared statements in the driver: Node `pg` → `{ prepare: false }`; Prisma → `pgbouncer=true` in the connection string. A named prepared statement fails on a pooled connection that did not prepare it.
- Set limits from resources, not from hope: `max_connections = 100` on 4 GB RAM, `work_mem` sized so `work_mem * max_connections` stays under 25% of RAM.
- Reclaim idle connections: `alter system set idle_in_transaction_session_timeout = '30s';` and `idle_session_timeout = '10min';` then `select pg_reload_conf();`. Watch usage with `select count(*), state from pg_stat_activity group by state;`.

## Return contract

Return to the coordinator:

- `migration:` the statements in apply order, one fenced `sql` block per step, each step marked idempotent or not. `CREATE INDEX` and `DROP INDEX` use `CONCURRENTLY`.
- `deploy_order:` expand steps vs contract steps, with the app-code change that sits between them named explicitly.
- `rollback:` the exact undo statement for each step.
- `pooling:` the connection settings (port, mode, pool size, driver flags) when the task involves serverless or connection errors.
- `lock_risks:` any step that takes a lock, the lock type, and how long it is expected to hold it.
