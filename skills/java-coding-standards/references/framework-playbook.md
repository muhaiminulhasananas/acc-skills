# Java Framework Playbook — detail checklist expansion

Use with the main skill. Detect first: a build file mentioning `quarkus`
means Quarkus conventions; `spring-boot` means Spring conventions; neither
means shared Java 17+ rules only. Never import the other framework's
annotations, test slices, or logging idiom into a service that does not use it.

## 1. Principles in operational form

- Clarity beats cleverness: a reviewer should predict behaviour without
  running the code. Prefer an explicit loop to a nested stream with captured
  mutable state.
- Immutable by default; shared mutable state is a concurrency bug waiting for
  load. If mutation is required, confine it to one object/thread and document
  who owns it.
- Fail fast at boundaries (constructor, request validation, config binding)
  with a message naming the offending value/field, not deep inside a query.
- Naming and packages are consistent across the service; a new class should
  be findable from its name alone.
- Quarkus only: favour build-time work over runtime reflection — it is what
  makes native image and fast startup possible. Avoid reflective libraries,
  dynamic proxies you add yourself, and classpath scanning at request time.

## 2. Naming table

| Kind | Convention | Example shape |
|---|---|---|
| Class / record / enum / interface | PascalCase noun | `InvoiceService`, `Money`, `OrderStatus` |
| Method / field / parameter / local | camelCase verb or noun | `findBySlug`, `pendingOrders` |
| Constant (`static final`, truly constant) | UPPER_SNAKE_CASE | `MAX_PAGE_SIZE = 100` |
| Package | lowercase, no underscores | `com.example.billing.invoice` |
| Spring REST type | suffix `Controller` | `InvoiceController` |
| Quarkus JAX-RS type | suffix `Resource` | `InvoiceResource` |
| Test | subject + `Test`, method states scenario | `shouldReturn404WhenInvoiceMissing` |
| Boolean | predicate phrasing | `isOverdue`, `hasPaid`, `canRetry` |

Avoid: abbreviations only the author knows, type suffixes on variables
(`invoiceList` when it may become a set — say `invoices`), and `Impl`
interfaces with one implementation and no seam value.

## 3. Immutability patterns

- DTOs, value objects, events, config: `record` with validation in the
  compact constructor.
- Entities/domain objects: `final` identity fields, getters only, state
  changes through named methods (`markPaid(Instant)`) that enforce invariants,
  not public setters.
- Collections crossing a boundary: copy in (`List.copyOf`) and return
  unmodifiable views/copies; never hand out the internal list.
- Quarkus Panache active-record exception: entities extending
  `PanacheEntity` (JPA) or `PanacheMongoEntity` with
  `@MongoEntity(collection = "...")` (Mongo) idiomatically use public fields;
  Panache generates accessors at build time. This exception applies to the
  entity only — do not spread public mutable fields to services/DTOs.
- Worked example — defensive copy:

```java
public record Basket(List<Line> lines) {
    public Basket { lines = List.copyOf(lines); } // rejects null, freezes copy
}
```

Edge case: `List.copyOf` rejects null elements; if nulls are legitimate data,
say so explicitly and use `Collections.unmodifiableList(new ArrayList<>(...))`.

## 4. Optional discipline

- Return `Optional<T>` from `find*` lookups that may legitimately miss:
  Spring Data `repository.findBySlug(slug)`, Panache
  `Invoice.find("slug", slug).firstResultOptional()`.
- Compose with `map`/`flatMap`/`filter`; terminate with `orElseThrow` raising
  a domain exception carrying the key, or `orElse` with a real default.
- Never: `Optional` fields, parameters, map values, or collection elements;
  `.get()` without a preceding check the compiler cannot see; `orElse(null)`
  to smuggle null back in; `Optional.ofNullable(x).orElse(compute())` where
  `compute()` runs eagerly — use `orElseGet`.
- Decision: absence is an error → throw domain exception; absence is normal →
  `Optional` or empty collection; absence has a default → return the default.

## 5. Streams

Good pipeline: short, one transformation per step, no side effects, terminal
`toList()` (unmodifiable, Java 16+).

```java
List<String> names = invoices.stream()
        .filter(Invoice::isOpen)
        .map(Invoice::customerName)
        .filter(Objects::nonNull)
        .toList();
```

Switch to a loop when: nested streams, checked exceptions, early exit with
state, index arithmetic, or debugging breakpoints matter. Never mutate a
captured collection inside `forEach` to build a result — use a collector.
Parallel streams: only with measured CPU-bound work, no shared state, no
blocking I/O, and a defined executor story (common pool surprises).

## 6. Dependency injection

- Spring: constructor injection, `final` fields; a single constructor needs
  no `@Autowired`. Field injection is a review finding: it hides required
  collaborators, breaks plain unit tests, and permits half-built objects.
- Quarkus/CDI: constructor injection with `@Inject` on the constructor;
  package-private field injection is also acceptable Quarkus idiom and avoids
  some proxy pitfalls — but still prefer constructors for required deps.
- Quarkus scope trap: `@Singleton` beans are not proxyable, so interception,
  lazy initialisation, and some mocking do not work; use `@ApplicationScoped`
  unless you specifically need eager, non-intercepted semantics.
- No service-locator lookups (`ApplicationContext.getBean`, `CDI.current()`)
  in business code; no `new` for collaborators that tests must replace.
- Circular dependencies: a design smell, not a config problem — extract the
  shared piece or use events; do not paper over with lazy proxies silently.

## 7. Reactive Quarkus (Mutiny) and WebFlux

- Endpoints return `Uni<T>` (zero/one) or `Multi<T>` (stream); compose with
  `chain`/`flatMap`-style operators so steps stay non-blocking:

```java
public Uni<Confirmation> place(OrderRequest req) {
    return validate(req)
            .chain(this::persist)
            .chain(this::notifyFulfilment);
}
```

- Null item → failure explicitly, e.g. `onItem().ifNull().failWith(() -> new
  InvoiceNotFoundException(slug))`, rather than letting null flow downstream.
- Never call a blocking API (JDBC, `firstResult()` on a blocking Panache
  query, file I/O, `Thread.sleep`) inside a pipeline on the event loop; move
  it to a worker executor (`@Blocking` in Quarkus REST, `boundedElastic` in
  Reactor) and say why.
- A `Uni` is cold: each subscription re-runs the work. Subscribing twice for
  logging and caching executes the fetch twice — share with `memoize()` (or
  Reactor `cache()`) when one execution must feed several consumers.
- Cancellation and timeouts are part of the contract: set them at the client
  boundary, propagate context (trace/auth) explicitly — thread-locals do not
  survive thread hops.
- If the service is blocking MVC/JAX-RS, do not add reactive types for
  fashion; mixed stacks are the worst of both.

## 8. Exceptions and HTTP mapping

- Unchecked domain exceptions for business errors (`InvoiceNotFoundException`
  carrying the slug/id); wrap technical exceptions with context, preserving
  the cause. Checked exceptions only where the caller can genuinely recover.
- Catch narrowly. Broad `catch (Exception)` only at a central boundary that
  logs/rethrows/maps. Silent catch, catch-and-return-null, and
  log-and-rethrow at every layer are all findings.
- Centralise mapping so resources/controllers stay thin:
  - Spring: `@RestControllerAdvice` + `@ExceptionHandler` returning
    `ResponseEntity<ErrorResponse>` with the right status (404 for not-found).
  - Quarkus option A: JAX-RS `@Provider` implementing
    `ExceptionMapper<InvoiceNotFoundException>` building a `Response`.
  - Quarkus option B: RESTEasy Reactive `@ServerExceptionMapper` returning
    `RestResponse<ErrorResponse>` with `Status.NOT_FOUND`.
- Error body: stable machine code + human message + correlation id; never
  leak stack traces, SQL, or internal class names to clients.

## 9. Generics

No raw types; bounded type parameters for reusable utilities
(`<T extends Identifiable> Map<Long, T> indexById(Collection<T> items)`);
PECS — producer `? extends`, consumer `? super`. Unchecked casts need a
comment proving safety and the narrowest possible scope. Prefer a typed
record over `Map<String, Object>` at every internal boundary.

## 10. Project layout

Spring (Maven/Gradle): `config/ controller/ service/ repository/ domain/
dto/ util/`, `application.yml`, tests mirroring main packages.
Quarkus: `config/` (config mappings/producers), `resource/` (not
"controller"), `service/`, `repository/` (Panache repositories when not using
active record), `domain/`, `dto/`, `util/`, `mapper/` (MapStruct if used),
`application.properties` (YAML only with the config-yaml extension),
`import.sql` for Hibernate dev/test seeding.
Package by feature beats package by layer once the service grows; whichever
is chosen, be consistent and keep domain free of framework imports where
practical.

## 11. Formatting and smells

2 or 4 spaces — the project's formatter decides (Spotless/google-java-format);
one public top-level type per file; short focused methods; member order:
constants, fields, constructors, public, protected, private.
Smells: long parameter lists → parameter object/builder; deep nesting →
guard clauses/early return; magic numbers → named constants; static mutable
state → injected instance; silent catch → log-and-act or rethrow.
Quarkus-specific smells: `@Singleton` where `@ApplicationScoped` was meant;
mixing classic `quarkus-resteasy` with `quarkus-resteasy-reactive` (pick one
stack); Panache active-record and repository pattern in the same bounded
context (pick one).

## 12. Logging

- Spring: SLF4J, `LoggerFactory.getLogger(Class)`, parameterised
  `log.info("fetch_invoice slug={}", slug)`, error form passes the throwable
  last: `log.error("failed_fetch_invoice slug={}", slug, ex)`.
- Quarkus: JBoss Logging `Logger.getLogger(Class)` with `infof("... slug=%s",
  slug)` / `errorf(ex, "...", slug)`, or CDI-injected `@Inject Logger log`
  scoped to the declaring class.
- Either way: structured key=value style, correlation id included, no
  secrets/PII/tokens, no concatenation-built messages, honest levels
  (error = a human should look; warn = degraded but handled).

## 13. Null handling and validation

Annotate nullability where the project does (`@NonNull` default,
`@Nullable` only when unavoidable); Bean Validation (`@NotNull`, `@NotBlank`,
`@Valid`) on request inputs — in Quarkus apply `@Valid` to `@BeanParam`,
`@RestForm`, and request-body parameters. Validate once at the edge; inside,
trust types instead of re-checking everywhere.

## 14. Configuration

- Spring: `@ConfigurationProperties(prefix = "invoice")` record with
  validation; Quarkus: `@ConfigMapping(prefix = "invoice")` interface
  (type-safe, build-time validated) or `@ConfigProperty(name =
  "invoice.max-page-size", defaultValue = "100")` for single values.
- Secrets from environment/secret store only; committed defaults for secrets
  are a finding. Fail startup on missing/invalid config, not first request.

## 15. Testing expectations

Shared: JUnit 5 + AssertJ fluent assertions; Mockito for collaborators, avoid
partial mocks; deterministic — no hidden sleeps, no wall-clock/order
dependence (inject `Clock`).
Spring: `@WebMvcTest` controller slices with `MockMvc`, `@DataJpaTest`
repository slices, `@SpringBootTest` only for full integration, `@MockBean`
to replace context beans.
Quarkus: plain JUnit 5 + Mockito unit tests (no `@QuarkusTest`) as the
default; `@QuarkusTest` for CDI integration, `@InjectMock` to replace CDI
beans, Dev Services for database/Kafka/Redis instead of hand-rolled
Testcontainers where they suffice, `@QuarkusTestResource` for custom external
service lifecycles. REST-assured style: `given().when().get("/invoices/x")
.then().statusCode(404)`.
Unit-test shape: `@ExtendWith(MockitoExtension.class)`, `@Mock` repository,
`@InjectMocks` service — possible only because injection is via constructor.

## 16. Review checklist (verification)

- [ ] Framework detected from build file; no cross-framework idioms.
- [ ] No field injection (Spring), no `@Singleton`-for-`@ApplicationScoped`.
- [ ] Records/final fields; no public setters leaking invariants.
- [ ] Optional only as return; no bare `.get()`.
- [ ] Streams short and side-effect free; no blocking call in reactive code;
      no double subscription of a cold publisher.
- [ ] Domain exceptions mapped centrally; error body leaks nothing internal.
- [ ] No raw types; unchecked casts justified in a comment.
- [ ] Typed, validated config; no committed secret defaults.
- [ ] Parameterised logging, no PII/secrets, throwable passed on errors.
- [ ] Tests: unit by default, slices/integration where they earn it,
      deterministic, asserting behaviour not mock choreography.
- [ ] Formatter/lint clean; build warnings addressed, not suppressed silently.

Keep code intentional, typed, and observable; optimise for maintainability
over micro-optimisation unless measurement proves otherwise.
