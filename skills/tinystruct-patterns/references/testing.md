# tinystruct Testing Patterns

## Setup reality: singleton registry

`ActionRegistry` is a singleton. Tests must: instantiate the application, provide a `Settings` object (triggers `init()` and registration), invoke actions, and reset/isolate registry state between tests that register conflicting actions. Order-dependent tests are the symptom of skipped isolation — run suite in random order occasionally to expose it.

```java
class GreeterTest {
    private Greeter app;
    @BeforeEach void setUp() {
        app = new Greeter();
        app.init(new Settings());   // exact API per version
    }
    @Test void greetsByName() {
        assertEquals("Hello, Ana", app.greet("Ana"));
    }
}
```

JUnit 5 assumed; adapt to project runner.

## What to test, at which level

- **Action logic (unit):** call methods directly with parameters; assert return Builders/values and error behavior. Fast, majority of tests.
- **Routing/binding (integration):** dispatch through registry with CLI-style args and HTTP-style params; assert both bind correctly, method restrictions enforced, unknown action errors cleanly.
- **HTTP behavior:** start server on ephemeral port in test, real HTTP calls for status/headers/cookies/SSE/upload paths. Fewer, critical paths.
- **Persistence:** test DB, CRUD/criteria/pagination/rollback (see database.md).
- **JSON:** Builder round-trips, Builders (not List<Builder>) serialization, malformed input handling.

## Dual-mode testing

Every dual-mode action gets both transports tested: CLI argument shape and HTTP parameter shape bind differently and break independently. Transport-branching actions (login) assert both branches: cookie set over HTTP, token returned on CLI, shared auth logic identical outcomes.

## Test data and isolation

Fresh Settings/registry per test class or method as needed; test DB reset between tests; temp dirs for upload/static tests; fake outbound HTTP (stub server) — never live third-party calls. Time-dependent logic: inject clock or set explicit timestamps. Random: seed.

## SSE/upload/session tests

SSE: connect client, trigger event, assert received payload + heartbeat, disconnect and assert server cleanup (no leaked listeners — check via subsequent behavior/logs). Upload: multipart request with fixture files (valid, oversized, wrong type, path-traversal filename `../../etc/passwd` must be neutralized). Session: login sets cookie with flags, subsequent request authenticated, logout/expiry invalidates, fixation check (ID changes on login).

## Verification checklist

Tests pass isolated and in suite order · both transports covered for dual-mode actions · error shapes/status asserted · persistence rollback proven · upload validation cases covered · no test touches prod/dev data or live external services.

## Pitfalls

Registry state leakage · testing only CLI path for web actions · autocreate schema diverging from prod migrations · sleep-based SSE/async waits (poll with timeout instead) · asserting raw JSON strings (key order) instead of parsed Builders.
