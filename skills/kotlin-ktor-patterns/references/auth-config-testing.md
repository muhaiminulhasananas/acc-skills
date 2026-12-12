# Auth, configuration, and testing depth

## JWT authentication end to end
```kotlin
data class JwtConfig(val secret: String, val issuer: String,
                     val audience: String, val realm: String)

fun Application.configureAuthentication() {
    val cfg = environment.config
    val jwt = JwtConfig(
        secret = cfg.property("jwt.secret").getString(),
        issuer = cfg.property("jwt.issuer").getString(),
        audience = cfg.property("jwt.audience").getString(),
        realm = cfg.property("jwt.realm").getString(),
    )
    install(Authentication) {
        jwt("jwt") {
            realm = jwt.realm
            verifier(JWT.require(Algorithm.HMAC256(jwt.secret))
                .withIssuer(jwt.issuer)
                .withAudience(jwt.audience)
                .build())
            validate { cred ->
                if (cred.payload.subject.isNullOrBlank()) null
                else JWTPrincipal(cred.payload)
            }
            challenge { _, _ ->
                call.respond(HttpStatusCode.Unauthorized,
                    ErrorBody("unauthorized", listOf("valid token required")))
            }
        }
    }
}

fun ApplicationCall.userId(): Long =
    principal<JWTPrincipal>()?.payload?.subject?.toLongOrNull()
        ?: throw UnauthorizedException()

fun Route.authRoutes(auth: AuthService) {
    route("/auth") {
        post("/login") {
            val req = call.receive<LoginRequest>()
            call.respond(auth.login(req))   // generic 401 on any failure
        }
        authenticate("jwt") {
            get("/me") { call.respond(auth.profile(call.userId())) }
        }
    }
}
```
Decisions to make explicitly: HMAC shared secret vs RS256/JWKS (multi-service
verification), token lifetime, refresh-token rotation and reuse detection,
clock-skew leeway, and where role/permission claims are checked (route
guard vs service). Authorization (may this user touch *this* resource) is a
service-layer check using `call.userId()` — authentication alone never
implies ownership.

## application.yaml and reading config
```yaml
ktor:
  application:
    modules: [com.example.ApplicationKt.module]
  deployment:
    port: 8080
    host: 0.0.0.0
jwt:
  secret: "$JWT_SECRET:dev-only-change-me"
  issuer: "https://api.example.com/"
  audience: "orders-api"
  realm: "orders"
database:
  url: "jdbc:postgresql://localhost:5432/orders"
  driver: "org.postgresql.Driver"
  maxPoolSize: 10
```
Read once into typed config objects at startup; validate presence and shape
there. `propertyOrNull(...)?.getString()` only for genuinely optional
settings with safe defaults. Pool size relates to DB capacity and instance
count: `instances × maxPoolSize` must stay under the database connection
budget, with headroom for migrations/admin.

## testApplication tests
```kotlin
class UserRoutesTest : FunSpec({
    test("lists users") {
        testApplication {
            application { module() }
            val client = createClient {
                install(ContentNegotiation) { json() }
            }
            val body = client.get("/users").body<List<UserResponse>>()
            body.shouldNotBeEmpty()
        }
    }

    test("rejects unauthenticated access") {
        testApplication {
            application { module() }
            client.get("/users").status shouldBe HttpStatusCode.Unauthorized
        }
    }

    test("authenticated request succeeds") {
        testApplication {
            application { module() }
            val token = mintTestToken(userId = 7)   // test secret/issuer
            val res = client.get("/auth/me") {
                header(HttpHeaders.Authorization, "Bearer $token")
            }
            res.status shouldBe HttpStatusCode.OK
            res.body<UserResponse>().id shouldBe 7
        }
    }
})
```
Koin in tests: `startKoin { modules(testModule) }` overriding repositories
with MockK fakes (`mockk<UserRepository>()`), `stopKoin()` after; or bypass
DI by constructing route functions with fakes directly. Either way, route
tests must not need a live database or network.

## Extra depth: operational concerns
- **Call logging / metrics**: `CallLogging` with MDC correlation ids;
  Micrometer metrics endpoint for request latency/errors; health route
  excluded from noisy logs.
- **Compression**: `Compression { gzip(); deflate() }` for text payloads;
  mind CPU cost and double-compression behind proxies.
- **Rate limiting**: Ktor `RateLimit` plugin per route/IP/user for auth
  and expensive endpoints; return 429 with `Retry-After`.
- **Graceful shutdown**: server `stop(gracePeriod, timeout)` on SIGTERM;
  readiness flips first so load balancers drain before sockets close.
- **Blocking work**: JDBC, file IO, CPU-heavy transforms on
  `Dispatchers.IO`/bounded executor via `withContext`; never block the
  Netty event loop. Exposed/R2DBC choice determines this — know which you use.
- **Request size limits**: cap body size for uploads/JSON to bound memory;
  stream large payloads instead of `receive<ByteArray>()`.
