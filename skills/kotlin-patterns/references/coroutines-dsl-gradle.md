# Coroutines, Flow, DSLs, and Gradle depth

## Structured concurrency patterns
```kotlin
suspend fun loadProfile(id: Long): Profile = coroutineScope {
    val user = async { userRepository.find(id) }
    val posts = async { postRepository.byAuthor(id) }
    val notifications = async {
        runCatching { notificationService.unread(id) }
            .getOrDefault(emptyList())     // non-critical: degrade, don't fail all
    }
    Profile(user.await(), posts.await(), notifications.await())
}
```
If `user` fails, siblings are cancelled and the exception propagates —
no orphan work, no half-built profile. Use `supervisorScope` only when
child failures genuinely must not cancel siblings (independent widgets),
and handle each child's failure explicitly there.

Dispatcher discipline: inject `CoroutineDispatcher`s (constructor
parameters with defaults) so tests substitute test dispatchers. Blocking
calls (JDBC, file IO, `Thread.sleep`, Java libraries) go inside
`withContext(Dispatchers.IO)`; CPU-bound transforms on `Dispatchers.Default`
with `ensureActive()` checks in long loops.

## Cancellation and cleanup
```kotlin
suspend fun processWithResource() {
    val resource = acquireResource()
    try {
        resource.process()                 // suspends; may be cancelled
    } finally {
        withContext(NonCancellable) { resource.release() }
    }
}

suspend fun searchLoop(query: String) {
    while (currentCoroutineContext().isActive) {
        val page = fetchNextPage(query)
        emit(page)
        ensureActive()
    }
}
```
Rules: cancellation is cooperative; `finally` runs on cancel; essential
short cleanup may use `NonCancellable`, long work there defeats
cancellation; never swallow `CancellationException`.

## Flow patterns
```kotlin
fun observeUsers(): Flow<List<User>> =
    repository.usersFlow()
        .map { users -> users.filter { it.isActive() } }
        .distinctUntilChanged()
        .flowOn(Dispatchers.IO)

class SessionViewModel {
    private val _state = MutableStateFlow<UiState>(UiState.Loading)
    val state: StateFlow<UiState> = _state.asStateFlow()
    private val _events = MutableSharedFlow<String>(extraBufferCapacity = 16)
    val events: SharedFlow<String> = _events.asSharedFlow()
}
```
StateFlow for state (always has a value, conflates), SharedFlow for
events (configure replay/buffer deliberately), plain Flow for cold
streams. Collect in lifecycle-aware scopes; `collectLatest` when only the
newest value matters (search-as-you-type); `combine`/`zip` for joining
streams; `catch` for error mapping at the right layer. A Flow that is
never collected does nothing — cold by design.

## DSL builder with @DslMarker
```kotlin
@DslMarker annotation class HtmlDsl

@HtmlDsl class Head { var title: String = "" }
@HtmlDsl class Body { val lines = mutableListOf<String>()
                      fun p(text: String) { lines += text } }
@HtmlDsl class Html {
    val head = Head(); val body = Body()
    fun head(block: Head.() -> Unit) = head.apply(block)
    fun body(block: Body.() -> Unit) = body.apply(block)
}
fun html(block: Html.() -> Unit): Html = Html().apply(block)

val page = html {
    head { title = "Report" }
    body { p("First line"); p("Second line") }
}
```
`@DslMarker` stops `body { head { } }` from silently resolving to the
outer receiver. Configuration DSLs follow the same shape: builder collects,
`build()` validates (required fields, ranges) and returns immutable config.

## Gradle Kotlin DSL
```kotlin
// build.gradle.kts
plugins {
    kotlin("jvm") version "2.0.21"
    application
}
repositories { mavenCentral() }
dependencies {
    implementation("org.jetbrains.kotlinx:kotlinx-coroutines-core:1.9.0")
    testImplementation(kotlin("test"))
    testImplementation("io.kotest:kotest-runner-junit5:5.9.1")
}
kotlin { jvmToolchain(21) }
tasks.test { useJUnitPlatform() }
application { mainClass.set("com.example.MainKt") }
```
Multi-module: version catalog `gradle/libs.versions.toml`, convention
plugins in `buildSrc`/`build-logic`, `api` vs `implementation` chosen by
whether types leak into consumers' compile classpath. Pin the toolchain
so CI and laptops compile identically.

## Decision table: which construct?
| Need | Reach for |
|---|---|
| Closed set of variants/states | sealed class/interface + exhaustive `when` |
| Identity-less value | data class (or value class for one field) |
| Optional value | nullable type + `?.`/`?:`, not sentinel/null-object hacks |
| Expected failure | sealed Result type |
| Programming error | `require`/`check`/exception |
| Parallel suspend work | `coroutineScope` + `async` |
| Stream of values | Flow / StateFlow / SharedFlow |
| Large lazy pipeline | Sequence |
| Nested structure building | DSL with `@DslMarker` |
| Reuse implementation | delegation `by` |
