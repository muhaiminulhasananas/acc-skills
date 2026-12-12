# Android clean architecture deep dive: concrete layer code

## Detail checklist (all must be handled)

1. Activate: structuring Android/KMP modules; UseCases, Repositories,
   DataSources; data flow across domain/data/presentation; Koin or Hilt DI;
   Room, SQLDelight, Ktor in a layered design. Related:
   `compose-multiplatform-patterns`, `kotlin-coroutines-flows`.
2. Modules: `app` entry/DI/Application, `core` shared utilities + error
   types, `domain` pure Kotlin, `data` impls/sources/DB/network,
   `presentation` screens/ViewModels/UI models/navigation, `design-system`
   Compose components/theme/typography, optional `feature/<name>` modules.
3. Dependencies: app→presentation/domain/data/core; presentation→domain/
   design-system/core; data→domain/core; domain→core or nothing; core→
   nothing. Domain never depends on data, presentation, or any framework.
4. UseCase = one operation, `operator fun invoke`; suspend for one-shot,
   `Flow` for reactive streams.
5. Domain models plain data classes + enums, zero framework annotations.
6. Repository interfaces in domain, implementations in data coordinating
   local/remote sources and caching policy.
7. Mappers as extension functions beside data models; entities/DTOs never
   reach UI; defensive enum parsing at the border.
8. Room (Android): `@Entity`, `@Dao`, suspend queries, `@Upsert`, `Flow`
   observation. SQLDelight (KMP): `.sq` schema + named queries. Ktor:
   content negotiation, logging, default request base URL.
9. DI: Koin modules per layer (KMP) or Hilt `@Binds` + `@HiltViewModel`
   (Android-only); composition root in app.
10. Errors as values: `Result<T>` or sealed `Try`/error type mapped to UI
    state in ViewModel; cancellation never swallowed.
11. Gradle convention plugins for KMP target/dependency config.
12. Anti-patterns: framework imports in domain; entities/DTOs in UI;
    business logic in ViewModels; `GlobalScope`/unstructured coroutines;
    fat repositories (split DataSources); circular module dependencies.

## Concrete shapes (illustrative item feature)

Domain: `data class Item(id, title, description, tags: List<String>,
status: Status, category)` with `enum Status { DRAFT, ACTIVE, ARCHIVED }`;
`interface ItemRepository { suspend fun getItemsByCategory(category):
Result<List<Item>>; suspend fun saveItem(item): Result<Unit>; fun
observeItems(): Flow<List<Item>> }`. Use cases wrap single operations:
`GetItemsByCategoryUseCase(repository)` with suspend `invoke`, and a
Flow-returning `ObserveUserProgressUseCase` for streams.

Data: `ItemRepositoryImpl(local, remote)` fetches remote, upserts mapped
entities locally, then reads local as source of truth; `observeItems()`
maps entity flow to domain. Mappers convert storage encodings at the
border — e.g. tags stored pipe-joined (`tags.split("|")` /
`joinToString("|")`), status stored as string and parsed defensively
(unknown value → safe default/typed error, not a `valueOf` crash).

Room entity mirrors storage, not domain: `@Entity(tableName="items")` with
`@PrimaryKey id` and string columns; DAO exposes `getByCategory`,
`@Upsert upsert(items)`, `observeAll(): Flow<...>`. SQLDelight equivalent:
`Item.sq` with `CREATE TABLE`, labelled `getByCategory`, `upsert`
(`INSERT OR REPLACE`), `observeAll` queries generating type-safe code.
Ktor remote source: `client.get("api/items") { parameter("category", c) }
.body()`; client installs `ContentNegotiation { json(Json {
ignoreUnknownKeys = true }) }`, header-level `Logging` (debug only), and
`defaultRequest { url(base) }`.

DI wiring: Koin `domainModule` factories for use cases, `dataModule`
`single<ItemRepository> { ItemRepositoryImpl(get(), get()) }` plus sources,
`presentationModule` `viewModelOf(::ItemListViewModel)`. Hilt equivalent:
abstract module `@InstallIn(SingletonComponent::class)` with `@Binds`
interface→impl, `@HiltViewModel` constructor injection.

Errors: sealed `Try<T>` (`Success`/`Failure(AppError)`) with `AppError`
variants Network/Database/Unauthorized; ViewModel launches in
`viewModelScope`, folds result into immutable UI state (`copy(items=…)`
or `copy(error=…)`), never leaks raw exceptions to Compose.

Convention plugin `build-logic/.../kmp-library.gradle.kts` applies the
multiplatform plugin, declares android + iOS targets
(`iosX64/iosArm64/iosSimulatorArm64`), shared `commonMain`/`commonTest`
deps; modules just `plugins { id("kmp-library") }`.

## Decision table and verification

| Situation | Choice |
|---|---|
| Android-only, annotation DI already present | Hilt + Room |
| Shared iOS/Android logic | KMP + SQLDelight + Koin + Ktor |
| One-caller forwarding use case | Inline until logic appears |
| Offline-first list | Remote→local write, UI observes local Flow |

Verify: domain JVM tests pass with no Android classpath; grep proves no
entity/DTO in presentation signatures; airplane-mode path yields typed
error state; module graph acyclic (`gradle dependencies`); mapper tests
cover unknown status and empty tag list round-trips.
