# Kotlin code patterns (original examples)

## Null safety and immutability
```kotlin
data class User(val id: Long, val name: String, val email: String?)

fun greeting(user: User?): String {
    val name = user?.name?.trim()?.takeIf { it.isNotEmpty() } ?: "guest"
    return "Hello, $name"
}

fun sendReceipt(user: User) {
    val email = user.email ?: return          // early return, no !!
    mailer.send(email, receiptFor(user))
}

val renamed = user.copy(name = "Ada Lovelace")  // original untouched
```

## Sealed result and exhaustive when
```kotlin
sealed interface ApiResult<out T> {
    data class Success<T>(val data: T) : ApiResult<T>
    data class HttpError(val code: Int, val message: String) : ApiResult<Nothing>
    data object NetworkError : ApiResult<Nothing>
}

fun render(result: ApiResult<User>): String = when (result) {
    is ApiResult.Success -> "Welcome ${result.data.name}"
    is ApiResult.HttpError -> "Server error ${result.code}"
    ApiResult.NetworkError -> "You appear to be offline"
    // no else: adding a variant breaks compilation here, by design
}

sealed interface UiState {
    data object Loading : UiState
    data class Content(val users: List<User>) : UiState
    data class Error(val cause: Throwable) : UiState
}
```

## Scope functions with intent
```kotlin
val config = ServerConfig().apply {          // configure, returns receiver
    port = 8080
    host = "0.0.0.0"
}
val slug = title?.let { it.trim().lowercase().replace(' ', '-') }  // transform
val user = repository.save(newUser).also { log.info("created ${it.id}") }
val summary = with(StringBuilder()) {        // group calls
    append(name); append(" <"); append(email); append(">")
    toString()
}
```

## Extensions and value classes
```kotlin
fun String.toSlug(): String =
    lowercase().replace(Regex("[^a-z0-9]+"), "-").trim('-')

fun User.displayName(): String = name.ifBlank { email ?: "user-$id" }

fun Instant.toLocalDate(zone: ZoneId = ZoneId.systemDefault()): LocalDate =
    atZone(zone).toLocalDate()

@JvmInline
value class UserId(val value: Long) {
    init { require(value > 0) { "UserId must be positive: $value" } }
}

@JvmInline
value class Email(val value: String) {
    init { require("@" in value) { "malformed email: $value" } }
}
```

## Delegation
```kotlin
class Settings(prefs: Preferences) {
    var theme: String by prefs.string("theme", default = "system")
    val expensiveIndex by lazy(LazyThreadSafetyMode.PUBLICATION) {
        buildIndex()
    }
}

interface Repository { fun find(id: Long): User?; fun save(user: User) }
class CachingRepository(
    private val delegate: Repository,
) : Repository by delegate {
    private val cache = mutableMapOf<Long, User>()
    override fun find(id: Long): User? =
        cache[id] ?: delegate.find(id)?.also { cache[id] = it }
}
```

## Collections and sequences
```kotlin
val activeNames = users.filter { it.isActive() }.map { it.name }
val byDomain = users.groupBy { it.email?.substringAfter('@') }
val (admins, members) = users.partition { it.isAdmin }
val first = users.firstOrNull { it.id == targetId }
val total = orders.sumOf { it.totalCents }

val firstMatch = generateSequence(1) { it + 1 }
    .map { expensiveCheck(it) }
    .first { it.isValid }        // lazy: stops at first match

val bigPipeline = records.asSequence()
    .filter { it.isActive }
    .map { it.toDto() }
    .take(50)
    .toList()
```

## Error handling at boundaries
```kotlin
fun register(name: String, email: String): ApiResult<User> {
    require(name.isNotBlank()) { "name must not be blank" }
    check(registrationOpen) { "registration is closed" }
    return try {
        ApiResult.Success(repository.create(name, Email(email)))
    } catch (e: DuplicateEmailException) {
        ApiResult.HttpError(409, "email already registered")
    }
}

fun ApiError.toStatusCode(): Int = when (this) {
    ApiError.NotFound -> 404
    ApiError.Conflict -> 409
    ApiError.Validation -> 422
}
```
