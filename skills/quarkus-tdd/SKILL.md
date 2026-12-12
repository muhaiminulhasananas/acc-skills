---
name: quarkus-tdd
description: Test-driven development for Quarkus services with JUnit 5, Mockito, REST Assured, Camel route tests, event/async testing, Testcontainers-backed integration tests, and JaCoCo coverage. Use when adding features, fixing bugs, or refactoring Quarkus code test-first.
---

# Quarkus TDD

Test-first development for Quarkus 3.x (LTS) services: JUnit 5, Mockito,
AssertJ, REST Assured, Camel route tests, event/async testing, real-database
integration tests, JaCoCo coverage. Optimised for event-driven services
(RabbitMQ/Kafka, Camel) but the layering applies to plain REST services.
Worked code: [references/examples.md](references/examples.md);
build/coverage config: [references/build-and-coverage.md](references/build-and-coverage.md).

## When to use
New features or REST endpoints; bug fixes and refactors; data-access,
security, or reactive-stream changes; Camel routes and event handlers;
conditional flow logic; `CompletableFuture` behaviour; log-context (MDC)
propagation across async boundaries.

## The loop, with the level chosen by what could break
1. Write the test first; run it; confirm it fails **for the expected reason**
   (assertion, not compile error or missing bean).
2. Implement the minimum that passes. No speculative generality.
3. Refactor with the suite green; re-run the affected tests each step.
4. Enforce coverage with JaCoCo: 80%+ line, 70%+ branch overall; higher on
   domain logic, exclusions only for generated/config code.
Pure logic → plain unit test (no container, milliseconds). CDI wiring,
config, security, serialisation → `@QuarkusTest`. Real SQL, migrations,
broker semantics → integration test with Dev Services/Testcontainers.
Choosing too heavy a level makes the suite slow and flaky; too light misses
the wiring bugs that actually ship.

## Unit tests: organisation that reads as specification
- `@Nested` inner classes group by method/behaviour under test;
  `@DisplayName` gives report-readable descriptions.
- Name tests `givenX_whenY_thenZ`; structure bodies AAA with explicit
  `// ARRANGE`, `// ACT`, `// ASSERT` markers so reviewers see the seams.
- `@BeforeEach` for shared fixture setup; builders/factory methods for test
  data instead of copy-pasted constructors.
- Cover per public method: happy path, null inputs, empty collections,
  boundary values, negative/blank identifiers, exception paths.
- Assertions: prefer AssertJ fluent style (`assertThat(list).hasSize(3)
  .contains(item)`, `extracting()`, `filteredOn()`, `containsExactly()`);
  `assertThrows` to capture an exception then AssertJ on its message
  (`contains`/`isEqualTo`); `assertDoesNotThrow` for success paths that
  must not blow up.
- Mockito: mock repositories, services, Camel endpoints — the boundaries.
  `verify()` interactions that are part of the contract; `verify(mock,
  never())` to prove an error path does **not** call downstream;
  `argThat()` for complex argument matching; `InOrder` only when ordering
  is genuinely contractual. Do not mock value objects or the class under test.

## Resource layer: `@QuarkusTest` + REST Assured
Boot the app once per test class profile; drive HTTP with REST Assured
(`given().contentType(JSON).body(...).when().post("/orders").then()
.statusCode(201).body("id", notNullValue())`). Use `@InjectMock` (Quarkus)
— not Spring's `@MockBean` — to replace CDI beans; `@TestProfile` for
profile-specific config (security on/off, feature flags); `@TestSecurity`
/ `@OidcSecurity` where auth is under test rather than bypassed. Test
status codes, error body shape, validation failures (400 with field detail),
auth failures (401 vs 403 distinction), and content negotiation — not just
the 200 path. Keep resource tests thin: business rules belong in unit tests
of the service layer, HTTP tests prove the contract and wiring.

## Camel routes, events, async
- Camel: `AdviceWith` to rewire a route for test (replace real endpoints
  with `mock:` endpoints), `MockEndpoint` assertions on message count,
  body, and headers; test transformation/marshalling, routing predicates,
  and error handling/dead-letter paths as separate cases. `@CamelQuarkusTest`
  for standalone Camel test setups. Never let a test hit a real broker,
  S3, or database — mock external systems at the endpoint boundary.
- Event services: publish a representative event, assert the handler's
  effects (state change, emitted event, ack/nack behaviour); test duplicate
  delivery (idempotency), out-of-order events, and poison messages
  (malformed payload → DLQ, not a crash loop).
- `CompletableFuture`: test success completion, exceptional completion
  (exception type and cause preserved through `join()`/`get()` wrapping),
  timeout behaviour, and cancellation. In tests `.join()` to await, with a
  timeout so a hung future fails fast instead of hanging CI.
- LogContext/MDC: assert context (correlation ID, tenant) propagates into
  async callbacks and Camel exchanges, and is cleared afterwards — leaked
  MDC across pooled threads corrupts every later log line.

## Integration tests with a real database
Use Quarkus Dev Services (automatic Testcontainers for Postgres/MySQL/
Kafka/RabbitMQ in dev/test) or explicit Testcontainers when you need a
pinned version or shared container. Test what mocks cannot: JPQL/native
queries, constraints, migrations (Flyway/Liquibase apply cleanly from
empty), transaction rollback, optimistic locking. Reset state between
tests (truncate/rollback) — order-dependent integration tests are worse
than none. Mark/segregate slow tests so the unit loop stays fast
(`mvn test -Dtest=...` for the inner loop, full verify in CI).

## Coverage with JaCoCo
Quarkus integrates JaCoCo via `quarkus-jacoco`; unit and `@QuarkusTest`
coverage merge into `target/site/jacoco/index.html`. Gate in CI on line
≥80% / branch ≥70% with per-package rules for domain code if needed.
Coverage is a floor-finder, not a goal: a covered line with no assertion
on its effect is theatre. Review uncovered branches for missing edge
cases rather than writing assertion-free tests to move the number.
Full Maven config: reference file.

## Test dependencies (typical)
`quarkus-junit5`, `quarkus-junit5-mockito` (for `@InjectMock`),
`rest-assured`, AssertJ, Mockito core, `camel-quarkus-junit5` /
Camel test support where routes exist, Testcontainers modules matching
your Dev Services, `quarkus-jacoco`. Versions managed by the Quarkus BOM —
do not pin test libraries independently of the platform.

## Best practices by area
- **Organisation**: `@Nested` + `@DisplayName` + `given_when_then`; one
  behaviour per test; tests independent and parallel-safe.
- **Structure**: AAA markers; builders for data; no logic (loops/conditionals
  hiding assertions) in tests.
- **Coverage**: happy, null, edge, exception for every public method;
  mock external dependencies only.
- **Assertions**: AssertJ for values/collections; `assertThrows` +
  message check; `assertDoesNotThrow` for must-not-fail paths.
- **Integration**: `@QuarkusTest`, `@InjectMock`, REST Assured,
  `@TestProfile`; Dev Services for real infra.
- **Event/Camel**: `AdviceWith` + `MockEndpoint`; headers and routing
  asserted; error/DLQ routes tested separately; brokers mocked in unit tests.
- **Async**: success + failure + timeout; `.join()` with bounds; MDC
  propagation asserted.
- **Performance**: fast isolated unit tests dominate; continuous testing
  `mvn quarkus:test` while developing; `@ParameterizedTest` for input
  matrices instead of duplicated test methods.
- **Quarkus-specific**: stay on current 3.x LTS; test native-image
  compatibility periodically (`-Dnative` integration tests) if you ship
  native; profiles per scenario; Dev Services locally.
- **Verification**: always verify contract interactions; `never()` on
  error paths; `argThat` over brittle exact-object matching; `InOrder`
  sparingly.

## Pitfalls
- `@QuarkusTest` for pure logic (slow suite, people stop running it).
- Mocking so much the test only verifies the mock setup.
- Asserting exception type but not message/cause where callers depend on it.
- Async tests that sleep instead of awaiting completion signals.
- Shared mutable state between tests; tests passing only in declaration order.
- Coverage gates met by excluding the hard packages.

## Verification gate
- [ ] New test seen failing for the right reason before implementation
- [ ] Unit/resource/integration level matches the risk; suite stays fast
- [ ] Error, edge, and never-called paths covered, not only happy path
- [ ] JaCoCo thresholds pass in CI; uncovered branches reviewed

Additional worked material: [references/extra-depth.md](references/extra-depth.md).
