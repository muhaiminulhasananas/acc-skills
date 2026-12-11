---
name: android-compose-ui
description: Phase 3 of android-development — Jetpack Compose UI: state hoisting, modifiers, theming, previews, Coil image loading, Navigation 3, and accessibility. Use when writing or refactoring Composables, building navigation, loading images, or auditing accessibility.
---

# Compose UI (Android Development, Phase 3)

Composable UI that is stateless, testable, and accessible.

## State hoisting + modifiers

- Make Composables stateless: state flows down, events flow up — `fun MyComponent(value: String, onValueChange: (String) -> Unit, modifier: Modifier = Modifier)`.
- Always take `modifier: Modifier = Modifier` as the first optional parameter and apply it to the root layout element. Modifier order matters: `padding().clickable()` ≠ `clickable().padding()`.
- Screen-level Composable reads ViewModel state (`collectAsStateWithLifecycle()`) and passes it down; business logic never lives in a Composable.
- Performance: `remember` for expensive calculations, `derivedStateOf` for frequently-changing state the UI only needs as a threshold (e.g. show "jump to top"), stable lambdas / method references (`viewModel::onEvent`) to avoid recomposition.

## Theming + previews

- `MaterialTheme.colorScheme` / `typography` — never hardcoded colors or text styles. Shared components live in `DesignSystem.kt` / `Components.kt`.
- One private `@Preview(showBackground = true)` per public Composable, with dummy static data; light + dark where it matters.

## Coil image loading

- `AsyncImage` for the common case; `rememberAsyncImagePainter` for low-level control; `SubcomposeAsyncImage` for custom loading/error slots. Always set placeholder + error states; enable crossfade; don't reload on recomposition.

## Navigation 3

- Keys are serializable data objects; the back stack is a `mutableStateListOf` of keys; `NavDisplay` renders the top entry.
- Navigate forward / back / replace / pop-to-root / clear-stack. Pass IDs, not objects, as arguments.
- Scope ViewModels per navigation entry; keep saved state per entry; deep links and adaptive layouts (list/detail) through entry decorators.
- Test navigation by driving the back stack, not by launching Activities.

## Accessibility checklist

- `contentDescription` meaningful on images/icons (the action, not the icon — "Play music", not "Triangle"); `null` only if purely decorative.
- Minimum 48×48dp touch targets.
- WCAG AA contrast: 4.5:1 normal text, 3.0:1 large text/icons.
- Semantics: `mergeDescendants = true` for compound rows, `heading()` for titles, `stateDescription` for custom states (Selected/Checked). Focus order must follow the visual order.

## Return contract

Return: Composables written/changed, navigation keys added, accessibility issues found and fixed (with the checklist item each maps to).
