# Camel messaging, file routes, configuration, health, dependencies

Apache Camel inside Quarkus (`quarkus-camel-*` extensions) suits
integration-heavy services: message brokers, file drops, protocol
bridging. If the service only needs one queue consumer, SmallRye Reactive
Messaging (`@Incoming`/`@Outgoing`) is lighter. The patterns below assume
Camel is already the chosen integration layer.

## Event service + RabbitMQ publishing

```java
@Slf4j
@ApplicationScoped
@RequiredArgsConstructor
public class EventService {
    private final ProducerTemplate producer;

    public void documentRegistered(UUID documentId) {
        producer.sendBodyAndHeader(
            "direct:document-events", documentId.toString(),
            "eventType", "DocumentRegistered");
    }
}

@ApplicationScoped
public class DocumentEventRoutes extends RouteBuilder {
    @ConfigProperty(name = "camel.rabbitmq.queue.business-rules") String queue;
    @ConfigProperty(name = "rabbitmq.host") String host;
    @ConfigProperty(name = "rabbitmq.port") int port;

    @Override public void configure() {
        from("direct:document-events")
            .routeId("document-events-publish")
            .marshal().json()
            .toF("spring-rabbitmq:%s?host=%s&port=%d", queue, host, port)
            .log("published ${header.eventType} for ${body}");
    }
}
```

Route design rules: every route has a stable `routeId` (metrics, logs,
management); headers carry metadata (event type, correlation id), body
carries payload; marshal explicitly at boundaries; dead-letter handling
configured (`errorHandler(deadLetterChannel("direct:dlq"))` with redelivery
limits and backoff) so poison messages park instead of looping forever.
Consumers are idempotent — brokers redeliver; deduplicate on event id
(idempotent-consumer EIP with a JDBC/Redis repository) or make the
handling naturally repeatable.

## Direct routes (in-memory)

`direct:` endpoints decouple producers from route internals inside one
JVM: callers send to `direct:document-events`; the route can gain
transformation, splitting, or a different transport without caller
changes. `seda:` adds an in-memory queue (async, bounded — set size and
concurrent consumers) when the producer must not block. Neither survives
restart; anything that must not be lost goes through a broker or outbox.

## File processing

```java
@ApplicationScoped
public class FileImportRoutes extends RouteBuilder {
    @ConfigProperty(name = "file.input.directory") String input;
    @ConfigProperty(name = "file.processed.directory") String processed;
    @ConfigProperty(name = "file.error.directory") String error;

    @Override public void configure() {
        fromF("file:%s?move=%s&moveFailed=%s&readLock=changed"
              + "&readLockMinAge=5s&delay=10s", input, processed, error)
            .routeId("file-import")
            .split(body().tokenize("\n")).streaming()
            .bean(ImportService.class, "importLine")
            .end();
    }
}
```

File-route pitfalls: reading a file still being written (use
`readLock`/done-file markers), partial failure mid-file (processed
archive implies success — track per-record outcomes), duplicate delivery
on restart (idempotent import keys), and unbounded split memory
(`streaming()` + bounded executor). Move/rename semantics differ across
filesystems and SFTP/FTP variants — test against the real transport.

## Bean invocation

`.bean(ServiceClass.class, "method")` or `.bean("beanName")` calls CDI
beans from routes; method parameters bind from body/headers via Camel
annotations (`@Body`, `@Header("eventType")`). Keep beans transport-free:
they receive domain values, not `Exchange`, unless header manipulation is
the point — transport-free beans unit-test without Camel.

## Configuration as YAML

```yaml
# application.yml
quarkus:
  http: {port: 8080}
  datasource:
    db-kind: postgresql
    username: ${DB_USER:app}
    password: ${DB_PASSWORD}          # no default for secrets
    jdbc: {url: "jdbc:postgresql://${DB_HOST:localhost}:5432/app"}
  hibernate-orm:
    database: {generation: validate}  # never update/drop in production
  cache:
    caffeine:
      document-cache: {expire-after-write: 10m, maximum-size: 1000}
camel:
  rabbitmq:
    queue: {business-rules: business-rules.events}
rabbitmq: {host: ${RABBITMQ_HOST:localhost}, port: 5672}
file:
  input: {directory: /data/in}
  processed: {directory: /data/done}
  error: {directory: /data/error}
"%prod":
  quarkus:
    log: {level: INFO, console: {json: true}}
"%dev":
  quarkus:
    log: {level: DEBUG}
```

Profiles (`%dev`, `%test`, `%prod`) override per environment; secrets come
from environment/secret stores, never committed YAML. Typed config
mappings (`@ConfigMapping`) beat scattered `@ConfigProperty` strings for
grouped settings — compile-time checked names and types. Schema
generation `validate` in production with Flyway/Liquibase owning
migrations.

## Health checks

```java
@Readiness
@ApplicationScoped
@RequiredArgsConstructor
public class DatabaseReadiness implements HealthCheck {
    private final AgroalDataSource dataSource;
    @Override public HealthCheckResponse call() {
        try (Connection c = dataSource.getConnection()) {
            return HealthCheckResponse.up("database");
        } catch (SQLException e) {
            return HealthCheckResponse.down("database");
        }
    }
}

@Liveness
@ApplicationScoped
public class ProcessLiveness implements HealthCheck {
    @Override public HealthCheckResponse call() {
        return HealthCheckResponse.up("process");
    }
}
```

Liveness = "restart me if this fails" (deadlock, wedged process) — keep
it dependency-free, or a database outage restart-loops every pod.
Readiness = "send me traffic" — dependencies belong here. Quarkus
exposes `/q/health/live`, `/q/health/ready`, `/q/health` (SmallRye
Health); wire probes to the split endpoints, with startup probes for
slow JVM warmup. Metrics (`/q/metrics`, Micrometer) and OpenAPI
(`/q/openapi`, Swagger UI in dev) round out operability.

## Dependencies (Maven) sketch

```xml
<dependency><groupId>io.quarkus</groupId>
  <artifactId>quarkus-rest-jackson</artifactId></dependency>
<dependency><groupId>io.quarkus</groupId>
  <artifactId>quarkus-hibernate-orm-panache</artifactId></dependency>
<dependency><groupId>io.quarkus</groupId>
  <artifactId>quarkus-jdbc-postgresql</artifactId></dependency>
<dependency><groupId>io.quarkus</groupId>
  <artifactId>quarkus-hibernate-validator</artifactId></dependency>
<dependency><groupId>io.quarkus</groupId>
  <artifactId>quarkus-cache</artifactId></dependency>
<dependency><groupId>io.quarkus</groupId>
  <artifactId>quarkus-smallrye-health</artifactId></dependency>
<dependency><groupId>org.apache.camel.quarkus</groupId>
  <artifactId>camel-quarkus-direct</artifactId></dependency>
<!-- plus the specific camel-quarkus-* component extensions in use -->
```

Manage versions through the Quarkus BOM (`quarkus-bom` import), never
per-dependency versions. Native image (`-Dnative`) changes reflection/
resource rules: register reflection config, test the native binary, and
expect some libraries to need substitutions — decide early if native is
a requirement.

## Best-practice summary + verification

Architecture: thin resources, transactional services, repository queries,
DTOs at edges. Events: outbox for reliability, idempotent consumers, DLQ
with alerting. Logging: correlation ids, structured in prod, no secrets/
PII. Async: nothing blocking on the event loop; timeouts everywhere.
Config: profiles + env secrets + typed mappings. Validation: shape at
edge, rules in service, constraints in DB. Transactions: short, explicit,
no remote calls inside. Testing: `@QuarkusTest` for wiring/endpoints,
plain unit tests for services with mocked ports, Testcontainers for
DB/broker integration, route tests with Camel test support.

Gate: `./mvnw verify` green; app boots with prod profile against real
dependencies; `/q/health/ready` reflects a stopped dependency; a poison
message lands in the DLQ; page-size cap and validation errors verified
by request tests.
