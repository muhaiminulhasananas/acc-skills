# Core depth: Exposed in production

## DSL vs DAO, decided per aggregate

DSL gives explicit, composable queries and predictable SQL — default
for reporting, joins, aggregates and anything performance-sensitive.
DAO entities give object-graph convenience for simple CRUD aggregates.
Mixing both on the same aggregate invites two mental models of the
same rows; pick one per aggregate and be consistent. Table objects
are the schema contract: typed columns, explicit nullability,
constraints and indexes declared beside the columns they protect.

## Transactions and coroutines

Every query runs inside a transaction; with coroutines use
`newSuspendedTransaction` so the transaction follows the coroutine
context instead of a thread. Keep transactions short, never hold one
across network calls, and choose isolation deliberately
(READ_COMMITTED default; SERIALIZABLE only where anomalies are proven,
with retry on serialization failure). Repository interfaces hide
Exposed types from the domain layer so tests can fake persistence.

## Pooling and migrations

HikariCP: size the pool from database capacity and workload, not
defaults — a common start is cores×2 + spindles for the DB, then
measure wait time. Set connection timeout, max lifetime below the
database/firewall idle timeout, and leak detection in development.
Schema changes ship as versioned Flyway migrations (`V1__...sql`),
forward-only, tested against empty and populated databases; Exposed
`SchemaUtils` is for tests and bootstrapping, not production DDL.

## Query patterns that scale

Parameterised predicates only; `batchInsert` for bulk loads; paging
with limit/offset for small sets and keyset pagination for large or
fast-changing ones; aggregates (`count`, `sum`, `avg`) in SQL, not in
memory; joins explicit (`innerJoin`/`leftJoin`) with indexes on join
and filter columns. JSON/JSONB columns via kotlinx.serialization for
genuinely schemaless payloads, with the queryable fields promoted to
real columns.

## Testing

In-memory database for fast unit tests with the same table
definitions, plus a smaller set of tests against the real engine
(Testcontainers) for dialect-specific behaviour (JSONB, timestamptz,
isolation). Seed through the same DSL the app uses so fixtures cannot
drift from the schema.

## Verification

- [ ] No query executes outside a transaction boundary.
- [ ] Migrations apply cleanly to empty and populated databases.
- [ ] Hot queries show index usage in EXPLAIN.
- [ ] Pool metrics show no connection-wait saturation under load test.
- [ ] Rollback test leaves no partial writes.
