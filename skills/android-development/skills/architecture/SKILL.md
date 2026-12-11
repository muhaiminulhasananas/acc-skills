---
name: android-architecture
description: Phase 1 of android-development — Clean Architecture layers, Hilt dependency injection, modularization, ViewModel + StateFlow/SharedFlow state, and the Repository data layer with Room/Retrofit offline-first. Use when designing or refactoring app structure, adding a feature, or fixing a layering/state bug.
---

# Architecture (Android Development, Phase 1)

Structure the app so each layer has one job and dependencies flow inward.

## Layers

- **UI (Presentation):** Activities, Fragments, Composables, ViewModels. Shows data, handles input. Depends on Domain (or Data if simple) — never on Data implementation details.
- **Domain (business logic, optional but recommended):** UseCases (e.g. `GetLatestNewsUseCase`), pure-Kotlin domain models. No `android.*` imports, ever.
- **Data:** Repositories, data sources (Retrofit APIs, Room DAOs). Depends only on external sources.

## Dependency injection (Hilt)

- `@HiltAndroidApp` on the Application class; `@AndroidEntryPoint` on Activities/Fragments; `@HiltViewModel` on ViewModels with constructor injection.
- Modules: `@Module` + `@InstallIn(SingletonComponent::class)` for app-wide singletons (network, database). Prefer `@Binds` in an abstract class over `@Provides` for interface bindings.

## Modularization

- `:app` — entry point, wires features together.
- `:core:model` — shared domain models (pure Kotlin). `:core:domain` — use cases + repository interfaces. `:core:data` — repositories, sources, database, network. `:core:ui` — shared Composables, theme, resources.
- `:feature:[name]` — one module per feature, own UI + ViewModels; depends on `:core:domain` and `:core:ui`.

## ViewModel + state

- One immutable `UiState` data class per screen (loading / success / error / empty). Update atomically with `update { }`.
- Expose state as `StateFlow`, one-off events (navigate, snackbar, toast, dialog, permission) as `SharedFlow` with `replay = 0`, `extraBufferCapacity = 1`.
- Kotlin 2.4+: prefer Explicit Backing Fields (`val uiState: StateFlow<UiState> field = MutableStateFlow(...)`). Older Kotlin: the `_state`/`state` backing-property pattern.
- Collect lifecycle-aware: `collectAsStateWithLifecycle()` in Compose; `repeatOnLifecycle(Lifecycle.State.STARTED)` in Views. Never collect a `SharedFlow` with `collectAsState()`.
- Launch work in `viewModelScope`. Delegate business logic to UseCases/Repositories — keep it out of Composables.
- Never expose `MutableStateFlow`/`MutableSharedFlow`. Never use `StateFlow` for navigation events or `SharedFlow` for persistent state.

## Data layer (Repository = single source of truth)

- Expose Room data as `Flow` — the local DB is the truth; `refresh()` fetches remote and writes to Room.
- Reads: stale-while-revalidate — show local data immediately, refresh in the background. Writes: outbox pattern — save locally, mark unsynced, push with WorkManager.
- Retrofit calls are `suspend` functions; wrap in `try-catch` or a `Result` wrapper (NoInternet, 404, …). Repositories are main-safe: `withContext` internally where needed.
- Bind the implementation with `@Binds` in a Hilt module.

## Rules

- Domain layer has no Android dependencies — check imports before claiming done.
- UI never reaches into Data implementations; it talks to ViewModels and UseCases.
- Smallest change that fits the existing layers; match the existing module style.

## Return contract

Return: files changed, the layer each change belongs to, the state/event split used, and any layering violation found (with file:line).
