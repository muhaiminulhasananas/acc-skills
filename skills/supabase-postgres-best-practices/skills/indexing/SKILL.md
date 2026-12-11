---
name: supabase-postgres-indexing
description: Phase 2 of supabase-postgres-best-practices — choose and write indexes: missing indexes, composite, covering, partial, index types, JSONB, and full-text search. Use when a query is slow, when designing indexes for a new table, or when reviewing an existing index set.
---

# Indexing (Supabase Postgres, Phase 2)

An index is the difference between a 450 ms sequential scan and an 8 ms index scan. The rules below decide which index, in which order, and when no index is the right answer (a table under ~10k rows rarely needs one beyond its PK).

## Inputs

- The slow query (full text) and, when available, its pasted `EXPLAIN ANALYZE` output.
- The table DDL and existing indexes.
- Which columns appear in `WHERE`, `JOIN ... ON`, and `ORDER BY`.

## Rules

### 1. Index WHERE and JOIN columns first

A query filtering on an unindexed column scans the whole table. The fix is one index on the filtered column; for a JOIN, index the FK side.

```sql
create index concurrently orders_customer_id_idx on orders (customer_id);
```

On a live table, `CONCURRENTLY` is mandatory — a plain `create index` locks writes for the entire build.

### 2. Composite indexes: equality columns first, range columns last

Two separate single-column indexes force a bitmap combination. One composite index serves the query directly.

```sql
create index concurrently orders_status_created_idx on orders (status, created_at);
-- Serves: WHERE status = 'pending'
-- Serves: WHERE status = 'pending' AND created_at > '2024-01-01'
-- Does NOT serve: WHERE created_at > '2024-01-01' (leftmost-prefix rule)
```

### 3. Covering indexes: INCLUDE columns you SELECT but never filter on

```sql
create index concurrently users_email_idx on users (email) include (name, created_at);
-- select email, name, created_at from users where email = 'a@b.com';
-- becomes an index-only scan: no heap fetch at all.
```

### 4. Partial indexes: index the rows the query touches

When a query always filters on the same condition, index only those rows. Smaller index, faster writes, faster reads.

```sql
create index concurrently orders_pending_idx on orders (created_at)
where status = 'pending';

create index concurrently products_sku_idx on products (sku)
where sku is not null;
```

The partial index only helps when the query's `WHERE` matches the index predicate exactly.

### 5. Choose the index type by operator, not by habit

| Query pattern | Index type |
|---|---|
| `=`, `<`, `>`, `BETWEEN`, `IN`, `IS NULL` | B-tree (default) |
| JSONB containment `@>`, `?`, arrays, full-text search | GIN |
| Geometric data, ranges, nearest-neighbour (KNN) | GiST |
| Huge time-series tables, range scans on a mostly-ordered column | BRIN (10–100x smaller) |
| Equality-only lookups | Hash (marginally faster than B-tree for `=`) |

```sql
create index concurrently products_attrs_gin on products using gin (attributes);
-- Serves: where attributes @> '{"color": "red"}'

create index concurrently events_time_brin on events using brin (created_at);
```

For JSONB, pick the operator class: `jsonb_ops` (default, supports all operators, larger) vs `jsonb_path_ops` (only `@>`, 2–3x smaller). For a single-key lookup, an expression index is cheaper than a full GIN index:

```sql
create index concurrently products_brand_idx on products ((attributes->>'brand'));
```

### 6. Full-text search: tsvector, never LIKE

`LIKE '%word%'` cannot use an index. A generated `tsvector` column with a GIN index is orders of magnitude faster and adds ranking.

```sql
alter table articles add column search_vector tsvector
  generated always as (to_tsvector('english', coalesce(title,'') || ' ' || coalesce(content,''))) stored;

create index concurrently articles_search_idx on articles using gin (search_vector);

select *, ts_rank(search_vector, query) as rank
from articles, to_tsquery('english', 'postgresql & performance') query
where search_vector @@ query
order by rank desc;
```

## Return contract

Return to the coordinator:

- `indexes:` each `create index concurrently` statement, one per line, with the query it serves quoted next to it.
- `dropped:` any existing index that is redundant (e.g. a single-column index fully covered by a new composite with the same leftmost column), with its `drop index concurrently` statement.
- `evidence:` the `EXPLAIN` line that proves the problem (`Seq Scan`, `Rows Removed by Filter`), quoted from the user's pasted plan — or the statement "no plan provided; cause unconfirmed" when no plan was pasted.
- `not_indexed:` columns deliberately left unindexed, with one line of reason each.
