---
name: kotlin-exposed-patterns
description: JetBrains Exposed ORM patterns — DSL vs DAO, table definitions, transactions (including suspending), HikariCP pooling, Flyway migrations, repository layering, JSON columns, and testing. Use when building or reviewing Kotlin data access with Exposed.
---

# Kotlin Exposed Patterns

Pick DSL or DAO per use case, not per habit: DSL for explicit queries and
reporting, DAO for aggregate-style entity work. Mixing both on the same table
without a plan creates two sources of truth.

## Setup
- `Database.connect` over a HikariCP pool sized to the database's capacity;
  set pool timeouts and `transactionIsolation` deliberately. Register the
  database once at startup; tests use their own instance.
- Schema owned by Flyway migrations (versioned SQL), not
  `SchemaUtils.create` in production. Exposed table definitions must match
  migrations — add a startup/test check that catches drift.

## Tables and queries (DSL)
- Define tables as `object`s with typed columns, explicit lengths, defaults,
  indexes, and foreign keys with delete rules. Composite keys via
  `CompositeIdTable` where the domain truly has one.
- Queries: `selectAll().where { ... }`, joins named explicitly, projections
  (`select(columns)`) for read models instead of loading whole rows.
  Paginate with `limit`/`offset` plus stable `orderBy`; keyset pagination for
  deep pages. Batch inserts/updates (`batchInsert`) for bulk work.
- Beware N+1 in DAO traversal; use `with` eager loading or a DSL join.

## Transactions
- Every query runs in `transaction { }` (or `suspendTransaction` /
  `newSuspendedTransaction` in coroutine code — never block a dispatcher
  thread with a plain transaction doing IO).
- Keep transactions short; no network calls inside. Set isolation level where
  correctness needs it and handle serialization failures with bounded retry.
- Repository layer exposes domain types, hides Exposed rows/entities, and owns
  transaction boundaries so callers cannot half-commit.

## JSON columns
Use the JSON/JSONB column type with kotlinx.serialization, a versioned
payload shape, and a migration story for shape changes; index extracted paths
only when query patterns prove the need.

## Example
```kotlin
suspend fun recentOrders(customerId: Long, limit: Int): List<OrderSummary> =
    newSuspendedTransaction(Dispatchers.IO) {
        Orders.join(Customers, JoinType.INNER)
            .select(Orders.id, Orders.total, Customers.name)
            .where { Orders.customerId eq customerId }
            .orderBy(Orders.createdAt, SortOrder.DESC)
            .limit(limit)
            .map { OrderSummary(it[Orders.id].value, it[Orders.total], it[Customers.name]) }
    }
```

## Testing
Testcontainers with the production engine beats H2 (dialect, JSONB, locking
differ). Each test gets a clean schema via migrations; assert query behavior,
not Exposed internals. In-memory DB only for pure DSL-shape unit tests.

## Pitfalls
- Long transactions holding connections while awaiting user/network.
- `SchemaUtils.createMissingTablesAndColumns` silently diverging prod schema.
- Returning DAO entities outside their transaction (lazy refs explode).

## Verification gate
Migrations apply on empty DB and match table definitions; repository tests
pass on the real engine; no blocking transaction on coroutine dispatchers;
pool settings justified; list queries show bounded SQL via logging.

## Detailed reference index

The reference files below expand every topic of this skill with procedures,
worked examples, decision tables, edge cases and verification checklists.
Read the entry for the exact topic you are touching before improvising.

- [references/deep-01.md](references/deep-01.md)
- [references/deep-02.md](references/deep-02.md)
- [references/deep-03.md](references/deep-03.md)

- [references/core-depth.md](references/core-depth.md) — hand-written core depth: decision tables, worked examples, verification

### Topic coverage

- Kotlin Exposed Patterns
- When to Use
- How It Works
- Examples
- DSL Query
- DAO Entity Usage
- HikariCP Configuration
- Database Setup
- HikariCP Connection Pooling
- Flyway Migrations
- Migration Files
- Table Definitions
- DSL Style Tables
- Composite Tables
- DSL Queries
- Basic CRUD
- Advanced Queries
- Pagination
- Batch Operations
- DAO Pattern
- Entity Definitions
- DAO Operations
- Transactions
- Suspend Transaction Support
- Transaction Isolation
- Repository Pattern
- Interface Definition
- Exposed Implementation
- JSON Columns
- JSONB with kotlinx.serialization
- Testing with Exposed
- In-Memory Database for Tests
- Gradle Dependencies
- Quick Reference: Exposed Patterns
