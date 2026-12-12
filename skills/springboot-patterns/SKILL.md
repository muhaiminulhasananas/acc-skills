---
name: springboot-patterns
description: Design and review Spring Boot backends — layered architecture, REST endpoints with validation and ProblemDetail errors, transactions, Spring Data access without N+1 traps, caching, async work, and observability. Use when building or refactoring a Java Spring Boot service or API.
---

# Spring Boot Patterns

Spring Boot rewards boring structure: thin controllers, services that own
transactions and rules, repositories that only fetch and store, and errors
shaped in one place. Most production pain comes from violating those seams —
logic in controllers, transactions spanning network calls, entities leaking
into API responses, and queries that work in tests and melt under load.

## Layering

```text
Controller  HTTP concerns only: parse, validate shape, map to DTOs, status codes
Service     business rules, transaction boundaries, orchestration
Repository  persistence only; no business decisions
Domain/DTO  records for requests/responses; entities never serialized directly
```

Constructor injection everywhere; field injection hides dependencies and
breaks plain unit tests. Keep packages by feature (`orders/`, `billing/`)
rather than by layer once the service grows past a handful of classes.

## REST endpoints

```java
@RestController
@RequestMapping("/api/orders")
class OrderController {
  private final OrderService orders;

  OrderController(OrderService orders) { this.orders = orders; }

  @GetMapping
  Page<OrderSummary> list(@PageableDefault(size = 20) Pageable page) {
    return orders.list(page);
  }

  @PostMapping
  ResponseEntity<OrderSummary> create(@Valid @RequestBody CreateOrder req) {
    var created = orders.create(req);
    return ResponseEntity.created(URI.create("/api/orders/" + created.id()))
        .body(created);
  }
}

record CreateOrder(
    @NotBlank @Size(max = 120) String customerRef,
    @NotEmpty List<@Valid Line> lines) {
  record Line(@NotBlank String sku, @Min(1) int quantity) {}
}
```

- Validate at the boundary with Bean Validation; re-check invariants that
  depend on state (stock, ownership) in the service.
- Cap page size server-side; an unbounded `size=100000` is a self-DoS.
- Return `201` with a `Location` for creation, `204` for empty success, and
  consistent error bodies via `ProblemDetail` (RFC 9457) from one
  `@RestControllerAdvice`. Never leak stack traces or SQL messages.

## Transactions

- `@Transactional` on service methods, `readOnly = true` for queries.
- Keep transactions short and free of remote calls: an HTTP request inside a
  transaction holds a database connection hostage to another system's latency.
  Persist intent, commit, then call out (or use an outbox for reliability).
- Remember self-invocation bypasses the proxy: calling a `@Transactional`
  method from the same class silently runs without a transaction. Split the
  bean or restructure.
- Choose isolation deliberately for money/inventory paths; optimistic locking
  (`@Version`) beats long pessimistic locks for most contention patterns.

## Data access without the traps

- Derived queries and `@Query` with bound parameters only — string-built
  JPQL/SQL is an injection hole and a plan-cache killer.
- Fetch associations intentionally: entity graphs or fetch joins for known
  access patterns; watch logs for N+1 (one query, then hundreds). Test with
  realistic row counts, not three seed rows.
- Project to DTOs in queries for list endpoints instead of loading entities.
- Migrations (Flyway/Liquibase) are code: reviewed, forward-only in
  production, and tested against a production-like schema.

## Caching and async

- Cache at the service layer with explicit keys and TTLs; cache stampedes
  and stale-after-write are the usual failures. Evict or update on write in
  the same flow, and never cache per-user data under a shared key.
- `@Async` needs a configured executor with bounded queues and a rejection
  policy; the default unbounded setup hides overload until memory runs out.
  Async work must be idempotent — retries and restarts will replay it.
- Scheduled jobs: guard against multi-instance double-runs (locking or
  leader election) and make each run safe to repeat.

## External calls

Set connect/read timeouts on every client; retry only idempotent operations
with backoff and jitter; add a circuit breaker where a dependency's failure
should degrade rather than cascade. Log the dependency, duration, and outcome
— not payloads containing personal data.

## Observability and configuration

- Structured logs with a correlation id propagated across services; metrics
  via Micrometer; health endpoints that distinguish liveness from readiness.
- Profiles per environment; secrets from environment/secret store, never in
  `application.yml` committed to git. Fail fast at startup on missing config.
- Connection pool sized from load evidence, with timeouts; virtual threads
  (where the Boot/Java version supports them) change the calculus — verify
  against your versions rather than assuming.

## Pitfalls

- Entities as API responses: lazy-loading explosions and accidental field exposure.
- `@Transactional` on controllers, or transactions spanning remote calls.
- Pagination without a stable sort — pages overlap and skip rows.
- Caching before measuring; the cache becomes the bug.
- Catching `Exception` and returning 200 with an error string.

## Verification gate

- [ ] Controllers thin; rules and transactions in services; DTOs at the edge
- [ ] Validation, capped pagination with stable sort, ProblemDetail errors
- [ ] No N+1 on list paths under realistic data; parameters bound everywhere
- [ ] Cache keys/TTL/eviction and async idempotency reasoned through
- [ ] Timeouts, retries, and pool sizes set from evidence, not defaults
- [ ] Logs structured with correlation ids; no secrets or PII in logs/config

## Reference

Detailed material: `references/implementation-details.md` — read it when implementing or reviewing in depth.
