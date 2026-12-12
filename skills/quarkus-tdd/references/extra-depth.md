# Extra depth: security, reactive, contract, and native testing

## Security testing
Distinguish three cases on every protected endpoint: unauthenticated
(401), authenticated wrong role/owner (403), authorised (200). Use
`@TestSecurity(user = "alice", roles = {"buyer"})` for role checks and
`@OidcSecurity` claims for tenant/claim-based rules; keep at least one
test with a real token from the identity provider (Dev Services Keycloak)
so token validation itself is proven, not only the annotation. Test
ownership rules in the service layer as unit tests (user A cannot read
user B's order) — role annotations do not express ownership. Security
disabled in a test profile is acceptable for pure business tests only if
a dedicated security test class runs with it enabled; a suite that never
enables security ships endpoints untested for auth.

## Reactive and Mutiny testing
For `Uni`/`Multi` pipelines use `UniAsserter`/`MultiAsserter` from
`quarkus-test-vertx` or block with timeout in tests
(`.await().atMost(Duration.ofSeconds(2))`) — never subscribe and sleep.
Test failure propagation, timeout (`ifNoItem().after(...)`), retry counts
with a failing-then-succeeding stub, and backpressure-sensitive operators
where used. REST endpoints returning `Uni` get the same REST Assured
contract tests; streaming endpoints (SSE) assert event sequence and
completion. Virtual-time control is limited in Mutiny — design retry/
timeout durations injectable so tests use milliseconds, not seconds.

## Contract and schema testing
Consumer-driven contracts or OpenAPI snapshot tests catch breaking API
changes in CI: generate OpenAPI from the app, diff against the committed
spec, fail on removed fields/status codes. Event schemas (Avro/JSON
Schema) get compatibility checks in the build; producer tests assert
emitted events validate against the schema, consumer tests replay
recorded events including older versions. Serialisation tests pin field
names and null handling — a renamed JSON field is a breaking change that
unit tests of the service will never catch.

## Test data and isolation at scale
Builders with defaults + named overrides beat shared SQL fixtures that
nobody dares change. For integration tests, unique data per test
(random suffixes) plus truncation of only touched tables beats full
database resets for speed; Flyway `clean` between classes is the heavy
hammer. Parallel execution (`quarkus.test` parallel settings / Surefire
forks) requires port and database isolation — Dev Services containers are
shared per profile, so parallel tests must not assume exclusive state.
Measure suite time by layer; when `@QuarkusTest` count grows, each new
profile is another boot — consolidate profiles ruthlessly.

## Native image and packaging checks
If shipping native: `@NativeImageTest` integration tests in CI (not every
PR if build time forbids — nightly plus release branches), reflection
registration verified for DTOs/serialisers, resource files included via
`quarkus.native.resources.includes`. JVM-mode green proves nothing about
native reflection gaps. Also test the packaged artifact shape you ship
(uber-jar vs fast-jar) at least in smoke tests: config file locations and
profile activation differ between dev mode and packaged runs.

## Worked example: conditional flow + never-called assertion
```java
@Test
void givenFraudFlag_whenCheckout_thenPaymentNeverAttempted() {
    when(fraud.check(any())).thenReturn(FraudDecision.BLOCK);
    var ex = assertThrows(CheckoutBlockedException.class,
            () -> service.checkout(cart()));
    assertThat(ex.getMessage()).contains("blocked");
    verify(payments, never()).charge(any());
    verify(orders, never()).save(any());
}

@Test
void givenRetryableGatewayError_whenPay_thenRetriesOnceAndSucceeds() {
    when(payments.charge(any()))
        .thenThrow(new GatewayTimeout())
        .thenReturn(new Receipt("r-1"));
    assertThat(service.pay(cart()).id()).isEqualTo("r-1");
    verify(payments, times(2)).charge(any());
}
```
Conditional branches (fraud, stock, limits) are where never-called
assertions earn their keep: the expensive/dangerous downstream call must
provably not happen on the blocked path.

## Coverage review practice
Read the JaCoCo report by package: domain branches uncovered = missing
edge tests; generated/config excluded explicitly; resource-layer coverage
from REST Assured counts wiring, not rules. Mutation testing (PIT) on
critical modules periodically finds assertions that cover lines without
checking effects — a surviving mutant in pricing/permission code is a
test bug report. Track coverage trend, not only threshold: a slow slide
means new code is arriving untested.
