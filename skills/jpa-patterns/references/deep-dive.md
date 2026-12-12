# JPA/Hibernate deep dive: entities, fetching, pooling, tuning

## Detail checklist (all must be handled)

1. Activate: entity/table mapping design; `@OneToMany`/`@ManyToOne`/
   `@ManyToMany` relationships; N+1, fetch strategy, projection work;
   transactions, auditing, soft deletes; pagination/sorting/custom
   repository methods; HikariCP pooling; second-level cache decisions.
2. Entity design: surrogate id + generator, column constraints, string
   enums, audit timestamps, indexes declared with the table.
3. Relationships lazy by default; fetch joins/graphs per query; DTO
   projections for read paths; cascade/orphan-removal only for true
   composition.
4. Repositories: derived queries, JPQL with `Pageable`, interface
   projections for lightweight reads.
5. Transactions on services, read-only for reads, propagation chosen,
   long-running transactions avoided, no remote calls inside.
6. Pagination offset and keyset forms with stable ordering.
7. Indexing for filters/foreign keys/composites matching query patterns;
   project needed columns; batch writes.
8. HikariCP sizing/timeouts from DB capacity; PostgreSQL LOB property.
9. Caching: first-level per EntityManager; second-level only measured.
10. Migrations via Flyway/Liquibase, never Hibernate auto-DDL in prod.
11. Testing on the real engine with SQL visibility.

## Entity shape (illustrative market aggregate)

`@Entity @Table(name="markets", indexes=@Index(name="idx_markets_slug",
columnList="slug", unique=true))`, `@EntityListeners
(AuditingEntityListener.class)` with `@EnableJpaAuditing` config.
`@Id @GeneratedValue(IDENTITY) Long id`; `@Column(nullable=false,
length=200) name`; slug unique, length 120; `@Enumerated(EnumType.STRING)
status` defaulting ACTIVE (never ORDINAL — reordering constants corrupts
data); `@CreatedDate`/`@LastModifiedDate Instant` audit fields. Add
`@Version` where concurrent edits are real. Equals/hashCode on a stable
business key or carefully on id — transient entities must not collide.

Relationships: `@OneToMany(mappedBy="market", cascade=ALL,
orphanRemoval=true) List<PositionEntity>` only because positions' lifecycle
is the market's. Fetch explicitly: `select m from MarketEntity m left join
fetch m.positions where m.id = :id`. Beware `MultipleBagFetchException`
fetching two List collections; use Set, separate queries, or batch fetching
(`@BatchSize` / `hibernate.default_batch_fetch_size`). Never fix
`LazyInitializationException` with Open-EntityManager-In-View.

## Repositories, transactions, pagination

`JpaRepository<MarketEntity, Long>` with `findBySlug`, JPQL
`findByStatus(status, pageable)` returning `Page`, and projection
interface `MarketSummary { getId(); getName(); getStatus(); }` via
`findAllBy(Pageable)` so list endpoints never load full graphs. Service
methods `@Transactional`, reads `@Transactional(readOnly=true)`; remember
self-invocation bypasses the proxy. Update flow: load or throw
`EntityNotFoundException`, mutate managed entity, return DTO — dirty
checking writes; no explicit save needed inside the transaction.

Offset paging: `PageRequest.of(page, size, Sort.by("createdAt")
.descending())` plus a unique tiebreaker. Deep/keyset paging: JPQL with
`id > :lastId` and matching order — constant cost at any depth. Never
paginate a fetch-joined collection in memory (Hibernate warns; heap and
latency collapse).

## Performance, pooling, caching

Indexes on hot filters (`status`, `slug`, foreign keys) and composites
matching query shape (`status, created_at`); verify with `EXPLAIN` at
realistic volume; avoid `select *`. Batch writes with `saveAll` +
`hibernate.jdbc.batch_size` (and ordered inserts/updates). HikariCP
starting point, then tune to DB capacity × instance count:
`maximum-pool-size=20`, `minimum-idle=5`, `connection-timeout=30000`,
`validation-timeout=5000`; PostgreSQL LOBs may need
`hibernate.jdbc.lob.non_contextual_creation=true`. First-level cache lives
per EntityManager — do not carry entities across transactions. Second-level
cache only for read-heavy, rarely-changing data with a validated eviction
strategy; a stale cache is a correctness bug with good latency.

## Migrations and tests

Flyway/Liquibase own schema; `ddl-auto=validate` outside throwaway dev;
migrations idempotent/additive, column drops planned across releases
(expand→migrate→contract). Test with `@DataJpaTest` + Testcontainers on the
production engine — H2 hides dialect/locking bugs. Assert SQL efficiency:
`logging.level.org.hibernate.SQL=DEBUG`,
`org.hibernate.orm.jdbc.bind=TRACE` for parameters in dev, and query-count
assertions on list endpoints in tests. Keep entities lean, queries
intentional, transactions short.
