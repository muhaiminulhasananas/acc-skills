---
name: kotlin-coroutines-flows
description: Kotlin coroutines and Flow for Android/KMP — structured concurrency, StateFlow/SharedFlow, operators, dispatchers, cancellation, and testing with Turbine/TestDispatcher. Use when writing async Kotlin or debugging cancellation, leaks, or Flow behavior.
---

# Kotlin Coroutines & Flows

Coroutines are structured: every launch has an owner, a lifetime, and a
cancellation path. Code that cannot name all three is a leak waiting to happen.

## Structured concurrency
- Launch in a scope tied to a lifecycle (`viewModelScope`, a service scope
  with a `SupervisorJob` where child failure must not kill siblings).
  `GlobalScope` is effectively banned in production code.
- Parallel decomposition: `coroutineScope { val a = async { }; val b = async { }; a.await() + b.await() }`
  — failure cancels siblings; use `supervisorScope` only when partial success
  is genuinely acceptable and handled per child.
- Inject dispatchers (`@IoDispatcher` etc.) instead of hardcoding
  `Dispatchers.IO`, so tests can substitute. `withContext` for blocking work;
  never block the main thread or a `Default` pool thread with IO.

## Flow choices
- **Cold Flow** for streams of values from a source (DB, network polling);
  collection starts work, cancellation stops it — implement with
  `callbackFlow` + `awaitClose` for callback APIs, never leak the listener.
- **StateFlow** for UI state: always has a value, conflates duplicates,
  compare-and-set updates via `update { }`. Model state as one immutable data
  class; expose `StateFlow`, keep `MutableStateFlow` private.
- **SharedFlow** for one-time events (navigation, snackbars) with explicit
  `replay`/`extraBufferCapacity`; consider whether the event is really state
  first — events lost during rotation are a classic bug.
- Operators: `map`, `filter`, `distinctUntilChanged`, `debounce` (search
  input), `flatMapLatest` (cancel stale requests), `combine` (multiple
  inputs), `catch` (upstream errors only — it does not catch downstream
  collector exceptions), `flowOn` to shift upstream context.
- `stateIn`/`shareIn` with `SharingStarted.WhileSubscribed(5_000)` for
  view-model exposure; understand the timeout's effect on upstream restarts.

## Cancellation discipline
Cooperative: check `ensureActive()`/`isActive` in CPU loops; `delay` and
suspending calls already cooperate. Never swallow `CancellationException` —
rethrow it. Cleanup in `finally` must itself not suspend unless wrapped in
`withContext(NonCancellable)` for genuinely essential teardown.

## Example
```kotlin
val uiState: StateFlow<UiState> = repository.observeItems()
    .map { UiState(items = it) }
    .catch { e -> if (e is CancellationException) throw e; emit(UiState(error = e.message)) }
    .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), UiState(loading = true))
```

## Testing
`runTest` + `TestDispatcher` (Standard for explicit scheduling, Unconfined
sparingly); Turbine for Flow assertions (`test { awaitItem() }`); fake
repositories emitting controlled flows; test cancellation explicitly.

## Pitfalls
- `launch` inside `launch` losing error propagation; uncaught exceptions in
  `async` nobody awaits.
- Collecting a Flow in a composable without lifecycle awareness.
- `try/catch` around `collect` expecting to catch producer errors placed
  after `catch` operator misuse.

## Verification gate
No `GlobalScope`; dispatchers injected; cancellation tested; StateFlow
updates atomic via `update`; error paths emit UI state rather than crashing;
tests use virtual time and pass deterministically.

## Reference

See [references/flow-patterns.md](references/flow-patterns.md) — scopes, parallel/supervisor patterns, StateFlow/SharedFlow, operators, dispatchers, cancellation, Turbine/runTest testing. Read it before running this skill on anything non-trivial; the checklist there is part of the procedure, not optional background.
