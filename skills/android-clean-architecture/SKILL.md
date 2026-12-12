---
name: android-clean-architecture
description: Structure Android and Kotlin Multiplatform apps in clean layers — pure-Kotlin domain with use cases and repository interfaces, data layer with Room/SQLDelight/Ktor behind mappers, presentation with ViewModels, and DI via Hilt or Koin. Use when laying out modules, deciding where logic lives, wiring data flow, or untangling framework code from business rules.
---

# Android Clean Architecture

The point of layering is dependency direction: business rules depend on
nothing, everything else depends inward. When that holds, you can test the
domain on the JVM in milliseconds, swap Room for SQLDelight without
touching a use case, and reason about a feature without reading the whole
app. When it leaks — entities in the UI, Android imports in domain — every
change becomes archaeology.

## Module Layout

```
app/              entry point, DI wiring, Application class
core/             shared error types, small utilities (depends on nothing)
domain/           models, repository interfaces, use cases (pure Kotlin)
data/             repository impls, data sources, DB, network, mappers
presentation/     screens, ViewModels, UI state, navigation
design-system/    reusable Compose components, theme
feature/<name>/   optional per-feature modules for larger apps
```

Dependency rules, enforced by Gradle module boundaries (not convention):

```
app → presentation, data, domain, core
presentation → domain, design-system, core
data → domain, core
domain → core (or nothing)     ← never data, presentation, or Android
```

Start with fewer modules in a small app (a package boundary with the same
rules beats five empty modules), but keep the direction from day one —
retrofitting it later is the expensive path.

## Domain Layer: Pure Kotlin, No Framework

Models are plain data classes — no Room annotations, no serialization
frameworks, no Android types:

```kotlin
data class Reading(val id: String, val title: String, val tags: List<String>,
                   val status: Status)
enum class Status { QUEUED, READING, FINISHED }
```

Repository *interfaces* live here; implementations live in data:

```kotlin
interface ReadingRepository {
    suspend fun byTag(tag: String): Result<List<Reading>>
    fun observeAll(): Flow<List<Reading>>
}
```

Each use case is one business operation, callable via `operator fun invoke`.
Use cases earn their keep when logic is shared, non-trivial, or needs
testing in isolation; a use case that only forwards one repository call
forever, with no logic and one caller, is ceremony — inline it until it
grows. Flow-returning use cases suit observable state; `suspend` suits
one-shot work.

## Data Layer: Where Frameworks Live

Repository implementations coordinate local/remote sources and own the
caching policy (e.g. fetch remote → write local → emit local as source of
truth, so UI always observes one consistent stream):

```kotlin
class ReadingRepositoryImpl(
    private val local: ReadingLocalSource,
    private val remote: ReadingRemoteSource,
) : ReadingRepository {
    override suspend fun byTag(tag: String): Result<List<Reading>> = runCatching {
        val fresh = remote.fetch(tag)
        local.upsert(fresh.map { it.toEntity() })
        local.byTag(tag).map { it.toDomain() }
    }
    override fun observeAll() = local.observeAll().map { rows -> rows.map { it.toDomain() } }
}
```

**Mappers are the border guards.** DTOs (network) and entities (DB) never
cross into domain/presentation; extension functions (`toDomain()`,
`toEntity()`) convert at the boundary. This is what makes swapping a
backend field or DB schema a data-layer-only change. Handle enum/status
parsing defensively in mappers — an unknown server value should map to a
safe default or a typed error, not crash via `valueOf`.

Storage/network choices by target:
- **Android-only:** Room (entities, DAOs with `Flow` queries, `@Upsert`).
- **KMP shared:** SQLDelight (`.sq` files, generated type-safe queries).
- **Network:** Ktor client with content negotiation (`ignoreUnknownKeys`
  for forward compatibility), logging at header level in debug only —
  never log bodies containing user data in production.

Keep data sources focused (one per source); a repository impl that grows
past coordination into business rules is a sign logic belongs in a use case.

## Presentation

ViewModels depend on use cases (or repositories, for trivial reads),
expose immutable UI state (`StateFlow<UiState>`), and map domain results
to UI models/messages. Business decisions don't live here — if a ViewModel
contains a rule you'd want to unit-test without Android, extract it.
Structured concurrency only: `viewModelScope`, injected dispatchers for
testability, no `GlobalScope`.

## Errors as Values

Propagate failures as typed results rather than exceptions across layers:
Kotlin `Result<T>` for simple cases, or a sealed error type when the UI
must distinguish causes:

```kotlin
sealed interface AppError {
    data class Network(val message: String) : AppError
    data object Unauthorized : AppError
    data class Storage(val message: String) : AppError
}
```

Map infrastructure exceptions to `AppError` in the data layer; presentation
maps `AppError` to user-facing text. Never leak stack traces or raw server
messages to the UI, and never swallow `CancellationException` in
`runCatching` around suspend calls — rethrow it or use a result type that
does.

## Dependency Injection

- **Hilt** for Android-only: `@Binds` interface→impl in modules,
  `@HiltViewModel` with constructor injection.
- **Koin** for KMP: modules per layer (`domainModule`, `dataModule`,
  `presentationModule`), `single<Repo> { Impl(get(), get()) }`,
  `viewModelOf(::ListViewModel)`.
Either way, the composition root is the app module; domain/data code
receives dependencies via constructors and never reaches for a service
locator.

For multi-module KMP builds, Gradle convention plugins
(`build-logic/…/kmp-library.gradle.kts`) keep target/dependency config in
one place instead of copy-pasted per module.

## Verification Gate

- Domain module compiles/tests with no Android dependency — prove it by
  running its JVM tests.
- No entity/DTO type appears in presentation or domain signatures (grep).
- A feature's flow (UI → ViewModel → use case → repository → source) can
  be traced without circular module dependencies.
- Error path demonstrated: airplane-mode fetch yields a typed error state,
  not a crash or infinite spinner.

## Pitfalls

- Android/framework imports creeping into domain "just for one annotation".
- Fat repositories absorbing business rules; fat ViewModels doing the same.
- Exposing DB entities to Compose because mapping felt tedious.
- `runCatching` swallowing cancellation; unstructured coroutines.
- Over-modularizing a small app into ceremony, or under-modularizing until
  everything depends on everything.

Deep dive: [references/deep-dive.md](references/deep-dive.md) — detail checklist, worked examples, decision tables, verification.
