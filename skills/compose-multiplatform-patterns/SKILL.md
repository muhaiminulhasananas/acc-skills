---
name: compose-multiplatform-patterns
description: Compose Multiplatform and Jetpack Compose patterns for Kotlin Multiplatform projects — single-state ViewModels, type-safe navigation, slot-based composable APIs, expect/actual platform UI, Material 3 theming, and recomposition performance. Use when building or reviewing Compose UI, state, navigation, or theming in KMP/Android projects.
---

# Compose Multiplatform Patterns

Shared UI across Android, iOS, desktop, and web works when state flows one way, composables stay dumb, and platform differences are quarantined behind small seams. These patterns enforce that shape.

## State: one object, one flow, events up

Model each screen as a single immutable state data class exposed as `StateFlow`; the ViewModel mutates via `update { it.copy(...) }`, the UI renders state and sends events up. Split screen composables into a stateful shell (collects state with `collectAsStateWithLifecycle`, wires callbacks) and a stateless content composable (previewable, testable). For complex screens, replace callback sprawl with a sealed event interface handled in one `onEvent`.

```kotlin
data class ItemListState(val items: List<Item> = emptyList(),
    val isLoading: Boolean = false, val error: String? = null, val query: String = "")

class ItemListViewModel(private val load: suspend (String) -> Result<List<Item>>) : ViewModel() {
    private val _state = MutableStateFlow(ItemListState())
    val state: StateFlow<ItemListState> = _state.asStateFlow()
    fun onQuery(q: String) { _state.update { it.copy(query = q) }; refresh() }
    private fun refresh() = viewModelScope.launch {
        _state.update { it.copy(isLoading = true, error = null) }
        load(_state.value.query).fold(
            onSuccess = { items -> _state.update { it.copy(items = items, isLoading = false) } },
            onFailure = { e -> _state.update { it.copy(error = e.message, isLoading = false) } })
    }
}
```

Guard against out-of-order responses (a slow earlier query overwriting a newer one) with job cancellation or a request token. One-off effects (navigation, snackbars) travel as events/channels, not as state flags the UI must remember to clear.

## Navigation: typed routes, lambdas down

Use type-safe routes (`@Serializable` objects/data classes) where the navigation version supports them; dialogs and bottom sheets as navigation destinations rather than imperative show/hide booleans. Never pass `NavController` deep into composables — pass `onNavigateToDetail: (String) -> Unit` style lambdas so screens stay testable and previewable. Keep route arguments minimal (IDs, not whole objects); load data in the destination's ViewModel.

## Composable API design

- Slot parameters (`header`, `content`, `actions`) over configuration-flag explosion.
- `modifier: Modifier = Modifier` first optional parameter, applied to the root element.
- Modifier order matters: layout (padding/size) → shape/clip → drawing (background/border) → interaction (clickable). Reordering changes hit areas and visuals.
- Hoist state: composables receive values and callbacks; `remember` only for truly local UI state.

## Platform seams

`expect`/`actual` composables for genuinely platform-specific UI (status bar, native views via interop), kept tiny and dumb. Business logic, state, and most UI live in common code; if an `actual` grows logic, the seam is in the wrong place. Check API availability per target — not every Compose API exists on every platform at the same maturity.

## Performance

- **Stability**: `@Immutable`/`@Stable` on UI model classes whose properties are truly stable, so recomposition can skip. Lying to the compiler with mutable contents causes stale UI.
- **Lazy lists**: stable `key = { it.id }` for item reuse and animations; avoid index keys for mutable lists.
- **Defer reads**: `derivedStateOf` for values computed from frequently changing state (scroll position → show button), so only dependents recompose.
- **Avoid allocation churn** in composition: `remember` filtered/mapped lists; don't create new lambdas/objects per item per recomposition where it measurably matters — but measure before micro-optimising.
- Heavy work never runs inside a composable body; it belongs in the ViewModel or `remember`ed computation with proper keys.

## Theming

Material 3 `MaterialTheme` with light/dark schemes; dynamic colour where the platform supports it (Android 12+), falling back to brand schemes elsewhere. Define colour/typography/shape tokens in one theme file; composables reference tokens, never raw hex/dp magic values scattered inline. Verify contrast in both themes.

## Verification gate

- [ ] Screen state is one immutable object; content composable is stateless and previewable
- [ ] No NavController below the navigation host; routes typed, args minimal
- [ ] Platform code confined to small expect/actual seams
- [ ] Lists keyed; stability annotations truthful; no heavy work in composition
- [ ] Light/dark themes checked; previews exist for key states (loading/empty/error/content)

## Pitfalls

`mutableStateOf` scattered through ViewModels instead of a state flow; `LaunchedEffect(Unit)` as ViewModel-init substitute (re-runs across configuration changes in some setups); passing whole objects as route args; unstable parameters defeating skipping; platform branches (`if (isAndroid)`) sprinkled through common UI instead of seams.


## Worked patterns

Event sink for a complex screen — one lambda instead of callback sprawl:

```kotlin
sealed interface ItemListEvent {
    data class Search(val query: String) : ItemListEvent
    data class Delete(val itemId: String) : ItemListEvent
    data object Refresh : ItemListEvent
}
// ViewModel: fun onEvent(e: ItemListEvent) = when (e) { ... }
// UI: ItemListContent(state = state, onEvent = viewModel::onEvent)
```

The stateful shell collects and delegates; the content stays stateless:

```kotlin
@Composable
fun ItemListScreen(viewModel: ItemListViewModel = koinViewModel()) {
    val state by viewModel.state.collectAsStateWithLifecycle()
    ItemListContent(state = state, onSearch = viewModel::onSearch)
}
```

Type-safe navigation (Navigation 2.8+): routes are `@Serializable` objects
or data classes (`HomeRoute`, `DetailRoute(val id: String)`,
`SettingsRoute`); the host registers `composable<HomeRoute> { ... }` and
reads arguments via `backStackEntry.toRoute<DetailRoute>()`. Dialogs and
bottom sheets are destinations too — `dialog<ConfirmDeleteRoute> { ... }`
with confirm/dismiss both popping the back stack — instead of imperative
show/hide booleans scattered in screens.

Slot-based component API:

```kotlin
@Composable
fun AppCard(
    modifier: Modifier = Modifier,
    header: @Composable () -> Unit = {},
    content: @Composable ColumnScope.() -> Unit,
    actions: @Composable RowScope.() -> Unit = {},
) { Card(modifier) { Column { header(); Column(content = content)
    Row(horizontalArrangement = Arrangement.End, content = actions) } } }
```

Modifier order is semantic: `padding` (layout) then `clip` (shape) then
`background` (drawing) then `clickable` (interaction). Swapping clip and
background changes corners; moving clickable inside padding shrinks the hit
area. Treat reordering as a visual change, not a cleanup.

Platform seam example: `expect fun PlatformStatusBar(darkIcons: Boolean)`
in common code; Android actual uses a system-ui controller inside
`SideEffect`; iOS actual may be a no-op because UIKit/`Info.plist` owns it.
An empty actual is fine — a leaking abstraction is not.

## Performance specifics

```kotlin
@Immutable data class ItemUiModel(val id: String, val title: String,
    val description: String, val progress: Float)

LazyColumn { items(items, key = { it.id }) { ItemRow(it) } }

val showTop by remember { derivedStateOf { listState.firstVisibleItemIndex > 5 } }
```

Allocation trap: filtering inside composition and creating a fresh lambda
per row defeats skipping. Hoist the filtered list into
`remember(items) { items.filter { it.isActive } }` and `key(item.id)` each
row so callbacks stay attached to the right item. Measure with recomposition
counts/layout inspector before micro-optimising; stability annotations on
genuinely mutable holders cause stale UI that no profiler will explain.

Theming detail: dynamic colour only where supported (Android 12+/API S:
`dynamicDarkColorScheme`/`dynamicLightColorScheme` with `LocalContext`),
brand `darkColorScheme()`/`lightColorScheme()` elsewhere, chosen by
`isSystemInDarkTheme()` unless the user overrides. Related skills:
`android-clean-architecture` for module layering, `kotlin-coroutines-flows`
for Flow patterns. Activate for Compose UI, ViewModel state, KMP navigation,
reusable composables/design systems, and recomposition optimisation.
