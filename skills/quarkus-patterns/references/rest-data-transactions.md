# Quarkus service layer, REST, Panache, DTOs, errors, caching

Check the project's Quarkus version and extension list first
(`./mvnw quarkus:list-extensions`): patterns below assume Quarkus 3.x with
RESTEasy Reactive (`quarkus-rest`), Hibernate ORM with Panache, and
Jakarta EE namespaces. Older RESTEasy Classic projects differ in async and
filter APIs.

## Service layer with constructor injection

```java
@Slf4j
@ApplicationScoped
@RequiredArgsConstructor            // Lombok; or write the constructor
public class DocumentService {
    private final DocumentRepository repository;
    private final EventPublisher events;
    private final StorageClient storage;

    @Transactional
    public DocumentDto register(RegisterDocument cmd) {
        Document doc = Document.from(cmd);
        repository.persist(doc);
        events.documentRegistered(doc.getId());   // see outbox note below
        return DocumentDto.of(doc);
    }
}
```

- `@ApplicationScoped` beans are singletons (proxied): fields must be
  dependencies or immutable config, never per-request state.
- Constructor injection over field `@Inject`: final fields, testable
  without a container, circular dependencies fail fast at build time
  (Quarkus wires at build time — wiring errors surface on startup/build,
  not first request).
- Keep resources (REST) thin, services own transactions and rules,
  repositories own queries. A service calling many collaborators is fine;
  a service reaching into HTTP types (`HttpHeaders`, `Response`) is not.

### Custom logging context

Attach correlation ids via MDC so every log line in a request/job carries
them; clear in a finally/filter to avoid leaking across pooled threads:

```java
@ApplicationScoped
public class LogContext {
    public void bind(String correlationId, String tenant) {
        MDC.put("correlationId", correlationId);
        MDC.put("tenant", tenant);
    }
    public void clear() { MDC.clear(); }
}
```
Log pattern includes `%X{correlationId}`; generate the id at the edge
(request filter) or message consumer, propagate it on outbound calls.

## REST resources

```java
@Path("/api/documents")
@Produces(MediaType.APPLICATION_JSON)
@Consumes(MediaType.APPLICATION_JSON)
@RequiredArgsConstructor
public class DocumentResource {
    private final DocumentService service;

    @GET
    public List<DocumentDto> list(
            @QueryParam("page") @DefaultValue("0") int page,
            @QueryParam("size") @DefaultValue("20") int size) {
        return service.list(page, Math.min(size, 200));  // cap page size
    }

    @POST
    public Response create(@Valid RegisterDocument cmd) {
        DocumentDto created = service.register(cmd);
        return Response.created(URI.create("/api/documents/" + created.id()))
                       .entity(created).build();
    }

    @GET @Path("/{id}")
    public DocumentDto get(@PathParam("id") UUID id) {
        return service.get(id);   // throws NotFoundException -> mapper
    }
}
```

Pagination always bounded; sorting parameters allowlisted (never pass raw
sort strings into queries). Return DTOs, never JPA entities (lazy-loading
explosions, accidental field exposure, bidirectional cycles).

## DTOs and validation

Records make immutable DTOs concise; Bean Validation annotations ride on
components:

```java
public record RegisterDocument(
        @NotBlank @Size(max = 200) String referenceNumber,
        @NotBlank @Size(max = 2000) String description,
        @NotNull @FutureOrPresent Instant validUntil,
        @NotEmpty List<@NotBlank String> categories) {}
```

`@Valid` on the resource parameter triggers validation; failures become
`ConstraintViolationException` → 400 via mapper. Validate shape at the
edge, business rules in the service (uniqueness, state transitions) where
the database can arbitrate.

## Exception mapping

```java
@Provider
public class NotFoundMapper implements ExceptionMapper<NotFoundException> {
    @Override public Response toResponse(NotFoundException e) {
        return Response.status(404)
            .entity(new Problem("not_found", e.getMessage()))
            .type(MediaType.APPLICATION_JSON).build();
    }
}

@Provider
@Slf4j
public class UnhandledMapper implements ExceptionMapper<Throwable> {
    @Override public Response toResponse(Throwable e) {
        log.error("unhandled", e);                    // detail in logs…
        return Response.serverError()
            .entity(new Problem("internal", "internal error"))  // …not to clients
            .type(MediaType.APPLICATION_JSON).build();
    }
}
```

One error envelope shape for the whole API (`code`, `message`, optional
field errors); never leak stack traces, SQL, or constraint names to
clients. Map validation, not-found, conflict (409 for optimistic-lock /
unique violations), and auth failures deliberately.

## Panache repository pattern

```java
@ApplicationScoped
public class DocumentRepository implements PanacheRepository<Document> {
    public List<Document> byCategory(String category, int page, int size) {
        return find("category = ?1 order by createdAt desc", category)
                .page(page, size).list();
    }
    public Optional<Document> byReference(String ref) {
        return find("referenceNumber", ref).firstResultOptional();
    }
}
```

Repository style (separate class) over active-record (`PanacheEntity`)
when the domain is rich or testing matters; either way queries live in
one place, parameterised — string-concatenated JPQL is injection. Bulk
updates/deletes via `update(...)` bypass entity listeners and the
persistence context; flush/clear deliberately around them.

## Transactions

- `@Transactional` on service methods that write; read-only queries can
  use `@Transactional` too (or none for simple reads) — but lazy loading
  outside a transaction/session throws, so DTO mapping happens inside.
- Self-invocation bypasses the transactional proxy: `this.inner()` does
  not start a new transaction. Split beans or use `TransactionManager`
  explicitly when that matters.
- Rollback is on unchecked exceptions by default; checked exceptions need
  `rollbackOn`. Catching and swallowing inside a transaction marks it for
  rollback silently at commit (`RollbackException`) — let failures
  propagate or handle outside.
- Publishing messages inside a transaction risks announcing rolled-back
  work; use an outbox table written in the same transaction and relayed
  after commit for anything that must not be lost or duplicated falsely.

## Async: CompletableFuture, Mutiny, virtual threads

```java
@ConfigProperty(name = "storage.bucket-name") String bucket;

public CompletableFuture<byte[]> fetchAsync(String key) {
    return CompletableFuture.supplyAsync(() -> storage.get(bucket, key), executor);
}
```

Blocking work (JDBC, file I/O, sync HTTP) must not run on the Vert.x
event loop: annotate resource methods `@Blocking` (default for
non-reactive return types) or offload to a managed executor /
`@RunOnVirtualThread` (Quarkus 3.2+, Loom) for blocking-style code at
scale. Reactive types (`Uni`/`Multi` from Mutiny) fit streaming and
backpressure; mixing paradigms casually creates thread-hopping bugs —
pick per service boundary and convert explicitly. Timeouts and retries
on outbound calls are mandatory (`@Timeout`, `@Retry` from MicroProfile
Fault Tolerance, or client config), with bulkheads so one slow dependency
cannot consume every thread.

## Caching

```java
@CacheResult(cacheName = "document-cache")
public DocumentDto get(UUID id) { … }

@CacheInvalidate(cacheName = "document-cache")
public void update(UUID id, UpdateDocument cmd) { … }

@CacheInvalidateAll(cacheName = "document-cache")
public void rebuildAll() { … }
```

Cache key = method parameters by default; custom `@CacheKey` when only
some parameters identify the value. Configure TTL/size in
`application.yml` (`quarkus.cache.caffeine."document-cache".expire-after-write`).
Cache only read-mostly, tenant-safe data — a cache key missing the tenant
id is a cross-tenant data leak. Self-invocation bypasses cache interceptors
the same way it bypasses transactions.
