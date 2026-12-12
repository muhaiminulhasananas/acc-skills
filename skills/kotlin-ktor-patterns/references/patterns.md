# Ktor code patterns (original examples)

## Routing with validation and thin handlers
```kotlin
fun Route.userRoutes(users: UserService) {
    route("/users") {
        get {
            val limit = call.request.queryParameters["limit"]
                ?.toIntOrNull()?.coerceIn(1, 100) ?: 20
            call.respond(users.list(limit))
        }
        post {
            val req = call.receive<CreateUserRequest>()
            req.validate()                       // throws BadRequestException
            val created = users.create(req)
            call.respond(HttpStatusCode.Created, created)
        }
        route("/{id}") {
            get {
                val id = call.parameters["id"]?.toLongOrNull()
                    ?: throw BadRequestException("id must be numeric")
                call.respond(users.get(id))      // throws NotFoundException
            }
            put {
                val id = call.parameters["id"]?.toLongOrNull()
                    ?: throw BadRequestException("id must be numeric")
                call.respond(users.update(id, call.receive()))
            }
            delete {
                val id = call.parameters["id"]?.toLongOrNull()
                    ?: throw BadRequestException("id must be numeric")
                users.delete(id)
                call.respond(HttpStatusCode.NoContent)
            }
        }
    }
}

@Serializable
data class CreateUserRequest(val name: String, val email: String) {
    fun validate() {
        val errors = buildList {
            if (name.isBlank()) add("name must not be blank")
            if ("@" !in email) add("email is malformed")
        }
        if (errors.isNotEmpty()) throw ValidationException(errors)
    }
}
```

## Serialization and a custom serializer
```kotlin
fun Application.configureSerialization() {
    install(ContentNegotiation) {
        json(Json {
            ignoreUnknownKeys = true
            encodeDefaults = true
            serializersModule = SerializersModule {
                contextual(Instant::class, InstantSerializer)
            }
        })
    }
}

object InstantSerializer : KSerializer<Instant> {
    override val descriptor =
        PrimitiveSerialDescriptor("Instant", PrimitiveKind.STRING)
    override fun serialize(encoder: Encoder, value: Instant) =
        encoder.encodeString(value.toString())          // ISO-8601
    override fun deserialize(decoder: Decoder): Instant =
        Instant.parse(decoder.decodeString())
}

@Serializable
data class UserResponse(
    val id: Long,
    @SerialName("display_name") val displayName: String,
    val createdAt: Instant,
)
```

## StatusPages and CORS
```kotlin
fun Application.configureStatusPages() {
    install(StatusPages) {
        exception<ValidationException> { call, cause ->
            call.respond(HttpStatusCode.BadRequest,
                ErrorBody("validation_failed", cause.errors))
        }
        exception<NotFoundException> { call, _ ->
            call.respond(HttpStatusCode.NotFound,
                ErrorBody("not_found", listOf("resource not found")))
        }
        exception<Throwable> { call, cause ->
            call.application.log.error("unhandled", cause)
            call.respond(HttpStatusCode.InternalServerError,
                ErrorBody("internal_error", listOf("unexpected error")))
        }
        status(HttpStatusCode.NotFound) { call, _ ->
            call.respond(HttpStatusCode.NotFound,
                ErrorBody("not_found", listOf("route not found")))
        }
    }
}

fun Application.configureCORS() {
    install(CORS) {
        allowHost("app.example.com", schemes = listOf("https"))
        allowMethod(HttpMethod.Put); allowMethod(HttpMethod.Delete)
        allowHeader(HttpHeaders.Authorization)
        allowHeader(HttpHeaders.ContentType)
        maxAgeInSeconds = 3600
    }
}
```

## Koin modules and route injection
```kotlin
val appModule = module {
    single { DatabaseFactory.connect(get()) }
    single<UserRepository> { ExposedUserRepository(get()) }
    single { UserService(get()) }
    single { AuthService(get(), get()) }
}

fun Application.configureDI() {
    install(Koin) { modules(appModule) }
}

fun Application.configureRouting() {
    val users: UserService by inject()
    routing {
        healthRoutes()
        authRoutes()
        authenticate("jwt") { userRoutes(users) }
    }
}
```
Prefer passing services as parameters to route functions (as above): tests
can call `userRoutes(fakeService)` without starting Koin at all.

## WebSocket chat with safe session handling
```kotlin
fun Application.configureWebSockets() {
    install(WebSockets) {
        pingPeriod = 15.seconds
        timeout = 30.seconds
        maxFrameSize = 64 * 1024
        masking = false
    }
}

fun Route.chatRoutes() {
    val sessions = ConcurrentHashMap.newKeySet<DefaultWebSocketSession>()
    webSocket("/chat") {
        sessions += this
        try {
            for (frame in incoming) {
                if (frame is Frame.Text) {
                    val text = frame.readText().take(2000)
                    sessions.forEach { it.send(Frame.Text(text)) }
                }
            }
        } finally {
            sessions -= this
        }
    }
}
```
Production additions: authenticate before adding to the set, per-user
rate limiting, backpressure for slow consumers (drop or disconnect rather
than buffering unboundedly), and structured message DTOs instead of raw text.
