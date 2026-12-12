# Kotlin Coroutines & Flows — Pattern Reference

Depth reference for Android/KMP: scope hierarchy, parallel decomposition,
supervision, cold vs hot flows, operators, dispatchers, cancellation, and
testing. Every coroutine needs an owner, a lifetime, and a cancellation path;
code that cannot name all three is a leak in waiting.

## 1. Structured concurrency and scopes

```text
Application
  └── viewModelScope (ViewModel)
        └── coroutineScope { } (structured child)
              ├── async { }   └── async { }
```

Never `GlobalScope` — it outlives every lifecycle and swallows structure.
Launch in `viewModelScope` for screen work, `LaunchedEffect(key)` for
composable-bound work (restarts when the key changes, cancels on dispose), or
an injected application/service scope for work that must outlive a screen —
injected, so tests can substitute it.

## 2. Parallel decomposition

Independent work runs concurrently inside `coroutineScope`; the scope does not
complete until all children do, and one child's failure cancels the rest —
usually exactly what a screen load wants:

```kotlin
suspend fun loadDashboard(): Dashboard = coroutineScope {
    val items = async { itemRepository.getRecent() }
    val stats = async { statsRepository.getToday() }
    val profile = async { userRepository.getCurrent() }
    Dashboard(items.await(), stats.await(), profile.await())
}
```

Await in any order; start all `async`s before the first `await`, or you have
written sequential code with extra syntax.

## 3. Supervisor scope: independent failures

When children are independent (sync jobs, widgets), `supervisorScope` stops
one failure cancelling siblings — but then each child must handle its own
exceptions, because the supervisor will not propagate them to you:

```kotlin
suspend fun syncAll() = supervisorScope {
    launch { runCatching { syncItems() }.onFailure { log(it) } }
    launch { runCatching { syncStats() }.onFailure { log(it) } }
    launch { runCatching { syncSettings() }.onFailure { log(it) } }
}
```

Decision rule: shared fate → `coroutineScope`; independent fate →
`supervisorScope` + per-child handling. Silent child death is the failure
mode of the second choice.

## 4. Cold flows: one-shot to stream

A `flow { }` builder is cold: nothing runs until collected, and each collector
gets its own execution. Bridge callback/DAO streams by mapping and emitting:

```kotlin
fun observeItems(): Flow<List<Item>> = flow {
    itemDao.observeAll()
        .map { rows -> rows.map { it.toDomain() } }
        .collect { emit(it) }
}
```

Prefer returning the upstream flow transformed (`map`, `distinctUntilChanged`)
over manual collect-emit when no extra logic intervenes.

## 5. StateFlow for UI state

Convert cold flows to hot state with `stateIn`. `WhileSubscribed(5_000)` keeps
upstream alive 5 s after the last subscriber leaves — long enough to survive
configuration changes without restarting expensive work, short enough to stop
when truly gone. Shorter (0) restarts on every rotation; `Eagerly` never stops.

```kotlin
val progress: StateFlow<UserProgress> = observeProgress()
    .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000),
             UserProgress.EMPTY)
```

State must be immutable: update via `_state.update { it.copy(list = it.list +
newItem) }`. A `MutableStateFlow` holding a mutable list mutated in place
emits nothing (equal reference) and the UI silently goes stale.

## 6. Combining flows

`combine` re-emits whenever *any* source emits, using latest values — right
for UI state assembled from items + theme + profile, then `stateIn` as above.
Contrast `zip` (pairs emissions 1:1, waits for both) — rarely what UI wants.

## 7. Operators that earn their keep

```kotlin
// Search: debounce keystrokes, ignore repeats, cancel stale queries
searchQuery
    .debounce(300)
    .distinctUntilChanged()
    .flatMapLatest { q -> repository.search(q) }  // cancels previous search
    .catch { emit(emptyList()) }
    .collect { results -> _state.update { it.copy(results = results) } }

// Retry transient IO with exponential backoff, capped attempts
fun fetchWithRetry(): Flow<Data> = flow { emit(api.fetch()) }
    .retryWhen { cause, attempt ->
        if (cause is IOException && attempt < 3) {
            delay(1000L * (1 shl attempt.toInt())); true
        } else false
    }
```

`flatMapLatest` vs `flatMapMerge`/`flatMapConcat`: latest cancels (search,
filters), merge runs concurrently (independent loads), concat queues (ordered
writes). `catch` only handles upstream exceptions and must not swallow
`CancellationException`. Retry only transient causes; retrying a 400 just
fails slower.

## 8. SharedFlow for one-time events

State (replay latest) vs events (fire once): snackbar/navigation effects go
through `MutableSharedFlow` exposed as `SharedFlow`, collected in
`LaunchedEffect`. Beware the two classic bugs: emitting before a collector
attaches loses the event (no replay) — acceptable for snackbars, not for
navigation-critical events; and collecting events in a way that replays them
after rotation (double navigation). Where loss is unacceptable, model the
event as state with an explicit "consumed" reset instead.

## 9. Dispatchers

`Dispatchers.Default` for CPU work (parsing, sorting), `Dispatchers.IO` for
blocking IO (JVM/Android only), `Dispatchers.Main` for UI (the `viewModelScope`
default). In KMP, `Default` and `Main` exist everywhere; `IO` does not — use
`Default` or inject dispatchers via DI, which also makes tests deterministic.
Injecting dispatchers beats hardcoding them in every class. `flowOn` shifts
*upstream* execution; collecting on Main does not require `flowOn(Main)` —
collection runs in the collector's context.

## 10. Cancellation is cooperative

Long loops must check: `ensureActive()` per iteration (throws
`CancellationException` when cancelled), or `isActive` when cleanup differs.
Blocking calls ignore cancellation entirely — wrap or interrupt them
explicitly. Cleanup goes in `finally` (runs on cancellation too), but
`finally` must not call suspending functions without `NonCancellable`, and
must not swallow `CancellationException`: catching it and continuing breaks
structured cancellation for every parent. If you catch broadly, rethrow
`CancellationException` first.

## 11. Testing

- **Turbine** for flow assertions: `viewModel.state.test { awaitItem() … }` —
  assert initial state, trigger action, assert loading then loaded emissions
  in order; unconsumed emissions fail the test, catching stray updates.
- **`runTest` + TestDispatcher**: virtual time makes `delay`/debounce instant;
  `advanceUntilIdle()` drains scheduled work before assertions on final state.
- **Fakes over mocks for flows**: a fake repository backed by
  `MutableStateFlow` with an `emit()` test hook behaves like the real stream;
  mocking flow internals tests your mock.

```kotlin
class FakeItemRepository : ItemRepository {
    private val _items = MutableStateFlow<List<Item>>(emptyList())
    override fun observeItems(): Flow<List<Item>> = _items
    fun emit(items: List<Item>) { _items.value = items }
}
```

Test the unhappy paths too: upstream error → error state, cancellation
mid-load → no stale emission, retry exhaustion → failure surfaces.

## 12. Anti-patterns

`GlobalScope` · collecting in `init {}` without a lifecycle scope · mutable
collections inside StateFlow · catching `CancellationException` · `flowOn(Main)`
to "collect on UI" · creating a Flow inside `@Composable` without `remember`
(recreated every recomposition) · `runBlocking` in production code · launching
in a scope broader than the work's real lifetime "to be safe".

## 13. Verification checklist

Every launch has owner+lifetime+cancellation · parallel work actually starts
before awaiting · supervisor children handle own errors · state immutable,
`WhileSubscribed(5_000)` unless justified otherwise · events vs state chosen
deliberately · dispatchers injected, KMP-safe · loops check cancellation,
finally-blocks correct · tests cover error/cancel/retry, not just success.

Related: compose-multiplatform-patterns (UI consumption),
android-clean-architecture (where coroutines sit in layers).
