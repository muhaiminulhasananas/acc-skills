---
name: dart-flutter-patterns
description: Production Dart/Flutter patterns — null safety, immutable state, async composition, widget architecture, BLoC/Riverpod/Provider state management, GoRouter auth guards, Dio networking, error handling, and testing. Use when writing or reviewing Flutter code.
---

# Dart & Flutter Patterns

Idiomatic Flutter is mostly discipline in five places: null safety used properly, immutable state, widgets composed as classes, one coherent state-management approach, and errors modeled instead of thrown into the void. Match the project's existing stack where it has one; these patterns fill gaps, they don't justify rewrites.

## Null safety

- Model absence explicitly: nullable types where absence is real, `required` named parameters where it isn't. Avoid `late` as a null-safety escape hatch — it converts compile errors into runtime crashes; reserve it for genuine initialize-before-use lifecycles (e.g. `initState`-assigned controllers).
- Prefer pattern matching / flow promotion over the bang operator. `if (value case final v?)` or a local variable copy promotes cleanly; `value!` asserts what the compiler couldn't prove — each one is a future crash with your name on it.
- Sealed classes for state hierarchies (`Loading`, `Loaded(data)`, `Error(message)`) with exhaustive `switch` — adding a state then forces handling everywhere, at compile time.

## Immutable state

- State objects immutable: `final` fields, `copyWith`, value equality. Code generation (Freezed) removes the boilerplate and adds unions/pattern matching; hand-written is fine for small models if equality and copyWith are correct.
- Never mutate lists/maps held in state — produce new collections. Mutation breaks rebuild detection and time-travel debugging alike.

## Async composition

- `Future.wait` for independent parallel work; sequential `await` only where there's a real dependency.
- Guard `BuildContext` after `await`: check `mounted` (State) or `context.mounted` before navigating/showing dialogs. The analyzer lint exists because this crash is endemic.
- Streams: own the subscription lifecycle (cancel in `dispose`), prefer `StreamBuilder`/provider exposure over manual `listen` in widgets, and handle error/empty states explicitly — a stream with no error UI is a silent failure.
- Debounce/cancel stale work (search-as-you-type): cancel tokens or generation counters so slow earlier responses can't overwrite newer ones.

## Widget architecture

- Extract widgets as **classes**, not helper methods returning widgets: classes get proper element identity, `const` constructors, and rebuild scoping; methods don't.
- `const` wherever possible — it short-circuits rebuilds. Enable the lint and obey it.
- Keep `build` pure and cheap: no network, no heavy computation, no side effects. Compute in state/logic layers; build renders.
- Scope rebuilds narrowly: `Consumer`/`Selector`/`BlocBuilder` with `buildWhen` around the smallest subtree that needs the data, not the whole screen.
- Separate presentation from logic: widgets receive data and callbacks; controllers/blocs/notifiers own behavior. A widget that fetches, parses, and renders is three bugs in a trench coat.

## State management

Pick one approach per app (or per clearly-bounded feature) and apply it consistently:

- **Riverpod:** providers as the dependency graph; `Notifier`/`AsyncNotifier` for state, `ref.watch` in build, `ref.read` in callbacks (never the reverse). Compile-safe, testable via overrides. Good default for new apps.
- **BLoC/Cubit:** events → states, explicit and traceable; Cubit for simple cases, full Bloc where event transformation (debounce, restartable) matters. Strong for large teams wanting auditability.
- **Provider:** simplest, fine for small apps; outgrown when dependency graphs and async state get complex.

Whichever: business logic lives outside widgets, state is immutable, and side effects (navigation, snackbars) trigger from listeners, not from build.

## Navigation

- GoRouter (or equivalent declarative router) with routes defined centrally; typed routes where feasible to kill stringly-typed navigation.
- Auth guards as redirect logic reading auth state — one place decides "not logged in → /login", including deep-link preservation so users land where they intended after login.
- Pass IDs in routes, load data in the destination; passing whole objects through navigation creates stale-state bugs.

## Networking and data

- Dio (or http) behind a repository layer: widgets/blocs never see raw responses. Interceptors for auth headers, logging (debug only), and retry-with-backoff on idempotent requests.
- DTOs parsed at the boundary into domain models; parse failures become typed errors, not crashes. Code-gen serialization (json_serializable/Freezed) over hand-rolled `fromJson` for anything non-trivial.
- Tokens in secure storage (Keychain/Keystore-backed), never plain preferences. Refresh-token flow handled in one interceptor with request queuing, not per-call-site.
- Cache deliberately: what, how long, invalidation trigger — stated in the repository, not emergent.

## Error handling

Model expected failures as values (sealed result types / `Either`-style) in domain layers; reserve exceptions for programmer errors and truly exceptional states. Every async UI state has loading, data, empty, and error renderings. User-facing messages are human; logs carry the technical detail. No silent `catch (_) {}`.

## Testing

- **Unit:** logic, notifiers/blocs, repositories with fakes. Fast, many.
- **Widget:** render states (loading/data/error), tap flows, golden tests for design-critical screens (mind platform/font variance in CI).
- **Integration:** critical journeys on device/emulator via `integration_test`; few, valuable, not a substitute for lower layers.
- Override providers/inject fakes at the same seams production uses — if testing requires special hooks, the architecture is telling you something.

## Pitfalls

- `setState` sprawl in large widgets instead of scoped state.
- Bang operators and `late` papering over modeling problems.
- Business logic in `build`, navigation from `build`, futures created in `build` (refetch on every rebuild — create once in init/provider).
- Mixing three state-management libraries "temporarily".
- Ignoring analyzer lints wholesale; enable `flutter_lints` (or stricter) and fix, don't suppress by default.

## Reference

See [references/pattern-catalog.md](references/pattern-catalog.md) — worked code for null safety, sealed/Freezed state, async, widgets, BLoC, Riverpod, GoRouter, Dio refresh, errors, testing. Read it before running this skill on anything non-trivial; the checklist there is part of the procedure, not optional background.
