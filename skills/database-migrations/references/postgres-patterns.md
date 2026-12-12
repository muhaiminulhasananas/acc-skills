# PostgreSQL migration patterns in depth

## Lock awareness first

Most DDL takes `ACCESS EXCLUSIVE` briefly; the danger is queueing: a DDL
statement waiting for its lock blocks every later query on the table
behind it. Set a short `lock_timeout` (e.g. `SET lock_timeout = '2s'`)
and retry, rather than letting a migration stall production traffic.
Know which operations rewrite the table (changing column type, adding a
column with a volatile default on old versions) versus metadata-only
changes (adding a nullable column, adding a column with a constant
default on PG 11+).

## Adding a column safely

```sql
-- Nullable or constant-default: metadata-only, fast on PG 11+
ALTER TABLE users ADD COLUMN avatar_url text;
ALTER TABLE users ADD COLUMN is_active boolean NOT NULL DEFAULT true;

-- Volatile default (clock_timestamp(), random()): rewrites / per-row eval
-- Add nullable, backfill in batches, then set default + NOT NULL.
ALTER TABLE users ADD COLUMN sampled_at timestamptz;
ALTER TABLE users ALTER COLUMN sampled_at SET DEFAULT clock_timestamp();
```

NOT NULL on an existing column without a default fails if rows exist and
scans to verify. Safe sequence: add nullable → backfill batched → add
`CHECK (col IS NOT NULL) NOT VALID` → `VALIDATE CONSTRAINT` (scans with a
weaker lock) → `SET NOT NULL` (PG 12+ uses the validated check to skip
the scan) → drop the check constraint.

## Indexes without downtime

```sql
-- Blocks writes for the whole build on a busy table:
-- CREATE INDEX idx_users_email ON users (email);

CREATE INDEX CONCURRENTLY idx_users_email ON users (email);
```

- `CONCURRENTLY` cannot run inside a transaction block — migration tools
  need their no-transaction mode for this statement (Django
  `atomic = False`, golang-migrate separate file, Prisma custom SQL).
- A failed concurrent build leaves an `INVALID` index: drop it
  (`DROP INDEX CONCURRENTLY`) and retry; check `pg_index.indisvalid`.
- Unique index concurrently first, then attach as constraint:
  `ALTER TABLE … ADD CONSTRAINT … UNIQUE USING INDEX …`.
- Foreign keys: add `NOT VALID`, then `VALIDATE CONSTRAINT` separately to
  avoid a long lock + scan in one step. Same for CHECK constraints.
- Partial indexes (`WHERE avatar_url IS NOT NULL`) and expression indexes
  must match query predicates exactly to be used.

## Renaming a column: expand → migrate → contract

A direct `RENAME COLUMN` breaks every running old-code instance instantly.
Zero-downtime sequence across deploys:

1. **Expand**: add new column `display_name`; deploy code that writes both
   `username` and `display_name`, reads `username` (fallback new).
   Optionally a trigger keeps them in sync during transition:
   `BEFORE INSERT OR UPDATE` copying whichever changed.
2. **Backfill**: batched `UPDATE users SET display_name = username WHERE
   id BETWEEN … AND display_name IS NULL`, throttled, resumable.
3. **Switch reads**: deploy code reading `display_name`, still writing
   both. Verify counts: `SELECT count(*) FROM users WHERE display_name
   IS DISTINCT FROM username` → 0.
4. **Contract**: deploy code writing only `display_name`; then
   `ALTER TABLE users DROP COLUMN username` in a later migration, after
   confirming no old instances remain.

Same shape for renaming tables (view/dual-write), changing types
(new column, dual-write, backfill, swap), and splitting/merging columns.

## Removing a column safely

Deploy code that no longer reads/writes the column first; wait a full
deploy cycle; then drop. Dropping is metadata-only and fast, but the
space returns only via vacuum/rewrite, and any forgotten reader (cron,
report, replica consumer) breaks at drop time, not before. Check
`pg_stat_user_tables` and application logs for references; consider
renaming to `deprecated_<name>` for one cycle as a tripwire before the
actual drop.

## Large data migrations / backfills

```sql
-- Batched, idempotent, resumable by primary-key range
UPDATE users SET display_name = username
WHERE id >= $1 AND id < $2 AND display_name IS NULL;
```

- Batch 1k–10k rows per statement, commit between batches, sleep briefly
  to let replication catch up; watch replica lag and stop if it grows.
- Idempotent predicates (`WHERE display_name IS NULL`) make reruns safe.
- Avoid one giant transaction: it bloats WAL, blocks vacuum, and cannot
  resume. Avoid `UPDATE` without a PK-range bound on huge tables
  (sequential scan + lock contention).
- Backfill in the migration tool's data-migration mechanism or a
  background job; schema migration files should stay fast and lock-light.
- For type changes on huge tables, consider `pg_repack` / logical
  replication cutover instead of in-place rewrite.

## Worked timeline (rename, three deploys)

Day 0: migration adds `display_name` + sync trigger; deploy dual-write
code. Day 0–1: backfill batches; reconciliation query → 0 mismatches.
Day 1: deploy read-new code; monitor errors. Day 3: deploy write-new-only
code; migration drops trigger and `username`. Rollback at each step =
redeploy previous code; schema stays compatible until the final drop,
which is why the drop is its own last step.
