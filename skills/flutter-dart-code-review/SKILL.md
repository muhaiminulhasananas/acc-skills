---
name: flutter-dart-code-review
description: Review Flutter/Dart code library-agnostically — widget composition, state management discipline (BLoC, Riverpod, Provider, GetX, MobX, Signals), Dart idioms, rebuild performance, accessibility, security, and clean architecture. Use when reviewing a Flutter pull request or auditing an app, whatever state library it uses. Findings ordered by severity with file-level evidence.
---

# Flutter/Dart Code Review

Review the architecture the project chose, not the one you would have
chosen. State libraries differ; the underlying disciplines — who owns state,
what rebuilds, what gets disposed — do not. Report findings by severity
with evidence, and separate defects from preferences.

## How to run the review

1. **Orient**: project structure, state library, navigation, DI, codegen
   (freezed/json), lint rules, test layout. Note the conventions already in
   force; review against them first.
2. **Trace one feature end-to-end**: UI → state → repository → data source,
   checking layer boundaries and error flow.
3. **Sweep the checklist** below on the changed code; widen only where a
   finding suggests a pattern.
4. **Report**: severity (blocker / major / minor / nit), location, why it
   matters, concrete fix. Praise what is done well, briefly.

## Dart correctness

- Null safety used honestly: no `!` sprinkled to silence the compiler;
  `late` only with a real initialisation guarantee.
- Async discipline: no `BuildContext` used across an `await` without a
  `mounted` check; futures not dropped unawaited where errors matter;
  streams/subscriptions cancelled in `dispose`.
- Immutability where state is compared: `final` fields, value equality
  (`==`/`hashCode` or codegen) so change detection works.
- Errors modelled, not swallowed: failures surface as state or typed
  results, not empty catch blocks or print statements.

## Widgets

- Composition over inheritance; small widgets with one job; `build` methods
  free of business logic, network calls, and expensive computation.
- `const` constructors wherever possible; keys where list identity matters
  (reorderable/stateful items), not by reflex everywhere.
- Theme/design tokens instead of hard-coded colours and text styles;
  layout that survives large text scaling and small screens.
- Controllers (`TextEditingController`, `ScrollController`, animation)
  created and disposed by the same owner.

## State management (any library)

- Single source of truth per piece of state; derived values computed, not
  stored twice.
- State shape: loading/error/data distinguished; no boolean soup
  (`isLoading && hasError && data != null` ambiguity).
- Rebuild scope narrowed (selectors/`buildWhen`/watching the smallest
  provider) so a keystroke doesn't rebuild a page.
- Local UI state stays local; global store reserved for genuinely shared
  state. Side effects (navigation, snackbars) handled as events/effects,
  not inside builders.

## Performance

- Lazy lists (`ListView.builder`) for unbounded content; images sized and
  cached appropriately; no synchronous heavy work in `build`.
- Rebuild hotspots checked with DevTools reasoning: what rebuilds when the
  busiest state changes, and is that acceptable at 60/120 fps?

## Accessibility and platform

- Semantic labels on icon-only controls, sufficient contrast, tap targets
  ≥ 48dp, text scaling respected, focus order sane.
- Platform differences handled deliberately (permissions, back behaviour,
  safe areas) rather than discovered in store review.

## Security

- Tokens in secure storage, never plain preferences; no API keys or secrets
  in source; input validated before use; deep links treated as untrusted.

## Tests

- Logic covered by unit tests, key flows by widget tests, critical journeys
  by integration tests. Tests assert behaviour, not implementation details;
  fakes at repository boundaries, not mock-everything.

## Example finding

"Major — `profile_page.dart:88`: `context` used after `await` without a
mounted check; if the user navigates back during the save, this throws.
Capture the navigator/messenger before the await or guard with `mounted`.
Same pattern at `settings_page.dart:41` — fix both, consider a lint."

## Verification gate

Every blocker/major finding cites a location and a failure scenario;
preferences are labelled as such; the review states what was not covered
(e.g. native code, generated files) instead of implying full coverage.
