---
name: supabase-postgres-query-review
description: Phase 5 of supabase-postgres-best-practices — review and fix how the app reads and writes data: N+1 queries, batching, pagination, upserts, EXPLAIN diagnosis, and statistics maintenance. Use when reviewing application queries, when a page loads slowly, or when diagnosing a slow query with an EXPLAIN plan.
---

# Query Review (Supabase Postgres, Phase 5)

Most slow apps are not missing an index — they are making 101 queries where one would do. This phase fixes the access pattern first, then reads the plan.

## Inputs

- The application queries (SQL text or the ORM calls that generate them) and the page or job they serve.
- A pasted `EXPLAIN ANALYZE` plan when one exists.
- Row counts and growth for the tables involved.

## Rules

### 1. Kill N+1 with one batch query

One query for the list, then one query per item in a loop, is 101 round trips. Collect the IDs and fetch once:

```sql
-- Instead of: select * from orders where user_id = 1; (×100)
select * from orders where user_id = any(array[1, 2, 3, ...]);

-- Or join once:
select u.id, u.name, o.*
from users u
left join orders o on o.user_id = u.id
where u.active = true;

-- With a parameter: select * from orders where user_id = any($1::bigint[]);
```

### 2. Batch inserts; COPY for bulk loads

```sql
insert into events (user_id, action) values
  (1, 'click'),
  (1, 'view'),
  (2, 'click');
-- Up to ~1000 rows per statement: one round trip instead of one per row.

-- For large imports, COPY is fastest:
copy events (user_id, action, created_at) from stdin with (format csv);
```

### 3. Cursor pagination, never OFFSET

`OFFSET` scans every skipped row, so page 10,000 scans 200,000 rows. A cursor on the sort key is O(1) at any depth.

```sql
-- Page 1
select * from products order by id limit 20;
-- Page 2, using the last id seen (20):
select * from products where id > 20 order by id limit 20;

-- Multi-column sort: the cursor must include every sort column
select * from products
where (created_at, id) > ('2024-01-15 10:00:00', 12345)
order by created_at, id
limit 20;
```

### 4. Upsert atomically — never check-then-insert

Two requests that check simultaneously both insert, and one fails with a duplicate-key error. One statement removes the race:

```sql
insert into settings (user_id, key, value)
values (123, 'theme', 'dark')
on conflict (user_id, key)
do update set value = excluded.value, updated_at = now()
returning *;

-- Insert only when absent, without updating:
insert into page_views (page_id, user_id)
values (1, 123)
on conflict (page_id, user_id) do nothing;
```

### 5. Read the plan before guessing

Run this and read the lines (hand it to the user to run — this skill cannot run it):

```sql
explain (analyze, buffers, format text)
select * from orders where customer_id = 123 and status = 'pending';
```

What each line means:

- `Seq Scan` on a large table → missing index (indexing phase).
- `Rows Removed by Filter` in the thousands → poor selectivity or a missing index.
- `Buffers: read >> hit` → data is not cached; memory or index problem.
- `Nested Loop` with high loop counts → the join strategy is wrong for the row counts.
- `Sort Method: external merge` → `work_mem` is too low for the sort.

Never name a cause the plan does not show. When no plan was pasted, the cause is unconfirmed — say so and give the `EXPLAIN ANALYZE` statement above.

### 6. Find the worst queries with pg_stat_statements

```sql
create extension if not exists pg_stat_statements;

-- Slowest by total time
select calls, round(total_exec_time::numeric, 2) as total_time_ms,
       round(mean_exec_time::numeric, 2) as mean_time_ms, query
from pg_stat_statements
order by total_exec_time desc
limit 10;

-- Most frequent
select calls, query from pg_stat_statements order by calls desc limit 10;

-- Reset after an optimization round
select pg_stat_statements_reset();
```

### 7. Keep statistics fresh — VACUUM and ANALYZE

Stale statistics make the planner choose a sequential scan for a table that has grown to 1M rows. Analyze after large data changes; tune autovacuum for high-churn tables.

```sql
analyze orders;
analyze orders (status, created_at);

-- When was each table last analyzed?
select relname, last_vacuum, last_autovacuum, last_analyze, last_autoanalyze
from pg_stat_user_tables
order by last_analyze nulls first;

-- High-churn table: vacuum at 5% dead tuples instead of the 20% default
alter table orders set (
  autovacuum_vacuum_scale_factor = 0.05,
  autovacuum_analyze_scale_factor = 0.02
);
```

## Return contract

Return to the coordinator:

- `findings:` ranked CRITICAL / HIGH / MEDIUM. Each finding quotes the offending query or plan line, names the rule, and gives the corrected SQL.
- `rewrites:` the corrected queries, one fenced `sql` block each, in the order the app should apply them.
- `diagnosis:` the plan lines read and what each one proved — or "no plan provided; cause unconfirmed" with the exact `EXPLAIN ANALYZE` statement to run.
- `monitoring:` the `pg_stat_statements` / `ANALYZE` statements to run after the fix, so the improvement is measured rather than assumed.
