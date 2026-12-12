# State-management mapping and review workflow

## Principle → library implementation
| Principle | BLoC/Cubit | Riverpod | Provider | GetX | MobX | Signals | Built-in |
|---|---|---|---|---|---|---|---|
| Container | `Bloc`/`Cubit` | `Notifier`/`AsyncNotifier` | `ChangeNotifier` | `GetxController` | `Store` | `signal()` | `StatefulWidget` |
| Consumer | `BlocBuilder` | `ConsumerWidget` | `Consumer` | `Obx`/`GetBuilder` | `Observer` | `Watch` | `setState` |
| Field selector | `BlocSelector`, `buildWhen` | `select` on watched provider | `Selector` widget | — | computed values | `computed()` | — |
| Side effects | `BlocListener` | `ref.listen` | Consumer callback | `ever()`/`once()` | `reaction` | `effect()` | callbacks |
| Cleanup | provider-managed | auto-dispose modifier | provider-managed | `onClose()` hook | dispose reactions | manual cleanup | `dispose()` |
| Testing | `blocTest()` | `ProviderContainer` | direct | `Get.put` in test | store directly | signal directly | widget test |

Review the principle, then check the library idiom implements it: e.g.
"side effects out of build" means BlocListener/ref.listen/reaction, not a
navigation call inside a builder — whatever the library.

## Workflow for a large PR/audit
1. Map the change: features touched, state containers added/changed,
   routes, dependencies, platform files.
2. Run tooling first: `flutter analyze`, `flutter test`,
   `flutter pub outdated`, build for one target platform.
3. Read state layer before widgets: shape, transitions, disposal, error
   paths. Then widgets for rebuild scope and build purity.
4. Trace one async flow end to end (tap → manager → repository → state →
   UI) checking mounted/context, error mapping, and loading states.
5. Check the seams: navigation arguments, deep links, l10n strings,
   secure storage, permissions diffs in manifest/plist.
6. Write findings severity-ordered; separate "must fix before merge" from
   "follow-up" explicitly; credit clean areas briefly.

## Common review traps
- Approving because it works on the happy path in the demo video: check
  error/empty/offline states and rapid repeated taps.
- Flagging library idioms as violations (Riverpod provider chaining,
  MobX observable mutation inside actions): review against the library's
  own conventions plus the universal principles.
- Missing the diff outside lib/: pubspec, manifest, plist, analysis
  options, generated files, CI config.
- Rebuild advice without evidence: ask for DevTools rebuild counts or
  profile-mode traces before demanding memoisation surgery.
- Golden tests updated blindly: a golden diff is a UI change to review,
  not a button to press.

## Sources for deeper reading
Effective Dart (style/usage/design) at dart.dev; Flutter performance best
practices, testing overview, accessibility, internationalisation,
navigation/routing, error handling, and state-management options at
docs.flutter.dev. Cite the specific guide section in findings where a
team convention is being established.
