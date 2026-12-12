---
name: jpa-patterns
description: JPA/Hibernate in Spring Boot — entity design, relationship mapping, N+1 prevention, transaction boundaries, pagination, indexing, connection pooling, caching, and migrations. Use when designing entities or fixing slow queries, lazy-loading errors, or transaction problems.
---

# JPA / Hibernate Patterns

Most JPA pain is predictable: N+1 queries, oversized transactions, and
entities used as API DTOs. Design against those three first.

## Entity design
- Surrogate `@Id` with a sane generator; implement `equals`/`hashCode` on a
  stable business key or id carefully (transient entities must not collide).
- Prefer `FetchType.LAZY` everywhere; eager fetching is an explicit, justified
  exception. Never expose entities directly from controllers — map to DTOs so
  lazy loading and serialization do not leak into the web layer.
- `@Version` for optimistic locking on concurrently edited aggregates.
- Audit fields via `@CreatedDate`/`@LastModifiedDate` or Hibernate Envers when
  history is a requirement, not by default.

## Relationships and N+1
- Own the foreign key on the many side; use `mappedBy` on the inverse side;
  cascade only where lifecycle truly follows the parent (orphan removal for
  true compositions).
- Kill N+1 with fetch joins, `@EntityGraph`, or batch fetching
  (`@BatchSize` / `hibernate.default_batch_fetch_size`) — chosen per query,
  not globally eager. Prove it: enable SQL logging or statistics in tests and
  assert query counts for list endpoints.
- Beware multiple bag fetches (`MultipleBagFetchException`): fetch one
  collection per query or use `Set` + separate queries.

## Queries and pagination
- Derived query methods for simple cases; JPQL/Criteria for joins and
  projections; native SQL only with a comment why. Project DTOs for read
  models instead of loading full graphs.
- Paginate with `Pageable` + stable sort (unique tiebreaker); for large/deep
  paging use keyset (seek) pagination. Never paginate a fetch-joined
  collection in memory — Hibernate warns and performance collapses.
- Index foreign keys and columns used in `WHERE`/`ORDER BY` of hot queries;
  verify with `EXPLAIN` on realistic data volumes.

## Transactions and pooling
- `@Transactional` on service methods, read-only for queries; keep
  transactions short, no remote calls inside. Understand self-invocation
  bypassing the proxy. Choose isolation deliberately; default is usually fine.
- HikariCP: pool size from database capacity and instance count, not CPU
  folklore; set timeouts, leak detection in staging. A bigger pool than the
  DB can serve just moves the queue.
- Second-level/query cache only with measured need and invalidation plan.

## Migrations and tests
- Flyway/Liquibase own schema; `ddl-auto=validate` (never `update`) outside
  throwaway dev. Migrations are append-only once merged.
- Test data access with Testcontainers against the real database engine;
  H2 hides dialect and locking bugs.

## Example
```java
@EntityGraph(attributePaths = "lines")
Page<Order> findByCustomerId(Long customerId, Pageable pageable);
```
One query for orders + lines, paginated safely because `lines` is fetched via
graph with a single collection — verify SQL count in the test.

## Pitfalls
- `LazyInitializationException` "fixed" by Open-EntityManager-In-View instead
  of fetching properly.
- Bidirectional associations without syncing both sides.
- `CascadeType.ALL` on shared reference data (deleting a category deletes
  products).

## Verification gate
SQL logging shows bounded query counts on list endpoints; migrations apply
cleanly on an empty DB and validate against entities; integration tests on
the real engine pass; no entity returned from controllers; pool/timeout
settings reviewed against DB limits.

Deep dive: [references/deep-dive.md](references/deep-dive.md) — detail checklist, worked examples, decision tables, verification.
