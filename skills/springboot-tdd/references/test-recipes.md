# Test Recipes (springboot-tdd reference)

## Slice annotations cheat sheet
| Annotation | Loads | Typical use |
| --- | --- | --- |
| (none) + MockitoExtension | nothing | service/domain logic |
| `@WebMvcTest` | controllers, filters, advice | HTTP, validation, JSON, security rules |
| `@DataJpaTest` | JPA, repositories, embedded/container DB | queries, mappings |
| `@JsonTest` | Jackson config | serialization contracts |
| `@RestClientTest` | RestTemplate/WebClient test support | outbound client parsing |
| `@SpringBootTest` | everything | wiring, transactions, end-to-end |
Slice tests replace collaborators with `@MockBean` (or newer equivalents per
Boot version — verify annotation names against your version).

## MockMvc patterns
```java
mvc.perform(get("/api/orders").param("size", "5"))
   .andExpect(status().isOk())
   .andExpect(jsonPath("$.content", hasSize(5)))
   .andExpect(jsonPath("$.totalElements").value(12));

mvc.perform(post("/api/orders").contentType(APPLICATION_JSON).content(json)
        .with(csrf()))                       // cookie-auth apps
   .andExpect(status().isCreated())
   .andExpect(header().exists("Location"));
```
Security: `@WithMockUser(roles = "ADMIN")`, `@WithAnonymousUser`, or real
JWTs via `SecurityMockMvcRequestPostProcessors.jwt()` for resource servers.
Test denials explicitly: anonymous 401, wrong role 403, other tenant 404.

## Testcontainers patterns
- One container definition shared via a base class or `@Testcontainers`
  with static containers; reuse across classes where possible to cut startup.
- `@DynamicPropertySource` wires JDBC URL/credentials; or service-connection
  support in newer Boot versions (verify availability).
- Real engine, production-like version (`postgres:16` class pinning);
  migrations run against it, so schema drift fails tests, not deploys.
- Redis/Kafka containers likewise for cache/messaging behavior; do not mock
  what the test claims to verify.

## Test data builders
```java
class OrderBuilder {
  private String customerRef = "cust-1";
  private List<Line> lines = List.of(new Line("sku-1", 1));
  OrderBuilder withCustomer(String ref) { customerRef = ref; return this; }
  OrderBuilder withLines(Line... ls) { lines = List.of(ls); return this; }
  CreateOrder build() { return new CreateOrder(customerRef, lines); }
}
```
Builders with sensible defaults keep tests one-line-arrange and resilient to
constructor changes. Avoid shared mutable fixtures and giant SQL seed files;
each test creates what it asserts on.

## Assertions
AssertJ for values/collections/exceptions (`assertThatThrownBy`),
`jsonPath` for HTTP bodies, Awaitility-style polling for async outcomes
instead of `Thread.sleep`. Assert observable results; verify interactions
only when the interaction is the behavior (e.g. email dispatched).

## JaCoCo setup shape (Maven)
```xml
<plugin>
  <groupId>org.jacoco</groupId>
  <artifactId>jacoco-maven-plugin</artifactId>
  <executions>
    <execution><goals><goal>prepare-agent</goal></goals></execution>
    <execution><id>report</id><phase>verify</phase>
      <goals><goal>report</goal></goals></execution>
    <execution><id>check</id><phase>verify</phase>
      <goals><goal>check</goal></goals>
      <configuration><rules><rule><limits>
        <limit><counter>BRANCH</counter><value>COVEREDRATIO</value>
        <minimum>0.70</minimum></limit>
      </limits></rule></rules></configuration></execution>
  </executions>
</plugin>
```
Gradle: `jacoco` plugin + `jacocoTestReport` + verification rules.
Exclude generated code/DTOs/config from ratios; review branch coverage on
auth/money/state code specifically. 80% line coverage is a floor convention,
not a quality certificate.

## CI commands and speed
```bash
./mvnw -T 4 test        # parallel modules where safe
./mvnw verify           # integration + coverage gates
./gradlew test jacocoTestReport
```
Keep unit suite under a few minutes; quarantine flaky tests with an owner
and expiry instead of `@Disabled` forever. Deterministic: fixed clocks,
seeded randomness, no network, no order dependence (run with shuffled
order periodically to prove it).

## Anti-patterns with fixes
- Partial mocks / spies on the class under test → extract collaborator.
- `verify(repo).save(any())` as the only assertion → assert returned state.
- H2 for Postgres-specific queries → Testcontainers.
- `@SpringBootTest` for pure logic → plain unit test.
- Sleeping for async → await condition with timeout.
