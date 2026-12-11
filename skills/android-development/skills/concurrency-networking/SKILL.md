---
name: android-concurrency-networking
description: Phase 2 of android-development — production Kotlin coroutines (structured concurrency, lifecycle safety), concurrency review/remediation, and type-safe networking with Retrofit + OkHttp. Use when fetching data, doing background work, fixing a threading/memory-leak bug, or setting up an API layer.
---

# Concurrency & Networking (Android Development, Phase 2)

Async work that is structured, lifecycle-safe, and testable — plus the network layer that feeds it.

## Coroutines — the rules

- **Inject dispatchers, never hardcode them.** `class Repo(private val ioDispatcher: CoroutineDispatcher = Dispatchers.IO)` — never `withContext(Dispatchers.IO)` buried inside a class. Injection is what makes code testable.
- **Main-safe suspend functions.** Data/Domain suspend functions must be callable from `Dispatchers.Main` without blocking; one-shot calls are `suspend`, streams are `Flow`, `withContext` lives inside the repository.
- **Lifecycle-aware collection.** `repeatOnLifecycle(Lifecycle.State.STARTED)` in Activities/Fragments. Never collect a flow directly in `lifecycleScope.launch`; never use `launchWhenStarted`.
- **Never `GlobalScope`.** Work that must outlive a screen uses an injected `applicationScope` tied to the Application lifecycle.
- **Cancellation is cooperative.** Never swallow `CancellationException` in a generic `catch (e: Exception)` — rethrow it. Call `ensureActive()`/`yield()` in tight loops. `CoroutineExceptionHandler` only works for top-level `launch`, never inside `async` or child coroutines.
- **Never expose mutable state.** `MutableStateFlow`/`MutableSharedFlow` stay private; expose read-only `StateFlow`/`Flow`.
- **Callbacks → `callbackFlow`**, always ending with `awaitClose` to unregister the listener.
- **Parallel work:** `coroutineScope { val a = async {…}; val b = async {…}; combine(a.await(), b.await()) }`.
- **Testing:** `runTest` + `StandardTestDispatcher` + `advanceUntilIdle()`.

## Concurrency review (when fixing a bug)

1. Triage first — reproduce, name the symptom (leak, race, missed cancellation, wrong dispatcher), then apply the smallest safe fix.
2. Check in order: dispatcher injection → lifecycle-aware collection → state encapsulation → exception handling → cooperative cancellation → callback conversion.
3. Fix the cause, not the symptom — a `delay()` that masks a race is not a fix.

## Retrofit networking

- `suspend` functions in service interfaces; `@Path`/`@Query`/`@QueryMap` for URLs — never string-concatenate URLs.
- `@Body` for JSON, `@FormUrlEncoded` + `@Field`, `@Multipart` + `@Part` for uploads.
- Return type: direct body (throws `HttpException` on non-2xx) or `Response<T>` (manual status-code handling, e.g. 401). Prefer `Response<T>` when specific codes matter.
- Headers: `@Headers` static, `@Header` dynamic, OkHttp interceptor for global headers. Logging interceptor at BODY level in debug only; sensible timeouts (e.g. 30s connect).
- Provide Retrofit/OkHttp/Json as `@Singleton` in a Hilt module; map API DTOs to domain models — layers never leak DTOs.
- Handle errors in the repository (`runCatching` / `Result`), never in the UI.

## Return contract

Return: the dispatcher/scope decisions made, files changed, the review findings (if a bug was fixed: symptom → cause → fix), and the test command that proves it.
