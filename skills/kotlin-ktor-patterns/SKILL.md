---
name: kotlin-ktor-patterns
description: Ktor server development — routing DSL, plugins, JWT auth, Koin DI, kotlinx.serialization, WebSockets, validation, configuration, and testApplication tests. Use when building or reviewing a Ktor backend.
---

# Ktor Server Patterns

Structure by feature, configure by plugin, keep route handlers thin:
parse/validate → call service → respond. Business rules live in services
that know nothing about `ApplicationCall`. Full code patterns:
[references/patterns.md](references/patterns.md); auth/config/testing depth:
[references/auth-config-testing.md](references/auth-config-testing.md).

## When to use
Building/reviewing a Ktor HTTP server: routing DSL, plugins (Auth, CORS,
ContentNegotiation, StatusPages, WebSockets), REST APIs, Koin DI,
kotlinx.serialization, `testApplication` tests, YAML/HOCON configuration.

## Project layout and entry point
```
src/main/kotlin/com/example/
  Application.kt        # main() + Application.module()
  plugins/              # Serialization, Security, Routing, CORS, DI, StatusPages
  features/users/       # routes + service + models per feature
  features/auth/
  db/                   # database setup, repositories
src/main/resources/application.yaml
src/test/kotlin/...     # testApplication tests mirroring features
```
`main()` starts the embedded server (Netty/CIO) or `EngineMain` reads
`application.yaml` modules list. `Application.module()` installs plugins in
a deliberate order — DI and serialization before routing that depends on
them, StatusPages early so plugin errors are also formatted:
```kotlin
fun Application.module() {
    configureDI()
    configureSerialization()
    configureAuthentication()
    configureStatusPages()
    configureCORS()
    configureWebSockets()
    configureRouting()
}
```
Each `configureX()` is an `Application` extension in `plugins/`, keeping
`module()` a readable table of contents.

## Routing DSL
- Group with `route("/users") { get { }; post { }; route("/{id}") { ... } }`;
  feature route functions are `Route` extensions (`fun Route.userRoutes()`)
  composed inside `routing { }`.
- Read path params `call.parameters["id"]`, query
  `call.request.queryParameters["q"]`, headers via `call.request.headers`.
  Convert and validate immediately (`toLongOrNull() ?: throw
  BadRequestException(...)`) — never let a raw string id reach the service.
- Body: `call.receive<CreateUserRequest>()`; respond
  `call.respond(HttpStatusCode.Created, user)` or `call.respondText`.
  Every branch must respond exactly once; a handler that falls through
  without responding hangs the client.
- Authenticated subtrees: `authenticate("jwt") { route("/me") { ... } }` —
  protection is structural, visible in the route tree, not a check someone
  can forget inside a handler.
- Keep handlers thin: no SQL, no business branching beyond request-shape
  validation. If a handler needs a comment explaining a rule, the rule
  belongs in the service.

## Content negotiation and serialization
Install `ContentNegotiation { json(Json { ignoreUnknownKeys = true;
isLenient = false; encodeDefaults = true }) }` with
kotlinx.serialization. Models are `@Serializable` data classes; separate
request/response DTOs from persistence entities so internal fields never
leak by accident. Custom serializers (`KSerializer<T>`, e.g. `Instant` as
ISO-8601 string, money as minor units) are registered in the `Json` module
or annotated `@Serializable(with = ...)`. Decide unknown-key policy
deliberately: ignoring is forward-compatible; strict catches client bugs.
Version the API shape consciously — renaming a serialized field is a
breaking change unless `@SerialName` pins the wire name.

## Authentication (JWT)
Install `Authentication { jwt("jwt") { realm = ...; verifier(...);
validate { credential -> ... } } }`: verifier built from issuer/audience/
secret-or-JWKS from config, `validate` checks claims (subject present,
audience matches) and returns a principal. Extract identity via a small
extension (`fun ApplicationCall.userId(): Long`) reading the principal's
claims — one place, tested, instead of claim-string literals everywhere.
Auth routes issue tokens after credential verification (password hashing
with a real KDF — bcrypt/argon2 — never plain or fast-hash storage);
login failures return a generic 401 that does not reveal whether the user
exists. Secrets come from environment/config, never source. Short-lived
access tokens + refresh rotation where the product needs sessions;
revocation story decided explicitly (stateless JWTs cannot be un-issued).

## StatusPages: one error shape
Install `StatusPages` mapping exception types to a consistent error body:
`BadRequestException`/validation → 400 with field detail,
`NotFoundException` → 404, auth failures → 401/403, unexpected → 500 with a
correlation id and **no** stack trace or internal message in the body
(log it server-side). Also handle status codes (`status(HttpStatusCode.
NotFound)`) for unmatched routes so API clients never receive HTML errors.

## CORS
Install `CORS` with explicit allowed hosts/methods/headers for browser
clients; `anyHost()` is a development convenience, not a production
setting, and is incompatible with credentialed requests done safely.
Allow `Authorization` and `Content-Type` headers explicitly; set
`maxAgeInSeconds` so preflights are cached.

## Koin dependency injection
Modules declare `single { }` (services, repositories, DB), `factory { }`
(per-request objects), bound to interfaces where substitution matters.
Install `Koin { modules(appModule) }` before routing; routes obtain
dependencies with `by inject<Service>()` or constructor-style parameters
on the route function — the latter makes tests trivial. Testing: start
Koin with a test module overriding bindings with fakes/mocks (MockK), or
use `koinTest`/`checkModules`. Circular dependencies surface at startup —
treat that as the design feedback it is.

## Request validation
Validate DTOs at the boundary: a `validate()` extension or the
RequestValidation plugin checking blank names, email shape, ranges,
collection sizes; failures throw/return 400 with per-field messages.
Validation of *shape* in the route/DTO; validation of *state* (email
already taken, insufficient balance) in the service, mapped to 409/422.
Never trust client-supplied ids/roles in the body — identity comes from
the token.

## WebSockets
Install `WebSockets` (ping period/timeout, max frame size). Route with
`webSocket("/chat") { for (frame in incoming) { ... } }`; track sessions
in a concurrent collection, broadcast with care for slow consumers, and
always clean up in `finally` (remove session, close). Authenticate the
upgrade request (token header/query per your threat model), validate
frame types (`Frame.Text` vs binary), and cap message size — an unbounded
frame is a memory DoS. Shared mutable session sets need thread-safe
structures (`ConcurrentHashMap.newKeySet()`), not a plain `LinkedHashSet`.

## Configuration
`application.yaml`: `ktor.application.modules`, `ktor.deployment.port`
(and host), plus app sections (`jwt.secret/issuer/audience/realm`,
`database.url/driver/maxPoolSize`). Read via
`environment.config.property("jwt.issuer").getString()` /
`propertyOrNull` with explicit defaults only where safe. Environment
variables override secrets in deployment (`$JWT_SECRET` style substitution
or your platform's secret injection); fail fast at startup on missing
required config rather than 500-ing per request.

## Testing with testApplication
`testApplication { application { module() }; client.get("/users") ... }`
runs the real plugin/route stack in-process. Install `ContentNegotiation`
on the test client for JSON bodies. Authenticated tests: mint a test JWT
with the test secret or override the auth config in a test module; assert
401 without token, 403 wrong role, 200 with. Override Koin bindings with
fakes so route tests do not need a database. Test the error shape, not
only status codes.

## Quick reference
| Pattern | Use |
|---|---|
| `route("/path") { get { } }` | grouped routes |
| `call.receive<T>()` | deserialize body |
| `call.respond(status, body)` | respond |
| `call.parameters["id"]` / `call.request.queryParameters["q"]` | params |
| `install(Plugin) { }` | plugin setup |
| `authenticate("name") { }` | protected subtree |
| `by inject<T>()` | Koin injection |
| `testApplication { }` | integration tests |

Ktor is coroutines + DSLs: routes thin, logic in services, DI via Koin,
proof via `testApplication`.

## Pitfalls
Blocking JDBC/file IO on the event-loop dispatcher without
`withContext(Dispatchers.IO)`; catching `CancellationException` and
swallowing it; `anyHost()` CORS in prod; secrets in `application.yaml`
committed to Git; DTO = entity leakage; handlers that sometimes don't
respond; WebSocket sessions never removed.

## Verification gate
- [ ] Route tree shows auth structure; every handler responds once
- [ ] Error shape consistent incl. 404/500; no internals leaked
- [ ] Config/secrets from environment; startup fails fast when missing
- [ ] testApplication covers auth, validation, and happy paths
