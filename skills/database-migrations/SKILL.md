---
name: database-migrations
description: Plan and write safe, reversible database migrations — expand-and-contract renames, concurrent index builds, batched backfills, lock-aware DDL — across PostgreSQL, Prisma, Drizzle, Kysely, Django, and golang-migrate. Use when adding or renaming columns, indexing large tables, backfilling data, or preparing a zero-downtime deploy.
---

# Database Migrations

A migration is production surgery: schema and data change while old and new app code both keep working, and every step can stop or undo without a restore-from-backup story.

## Principles

1. **Expand → migrate → contract.** Add new shape, move data/code, remove old shape in a later release. Never rename/drop in the deploy that introduces the replacement.
2. **Forward-only in production.** Rollback means redeploying the previous app, which works only if the schema stayed backward compatible. Write down-migrations for dev/test; design so prod never needs them.
3. **Mind locks and rewrites.** Know for your DB version which DDL takes a long exclusive lock or rewrites the table.
4. **Backfill in batches** by primary-key range: idempotent, resumable, throttled for replication lag.
5. **One concern per migration** — schema, backfill, constraint tightening are separate steps.

## Safety checklist

- [ ] Old app runs on new schema; new app runs on old schema.
- [ ] Lock duration estimated on a production-sized copy.
- [ ] Backfill batched, idempotent, with a progress query.
- [ ] Constraints added `NOT VALID`, validated after backfill (Postgres).
- [ ] Rollback/forward-fix path written before starting.
- [ ] Backup restore tested recently, not assumed.

## PostgreSQL patterns

**Add a column.** Nullable, or constant default (PG 11+ avoids rewrite). Volatile defaults (`now()`, `random()`) rewrite — add nullable, backfill, then set default.

```sql
ALTER TABLE orders ADD COLUMN discount_cents integer;
ALTER TABLE orders ADD COLUMN is_paid boolean NOT NULL DEFAULT false;
```

**Index without blocking writes:** `CREATE INDEX CONCURRENTLY ...` — cannot run in a transaction block (tools need a non-transactional flag); a failed build leaves an INVALID index to drop and retry.

**Rename (expand-and-contract).** Add new column → deploy dual-write (both columns atomically, read new with fallback) → only then backfill with a reconciliation predicate `WHERE display_name IS DISTINCT FROM username` (a NULL-only backfill cannot repair rows old writers updated after an early pass) → verify zero mismatches → later release drops the old column. Backfilling before dual-write is live guarantees stale values. See `examples/rename-reconciliation.sql`.

**Remove a column.** Stop using it in code, deploy, wait a release, then drop.

**Constraints:** add `CHECK ... NOT VALID`, fix violating rows, `VALIDATE CONSTRAINT` — validation then avoids blocking writes.

## Tool notes

- **Prisma** — review generated SQL before commit; hand-edit for concurrent indexes/expand-contract. `db push` is dev-only.
- **Drizzle** — read generated SQL like a reviewer; custom SQL in its own migration. Never push schema straight to prod.
- **Kysely** — honest `up`/`down`, test down in CI, check migrator status in deploys.
- **Django** — data migrations via `RunPython` with historical models, never live models; `AddIndexConcurrently` / `SeparateDatabaseAndState` for manual DB steps.
- **golang-migrate** — paired, numbered, immutable once merged; resolve dirty state by inspecting what applied before any `force`.

Merged migrations are immutable everywhere: fix forward with a new migration.

## Zero-downtime rename timeline

| Release | Schema | Code |
|---|---|---|
| 1 | add new column | dual-write, read old |
| 2 | backfill + reconcile | read new, dual-write |
| 3 | — | new column only |
| 4 | drop old column | — |

## Verification gate

Applies cleanly to a prod-sized snapshot; app tests pass on pre- and post-migration schema; mismatch query returns zero and rerunning a batch changes zero rows; lock waits within budget (check `pg_stat_activity` for hostage transactions); indexes VALID, constraints validated.

## Pitfalls

`NOT NULL` without default on populated table · volatile-default rewrite · concurrent index inside a transaction · one giant UPDATE backfill (locks, WAL, lag) · editing applied migrations · trusting generated SQL unread.

## Reference files

Load the reference that matches the sub-task; the main skill above is the map, these carry the depth.

- `examples/expand-contract-demo.sql`
- `examples/rename-reconciliation.sql`
- `references/postgres-patterns.md`
- `references/tool-workflows.md`
