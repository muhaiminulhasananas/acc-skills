---
name: flutter-dart-code-review
description: Review Flutter/Dart code library-agnostically — widget composition, state management discipline (BLoC, Riverpod, Provider, GetX, MobX, Signals), Dart idioms, rebuild performance, accessibility, security, and clean architecture. Use when reviewing a Flutter pull request or auditing an app, whatever state library it uses. Findings ordered by severity with file-level evidence.
---

# Flutter/Dart Code Review

Review library-agnostically: the principles (separation, immutability or
reactive discipline, disposal, rebuild scoping) hold whether state is
BLoC, Riverpod, Provider, GetX, MobX, Signals, or plain `setState`.
Findings ordered by severity with file/line and a concrete fix.
Checklists: [references/checklists.md](references/checklists.md);
state-management mapping and review workflow:
[references/state-and-workflow.md](references/state-and-workflow.md).

## How to run the review
1. Project health first (structure, pubspec, analysis options) — systemic
   issues frame everything else.
2. Correctness: Dart pitfalls, async/context safety, state discipline.
3. Performance: rebuild scope, build-method cost, images, lists.
4. Accessibility, platform, security, dependencies, navigation, errors,
   l10n, DI, static analysis.
5. Report: severity-ordered findings, each with evidence and fix; note
   what was checked and clean, not only defects.

## 1. General project health
Consistent feature-first or layer-first structure; UI / business logic /
data separation with no business logic in widgets; `pubspec.yaml` free of
unused dependencies with sensible version constraints;
`analysis_options.yaml` strict (below); no `print()` in production (use
`dart:developer` `log()` or a logging package with levels); generated
files (`.g.dart`, `.freezed.dart`, `.gr.dart`) current or gitignored —
never hand-edited; platform-specific code behind abstractions.

## 2. Dart language pitfalls
Implicit `dynamic` from missing annotations (enable `strict-casts`,
`strict-inference`, `strict-raw-types`); excessive `!` instead of null
checks or Dart 3 pattern matching (`if (value case var v?)`); type
promotion failures from `this.field` where a local would promote; broad
`catch (e)` without `on` clause, and catching `Error` subtypes (bugs, not
recoverable conditions); `async` functions that never `await`; `late`
where nullable/constructor init is safer (defers errors to runtime);
string concatenation in loops instead of `StringBuffer`; mutable fields in
`const`-constructor classes; ignored `Future`s (await or `unawaited()`);
`var` where `final`/`const` works; relative imports instead of `package:`;
public APIs exposing raw mutable `List`/`Map`; verbose `is`+cast instead
of switch expressions/`if-case`; throwaway DTO classes where Dart 3
records `(String, int)` suffice.

## 3. Widget best practices
Decompose: no `build()` over ~80–100 lines; split by encapsulation **and**
rebuild boundary; extract private `_build*()` helpers into widget classes
(element reuse, const propagation); `StatelessWidget` where no mutable
local state; reusable widgets in their own files. Const: constructors
wherever possible, const collection literals, const constructor when all
fields final. Keys: `ValueKey` in lists/grids to preserve state across
reorders, `ObjectKey` for identity-based, `GlobalKey` sparingly (only for
genuine cross-tree state access), never `UniqueKey` in `build()` (forces
rebuild every frame). Theming: colours from `Theme.of(context).colorScheme`,
text from `textTheme`, design tokens over magic numbers, dark mode verified.
Build purity: no network/file/heavy computation, no `Future.then`/async
work, no `.listen()` subscriptions created in `build()`.

## 4. State management (any library)
Architecture: logic outside widgets in the state component; dependencies
injected, not constructed internally; repository/service layer abstracts
APIs/DB (widgets and state managers do not call them directly); single
responsibility per manager, no god objects. Cross-component rules follow
the library: Riverpod provider-depends-on-provider via `ref.watch` is
normal (flag circular/tangled chains); BLoCs should not depend on other
BLoCs (shared repositories or presentation coordination); others per their
documented conventions.
Immutable-state solutions (BLoC/Riverpod/Redux): state objects immutable,
new instances via `copyWith`, `==`/`hashCode` covering all fields
(manual/`Equatable`/`freezed`/records — one mechanism consistently),
collections not exposed mutably.
Reactive-mutation solutions (MobX/GetX/Signals): mutate only through the
reactive API (`@action`, `.value`, `.obs`) — direct field mutation bypasses
change tracking; derived values via computed, not stored redundantly;
reactions/disposers cleaned up.
State shape: mutually exclusive states as sealed types/unions/`AsyncValue`,
not boolean flag soup (`isLoading/isError/hasData`); every async operation
models loading/success/error distinctly; all variants handled exhaustively
in UI; error states carry displayable info, loading states carry no stale
data; nullable data is not a loading indicator.
Rebuilds: consumers scoped narrowly, selectors/`buildWhen`/`select` for
field-level rebuilds, const widgets stopping propagation, derived state
computed reactively. Subscriptions: manual `.listen()` cancelled in
`dispose()`/`close()`, stream controllers closed, timers cancelled,
framework-managed lifecycle preferred; `mounted` checked before
`setState` after async gaps; `BuildContext` never used after `await`
without `context.mounted` (Flutter 3.7+), never stored in singletons/
state managers/statics; no navigation/dialogs after async gaps unguarded.
Local vs global: ephemeral UI state local (`setState`, `ValueNotifier`),
shared state lifted only as high as needed, feature state disposed with
the feature, no root-level `setState` for leaf changes.

## 5. Performance
Localise `setState`; const to stop rebuild propagation; `RepaintBoundary`
around independently repainting complex subtrees; `AnimatedBuilder` child
parameter for animation-independent subtrees. No sorting/filtering/mapping
large collections or regex compilation in `build()` — compute in the state
layer; specific `MediaQuery.sizeOf(context)` over `MediaQuery.of`.
Images: caching solution, resolution matched to display (no 4K thumbnails),
`cacheWidth/cacheHeight` decode sizing, placeholder + error widgets.
Lists: `ListView.builder`/`GridView.builder` for large/dynamic data
(concrete constructors fine for small static lists), pagination for large
sets, deferred loading (`deferred as`) for heavy web libraries. Avoid
`Opacity` in animations (`AnimatedOpacity`/`FadeTransition`), clipping in
animations (pre-clip), overriding `operator ==` on widgets (use const),
intrinsic-dimension widgets sparingly (extra layout pass).

## 6. Testing
Unit tests for business logic (managers, repositories, utilities), widget
tests for behaviour/interaction/visual output, integration tests for
critical flows, golden tests for design-critical components. 80%+ line
coverage on business logic; all state transitions tested (loading→success,
loading→error, retry); edge cases (empty, error, boundary); external
dependencies mocked/faked; one class/unit per test file; behaviour not
implementation; minimal stubbing; no shared mutable state between tests;
`pumpWidget`/`pump`/`pumpAndSettle`/explicit `pump(Duration)` used
correctly — no timing-flaky tests; `find.byType/byKey/text` appropriately;
CI runs tests and failures block merges.

## 7. Accessibility
`Semantics` labels where automatic ones are insufficient,
`ExcludeSemantics` for decoration, `MergeSemantics` for grouped controls,
`semanticLabel` on images, focusable interactive elements with meaningful
descriptions and logical focus order, contrast ≥4.5:1 for text, tap
targets ≥48×48, colour never the sole state indicator, text scaling with
system font size, no no-op `onPressed` (act or disable), error fields
suggest corrections, no unexpected context change during input.

## 8. Platform and responsive
Platform-adaptive widgets where appropriate; back behaviour correct
(Android button, iOS swipe); `SafeArea`/status bar handled; permissions
declared in `AndroidManifest.xml` and `Info.plist`; `LayoutBuilder`/
`MediaQuery` responsive layouts with consistent breakpoints
(phone/tablet/desktop); no text overflow on small screens
(`Flexible`/`Expanded`/`FittedBox`); landscape tested or locked; web
mouse/keyboard/hover supported where web is a target.

## 9. Security
Tokens/credentials in platform-secure storage (Keychain, encrypted
preferences), never plaintext; biometric gating considered for sensitive
operations; API keys not hardcoded ( `--dart-define`, env excluded from
VCS) and truly secret keys behind a backend proxy — client-held secrets
are public; secrets absent from git history; all input validated, form
validation patterns proper, no raw SQL/string-interpolated queries, deep
links validated/sanitised before navigation; HTTPS everywhere, certificate
pinning considered for high-security apps; token refresh/expiry correct;
no sensitive data in logs.

## 10–15. Dependencies, navigation, errors, l10n, DI, analysis
Packages: pub points (aim 130+/160), likes/popularity, verified publisher,
last publish date (stale >1 year is risk), issues/response time, licence,
platform coverage; caret constraints `^1.2.3`, exact pins only when
necessary, `flutter pub outdated` regularly, no production dependency
overrides without comment/issue, transitive count minimised (attack
surface). Monorepo: public-API imports only (no `package:other/src/...`),
workspace resolution over hardcoded relative paths, shared analysis options.
Navigation: one approach consistently (no imperative/declarative mixing),
typed route arguments (no `Map<String, dynamic>` casting), route constants/
enums/generated, centralised auth guards, deep links configured both
platforms and sanitised, navigation state testable, back behaviour correct.
Errors: `FlutterError.onError`, `PlatformDispatcher.instance.onError`,
release `ErrorWidget.builder`, global capture wrapper (`runZonedGuarded`/
Sentry/Crashlytics), reporting service integrated, non-fatals with stack
traces, state-management error observer wired, user id attached, API errors
→ friendly UI with retry, offline handled, raw exceptions never shown.
L10n: ARB/equivalent configured, locales declared, no hardcoded user
strings, translator descriptions, ICU plurals/genders/selects, typed
placeholders, no missing keys, locale-aware date/number/currency, RTL
supported, parameterised messages not concatenation.
DI: abstractions at layer boundaries, external provision (constructor/
framework/provider graph), singleton vs factory vs lazy lifetimes
distinguished, environment bindings by configuration not runtime `if`s, no
circular graph, service-locator calls not scattered through logic.
Static analysis: `analysis_options.yaml` strict casts/inference/raw-types,
comprehensive lints (very_good_analysis/flutter_lints/custom), monorepo
inheritance, no unresolved warnings, `// ignore:` justified in comments,
`flutter analyze` in CI blocking merges; key rules: `prefer_const_
constructors`, `avoid_print`, `unawaited_futures`, `prefer_final_locals`,
`always_declare_return_types`, `avoid_catches_without_on_clauses`,
`always_use_package_imports`.

## Example finding
**High — `lib/features/cart/cart_page.dart:84`**: `Future` created in
`build()` (`future: repo.fetchCart()`), refetching on every rebuild and
resetting scroll state. Fix: load in the state manager/`initState`, expose
sealed loading/content/error state, rebuild via selector on cart items.

## Verification gate
- [ ] `flutter analyze` clean; tests pass in CI
- [ ] Findings severity-ordered with file/line and fix
- [ ] Async/context, disposal, and rebuild-scope checks done explicitly

Additional worked material: [references/extra-depth.md](references/extra-depth.md).
