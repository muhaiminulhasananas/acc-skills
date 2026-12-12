# Implementation Details (springboot-patterns reference)

## Error handling with ProblemDetail
```java
@RestControllerAdvice
class ApiErrors {
  @ExceptionHandler(MethodArgumentNotValidException.class)
  ProblemDetail validation(MethodArgumentNotValidException ex) {
    var pd = ProblemDetail.forStatusAndDetail(BAD_REQUEST, "Validation failed");
    pd.setProperty("fields", ex.getBindingResult().getFieldErrors().stream()
        .collect(toMap(FieldError::getField, FieldError::getDefaultMessage, (a,b)->a)));
    return pd;
  }
  @ExceptionHandler(NotFoundException.class)
  ProblemDetail notFound(NotFoundException ex) {
    return ProblemDetail.forStatusAndDetail(NOT_FOUND, ex.getMessage());
  }
  @ExceptionHandler(Exception.class)
  ProblemDetail unexpected(Exception ex) {
    log.error("unhandled", ex);   // detail in logs, generic to client
    return ProblemDetail.forStatusAndDetail(INTERNAL_SERVER_ERROR, "Internal error");
  }
}
```
Enable `spring.mvc.problemdetails.enabled=true` where applicable (Boot 3+).
Consistent `type` URIs per error class let clients branch reliably.

## Repository patterns
```java
public interface OrderRepository extends JpaRepository<Order, Long> {
  @EntityGraph(attributePaths = "lines")
  Optional<Order> findWithLinesById(Long id);

  @Query("select new com.example.OrderSummary(o.id, o.customerRef, o.total) " +
         "from Order o where o.status = :status order by o.createdAt desc")
  Page<OrderSummary> summaries(@Param("status") Status status, Pageable page);
}
```
DTO projections for lists, entity graphs for known association access,
fetch joins where graphs are awkward. Log SQL in dev with statistics to
catch N+1 (`hibernate.generate_statistics`, datasource proxy, or p6spy).

## Caching details
```java
@Cacheable(value = "product", key = "#id")
public ProductView product(long id) { ... }

@CacheEvict(value = "product", key = "#id")
public void update(long id, UpdateProduct req) { ... }
```
Requires `@EnableCaching` and a configured cache manager with TTLs and size
bounds. Beware: self-invocation bypasses cache proxy; caching mutable
objects invites cross-request contamination (cache DTOs/records); null
results and exceptions need explicit policy; distributed caches add
serialization and invalidation lag — measure hit rate and staleness impact.

## Async and scheduling details
```java
@Configuration
@EnableAsync
class AsyncConfig {
  @Bean Executor taskExecutor() {
    var ex = new ThreadPoolTaskExecutor();
    ex.setCorePoolSize(4); ex.setMaxPoolSize(8); ex.setQueueCapacity(200);
    ex.setRejectedExecutionHandler(new CallerRunsPolicy());
    ex.setThreadNamePrefix("async-");
    return ex;
  }
}
```
`@Async` methods returning `CompletableFuture` propagate exceptions;
`void` async needs an `AsyncUncaughtExceptionHandler`. Scheduled jobs in
multi-instance deployments need locking (ShedLock class) or single-instance
designation, plus idempotent bodies.

## Filters and middleware
`OncePerRequestFilter` for request logging/correlation IDs: generate or
propagate `X-Correlation-Id`, put it in MDC, log method/URI/status/duration
in a finally block, clear MDC after. Rate limiting via Bucket4j-style token
buckets keyed by authenticated user or client IP — IP only trustworthy when
forwarded headers are handled by a trusted proxy configuration
(`server.forward-headers-strategy` + proxy overwriting `X-Forwarded-For`);
never read the header raw.

## External call resilience
Timeouts on connect and read; retry with exponential backoff + jitter only
for idempotent calls; circuit breaker (Resilience4j class) with fallback
that degrades honestly; bulkhead thread pools per dependency. Hand-rolled
retry loops must handle `InterruptedException` by restoring the interrupt
flag. Prefer library implementations over bespoke loops.

## Configuration and profiles
`application.yml` base + profile overrides; environment variables for
secrets and environment-specific values; `@ConfigurationProperties` with
validation for typed config; fail fast on missing required values. HikariCP
pool sizing from load tests (connections are not free for the database);
set connection timeout and leak detection in staging.

## Observability
Micrometer metrics + Prometheus/OTel export; tracing via Micrometer Tracing;
structured JSON logs; health groups (liveness vs readiness); actuator
exposure minimal and secured. Dashboards/alerts on error rate, p95 latency,
pool saturation, cache hit rate, queue depth.

## Production defaults checklist
Constructor injection; DTOs at edges; ProblemDetail errors; capped
pagination with stable sort; readOnly query transactions; null-safety
(`Optional`, `@NonNull`); migrations reviewed; profiles/secrets externalized.

## Worked endpoint and service shapes

```java
@RestController
@RequestMapping("/api/markets")
@Validated
class MarketController {
  private final MarketService markets;
  MarketController(MarketService markets) { this.markets = markets; }

  @GetMapping
  ResponseEntity<Page<MarketResponse>> list(
      @RequestParam(defaultValue = "0") @Min(0) int page,
      @RequestParam(defaultValue = "20") @Min(1) @Max(100) int size) {
    return ResponseEntity.ok(
        markets.list(PageRequest.of(page, size, Sort.by("createdAt").descending()))
               .map(MarketResponse::from));
  }

  @PostMapping
  ResponseEntity<MarketResponse> create(@Valid @RequestBody CreateMarket req) {
    var created = markets.create(req);
    return ResponseEntity.status(HttpStatus.CREATED).body(MarketResponse.from(created));
  }
}

public record CreateMarket(
    @NotBlank @Size(max = 200) String name,
    @NotBlank @Size(max = 2000) String description,
    @NotNull @FutureOrPresent Instant endDate,
    @NotEmpty List<@NotBlank String> categories) {}

@Service
class MarketService {
  private final MarketRepository repo;
  MarketService(MarketRepository repo) { this.repo = repo; }

  @Transactional
  public Market create(CreateMarket req) {
    return Market.from(repo.save(MarketEntity.from(req)));
  }

  @Transactional(readOnly = true)
  public Page<Market> list(Pageable page) {
    return repo.findAll(page).map(Market::from);
  }
}

public interface MarketRepository extends JpaRepository<MarketEntity, Long> {
  @Query("select m from MarketEntity m where m.status = :status order by m.volume desc")
  List<MarketEntity> findActive(@Param("status") MarketStatus status, Pageable pageable);
}
```

## Logging shape
```java
private static final Logger log = LoggerFactory.getLogger(ReportService.class);
log.info("generate_report marketId={}", marketId);
try { ... } catch (Exception ex) {
  log.error("generate_report_failed marketId={}", marketId, ex);
  throw ex;
}
```
Parameterized messages, correlation ID in MDC, no PII/secrets, error logs
carry the exception, info logs carry identifiers and outcomes.

## Background jobs and events
`@Scheduled` for simple periodic work (multi-instance locking required),
queues (Kafka/SQS/RabbitMQ) for durable work; handlers idempotent and
observable (metrics on lag, failures, retries); Spring application events
for in-process decoupling, transactional outbox when the event must survive
a crash between DB commit and publish. Dead-letter handling is part of the
design, not an afterthought.

## WebFlux note
Reactive stacks change transaction, security-context, and testing models;
do not mix blocking JPA calls into reactive pipelines. Choose MVC vs
WebFlux per service from workload evidence (many concurrent slow
connections vs CPU/DB-bound), not fashion; virtual threads narrow the gap
for blocking code on supported versions — verify against your Boot/JDK.

## API evolution
Version deliberately (URL or header), additive changes by default, deprecate
with sunset headers and usage metrics, contract tests for consumers.
Pagination/sorting parameters are API surface: cap size, allowlist sort
fields, stable default sort.
