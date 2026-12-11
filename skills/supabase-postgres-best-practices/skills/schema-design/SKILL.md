---
name: supabase-postgres-schema-design
description: Phase 1 of supabase-postgres-best-practices — design tables that can grow: column types, primary key strategy, constraints, naming, partitioning, and foreign key indexes. Use when creating a new table, adding columns, or reviewing a schema.
---

# Schema Design (Supabase Postgres, Phase 1)

Design the table once, correctly. A wrong type or a missing FK index costs a migration later; a wrong primary key costs a rebuild.

## Inputs

- The entities and their fields (names, what each field stores, which fields are looked up or filtered).
- Whether IDs are internal only or exposed to clients (exposed IDs change the PK choice).
- Expected row counts and growth (partitioning starts to matter past ~100M rows or for time-series data).

## Rules

### 1. Choose types by what the value is

Wrong:

```sql
create table users (
  id int,
  email varchar(255),
  created_at timestamp,
  is_active varchar(5),
  price varchar(20)
);
```

Right:

```sql
create table users (
  id bigint generated always as identity primary key,
  email text,
  created_at timestamptz,
  is_active boolean default true,
  price numeric(10,2)
);
```

- IDs: `bigint`, never `int` (2.1 billion overflows sooner than expected).
- Strings: `text`, never `varchar(n)` unless the length limit is itself the rule.
- Time: `timestamptz`, never `timestamp` (timezone-naive timestamps corrupt ordering across zones).
- Money: `numeric`, never `float` (float rounds money).
- Enums: `text` with a `check` constraint, or a created enum type.

### 2. Pick the primary key by distribution

- Single database, internal IDs: `bigint generated always as identity primary key` (8 bytes, sequential, SQL-standard). Never `serial`.
- Distributed system or IDs exposed to clients: UUIDv7 (time-ordered). Requires the `pg_uuidv7` extension: `create extension if not exists pg_uuidv7;` then `id uuid default uuid_generate_v7() primary key`.
- Never random UUIDv4 as a PK on a large table: random inserts fragment the index.

### 3. Name everything lowercase snake_case

Postgres folds unquoted identifiers to lowercase. A quoted `"userId"` demands quotes in every query forever and breaks ORMs and tools. Use `user_id`, `first_name`, `created_at`. If an inherited schema has mixed-case names, expose a view as a compatibility layer instead of quoting everywhere.

### 4. Index every foreign key column

Postgres does not index FKs. Without an index, JOINs on the FK and `ON DELETE CASCADE` both scan the whole table.

```sql
create table orders (
  id bigint generated always as identity primary key,
  customer_id bigint references customers(id) on delete cascade,
  total numeric(10,2)
);
create index orders_customer_id_idx on orders (customer_id);
```

Find FKs that lack an index (hand this to the user to run — this skill cannot run it):

```sql
select conrelid::regclass as table_name, a.attname as fk_column
from pg_constraint c
join pg_attribute a on a.attrelid = c.conrelid and a.attnum = any(c.conkey)
where c.contype = 'f'
  and not exists (
    select 1 from pg_index i
    where i.indrelid = c.conrelid and a.attnum = any(i.indkey)
  );
```

### 5. Partition only when the table earns it

Partition when: the table passes ~100M rows, it is time-series data queried by date, or old data must be dropped fast. Below that, partitioning adds planning overhead for no gain.

```sql
create table events (
  id bigint generated always as identity,
  created_at timestamptz not null,
  data jsonb
) partition by range (created_at);

create table events_2024_01 partition of events
  for values from ('2024-01-01') to ('2024-02-01');
```

Dropping a month becomes `drop table events_2024_01` (instant) instead of a `DELETE` that runs for hours.

### 6. Constraints belong in the database, not only in the app

Put `not null`, `unique`, `check`, and FK constraints on the table. Application validation is a convenience; the constraint is the guarantee. Adding a constraint to an existing table is a migration-safety job — hand it to the migrations phase (idempotent DO-block pattern), never write `ADD CONSTRAINT IF NOT EXISTS` (syntax error).

## Return contract

Return to the coordinator:

- `ddl:` the `create table` statements, one fenced `sql` block per table, in dependency order (referenced tables first).
- `fk_indexes:` one `create index` per FK column (with `CONCURRENTLY` when the table already has rows in production).
- `choices:` each non-obvious choice (PK type, a `text` vs enum call, a partition decision) with one line of reason.
- `open_questions:` anything the inputs did not settle (e.g. "is `shop_id` nullable for guest orders?"), each as a question, never a silent assumption.
