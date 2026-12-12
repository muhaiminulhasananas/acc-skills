---
name: prisma-patterns
description: Prisma ORM patterns for TypeScript backends — schema and ID design, select vs include, transactions, cursor pagination, soft delete, error-code translation, serverless connection limits, and traps like updateMany returning a count, @updatedAt skipping bulk writes, and migrate dev resetting a database. Use when writing Prisma schemas/queries or debugging migrations, transactions, or connection exhaustion.
---

# Prisma Patterns

First, check the installed version (`npx prisma --version`) and how the
client is constructed in this repo: newer setups may require a driver
adapter and keep the datasource URL in config rather than the schema.
Match the repo; don't paste patterns from a different major version.

## Schema decisions

- IDs: sortable string IDs (cuid-style) as the default for public rows;
  autoincrement for internal join/audit tables; plain random UUIDs scatter
  B-tree inserts on write-heavy tables.
- Index foreign keys and every column used in `where`/`orderBy`; `@unique`
  already creates an index. Composite indexes follow query shape
  (equality first, then sort/range).
- Add `deletedAt DateTime?` up front if soft delete is foreseeable —
  retrofitting it on a live table costs a migration and a query audit.
- `@updatedAt` only fires on single-record `update`/`upsert` (see traps).

## Query shape

- `select` an explicit field list on hot paths and anything API-facing;
  `include` when you genuinely need most scalars plus a relation. Never
  return a raw entity from an API — map to a DTO so `passwordHash`,
  `deletedAt`, and future columns don't leak by default.
- Kill N+1 by loading relations in the query, not in a loop. Relation-join
  loading can explode rows on large 1:N includes; benchmark join vs
  separate queries when a parent can have many children.
- Cursor pagination for feeds/large sets: order by `(createdAt, id)` (the
  unique tiebreaker keeps pages stable), fetch `limit + 1` to detect a
  next page without a count query. Offset only for jump-to-page admin UIs.

## Transactions

- Independent writes → array form (one batch). Later step needs an earlier
  result → interactive form, and inside it use only the `tx` client.
- External calls (email, HTTP, queues) never belong inside a transaction:
  they hold connections and blow the default interactive timeout (~5s),
  surfacing as "transaction already closed". Do the external work after
  commit, or record an outbox row inside and process it after.
- Raise the timeout only for genuinely long bulk work, with a reason.

## Client lifecycle and serverless

One `PrismaClient` per process — each instance owns a pool. Cache it on
`globalThis` in dev to survive hot reload. In serverless, cap connections
per instance (often 1) and put a real pooler (PgBouncer / provider pooler)
in front; hundreds of lambdas × default pool = exhausted database. Put
pool parameters in the connection URL rather than string-appending them.

## Traps that bite

- `updateMany`/`deleteMany` return `{ count }`, never records. Need the
  rows? Capture IDs first, write, then fetch by ID.
- `updateMany` skips `@updatedAt`: set `updatedAt: new Date()` yourself.
- `deleteMany()` with no `where` wipes the table. Always scope it.
- Soft-deleted rows still exist: `findUniqueOrThrow({ where: { id } })`
  happily returns them, and adding `deletedAt: null` breaks the unique
  where type. Use `findFirstOrThrow({ where: { id, deletedAt: null } })`,
  and filter `deletedAt: null` explicitly everywhere (hidden middleware
  filtering is hard to debug and easy to bypass).
- `migrate dev` can prompt to reset the database on drift — local solo dev
  only. CI/staging/production use `migrate deploy`. Check drift read-only
  with `migrate diff` instead of experimenting on a shared database.
- Never edit an applied migration: checksums make every environment that
  ran the original fail. Write a new migration.
- Breaking changes (new `NOT NULL`, renames) go expand → backfill →
  contract across deploys, not in one step.

## Errors

Catch known request errors at the service boundary and translate:
`P2002` unique violation → conflict, `P2025` not found, `P2003` foreign-key
violation → bad request. Never expose raw Prisma messages to API clients.

## Verification gate

- [ ] Version/adapter setup matches the repo; client is a singleton.
- [ ] Queries select explicit fields; DTOs at API boundaries; no loop N+1.
- [ ] Transactions contain no external calls; bulk-write traps handled.
- [ ] Migration path uses `deploy` outside local dev; expand/contract for
      breaking changes; rollback or forward-fix stated.
