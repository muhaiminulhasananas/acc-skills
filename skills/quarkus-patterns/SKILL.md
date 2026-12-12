---
name: quarkus-patterns
description: Quarkus (3.x) backend architecture — CDI service layering, REST resources with DTO validation and exception mapping, Panache repositories and transactions, Camel messaging routes, async with CompletableFuture/virtual threads, caching, config, and health checks. Use when building or reviewing a Quarkus service, especially event-driven or Panache-backed.
---

# Quarkus Patterns

Quarkus rewards doing things the CDI way: constructor injection,
build-time wiring, and small beans with clear boundaries. Check the
project's Quarkus version and extension set first — APIs and defaults move
between LTS lines.

## Layering

- **Resource** (JAX-RS): HTTP concerns only — parse, validate, delegate,
  map result to response. No business rules, no direct entity exposure.
- **Service** (CDI `@ApplicationScoped`): business logic and transaction
  boundaries (`@Transactional` here, not on resources or repositories).
- **Repository** (Panache repository pattern): queries only. Prefer
  repository over active-record in larger codebases for testability;
  either way, keep query methods named by intent.
- **DTOs** at every boundary with Bean Validation annotations; map
  explicitly (or MapStruct) so entity changes don't silently alter the API.

Constructor injection over field injection: explicit dependencies,
testable without a container, no reflection surprises.

## REST and errors

- Consistent error shape via `ExceptionMapper` per exception family:
  validation → 400 with field errors, not-found → 404, conflict → 409,
  unexpected → 500 with a correlation id and no internals leaked.
- Pagination on every list endpoint (Panache `Page`), with a sane max
  page size. Sorting/filtering allowlists, never raw client strings into
  queries.
- Version the API deliberately; content negotiation and status codes are
  part of the contract.

## Data and transactions

- `@Transactional` on service methods that write; read-only paths marked
  as such where supported. Remember self-invocation bypasses the
  interceptor — split beans or accept the boundary.
- Parameterized queries always (Panache named/positional params); string
  concatenation into JPQL/native SQL is injection.
- Watch N+1 with lazy relations: fetch joins / entity graphs / DTO
  projections for list views. Check generated SQL in dev before blaming
  the database.
- Migrations via Flyway/Liquibase, run as a deliberate step; don't let
  Hibernate auto-DDL anywhere near production.

## Messaging with Camel (when present)

- Routes are integration plumbing: `from(...)` → transform/validate →
  bean/service call → publish. Business logic lives in beans the route
  invokes, so it's unit-testable without Camel.
- Direct (in-memory) routes for internal decoupling; broker routes
  (RabbitMQ/Kafka/etc.) with explicit error handling: dead-letter channel,
  redelivery policy with backoff, idempotent consumers (dedupe key) —
  at-least-once delivery is the assumption, not the exception.
- File routes: poll with move/failed directories, process idempotently,
  never delete input before successful handling.
- Propagate correlation ids through exchange headers into logs (MDC);
  structured logging with context beats string concatenation.

## Async and caching

- `CompletableFuture`/Mutiny Uni where the stack is reactive; virtual
  threads for blocking-style concurrency where supported. Don't block
  event-loop threads (Vert.x) with JDBC or sleeps — that's the classic
  Quarkus performance cliff. Know which thread model each endpoint uses.
- Cache with explicit TTL and invalidation story (`@CacheResult` etc.);
  cache stampede and stale-authz data are the usual regrets. Never cache
  per-user data under a shared key.

## Config and health

- Typed config (`@ConfigMapping`) over scattered `@ConfigProperty`;
  profiles (`%prod.`) for environment differences; secrets from env/vault,
  never committed properties files.
- Liveness vs readiness health checks: readiness includes real
  dependencies (DB, broker), liveness only proves the process lives —
  conflating them causes restart loops during dependency outages.

## Pitfalls

- Fat resources, entity-as-DTO, field injection everywhere.
- Transactions spanning remote calls; long transactions holding connections.
- Blocking the event loop; unbounded thread pools/futures.
- Native-image surprises: reflection-heavy libraries need registration —
  test the native build if you ship it.

## Verification gate

- [ ] Layers respected; DTOs validated; errors mapped consistently.
- [ ] Queries parameterized, paginated, N+1 checked in dev SQL logs.
- [ ] Messaging idempotent with DLQ/redelivery; correlation ids in logs.
- [ ] Config typed, secrets external, health checks split correctly.

## Reference files

Load the reference that matches the sub-task; the main skill above is the map, these carry the depth.

- `references/camel-config-health.md`
- `references/rest-data-transactions.md`
