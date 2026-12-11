---
name: android-migration
description: Phase 7 of android-development — modernize old Android code: XML layouts to Jetpack Compose, RxJava to Kotlin coroutines/Flow. Use when migrating a screen, a feature, or an async codebase to the modern stack.
---

# Migration (Android Development, Phase 7)

Migrate incrementally — one screen or feature at a time, tests green at every step. Never a big-bang rewrite.

## XML → Compose

1. **Analyze** the XML layout: containers, widgets, attributes, state.
2. **Plan** the migration: which screens first (leaf screens before shared ones), what stays in interop.
3. **Convert layouts** — mapping reference:
   - `LinearLayout` → `Column`/`Row`; `FrameLayout`/`RelativeLayout` → `Box`; `ConstraintLayout` → Compose `ConstraintLayout` or `Box`+`Column`/`Row`.
   - `RecyclerView` → `LazyColumn`/`LazyRow` (with `key` per item); `ScrollView` → `verticalScroll`.
   - `EditText` two-way binding → `TextField` with state hoisting; `TextView` → `Text`; `Button`/`ImageButton` → `Button`/`IconButton`.
   - `include`/`merge` → extract a `@Composable` function.
4. **Migrate state:** `LiveData` → `StateFlow` + `collectAsStateWithLifecycle()`; click listeners → callbacks passed down.
5. **Test and verify** at each step — the screen must behave identically before moving on.
- **Interop (incremental):** embed Compose in XML with `ComposeView`; embed XML Views in Compose with `AndroidView`. Use interop as a bridge, not a permanent state.

## RxJava → coroutines

- Mapping: `Observable` → `Flow`; `Single` → `suspend` function; `Completable` → `suspend` function; `Subject`/`BehaviorSubject` → `SharedFlow`/`StateFlow`; `Schedulers.io()` → injected dispatcher; operators map one-to-one where they exist (`map`, `filter`, `flatMap` → `flatMapLatest`/`flatMapMerge`).
- Execution: convert bottom-up (data sources first), keep behavior identical, test at each step; remove RxJava dependencies only after the last usage is gone.

## Rules

- One screen/feature at a time; keep the app shippable between steps.
- Never mix the old and new patterns in the same new code — migrated code follows the new patterns only.
- If a migration step breaks a test, stop and fix it before continuing.

## Return contract

Return: what was migrated (screen/feature + mapping used), interop points left (if any), and the verification command + result per step.
