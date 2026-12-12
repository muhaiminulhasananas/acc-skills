# Review checklists (condensed, tick as you go)

## Project & Dart
- [ ] Structure consistent; no logic in widgets; pubspec clean
- [ ] Strict analysis options; no print; generated files handled
- [ ] No implicit dynamic; `!` justified; patterns over cast chains
- [ ] Specific catches (`on`), Error not caught, Futures awaited/unawaited
- [ ] final/const preferred; package imports; unmodifiable public collections
- [ ] Records over throwaway DTOs; StringBuffer in loops; late justified

## Widgets & performance
- [ ] build() ≤ ~80–100 lines; _build helpers extracted to classes
- [ ] const constructors/literals; correct keys; no UniqueKey in build
- [ ] Theme tokens, dark mode, no magic numbers
- [ ] No IO/async/listen/heavy work in build; setState localised
- [ ] RepaintBoundary/AnimatedBuilder child where repaint is independent
- [ ] Images cached, decode-sized, placeholder+error present
- [ ] Builder lists + pagination for large data; deferred web libs
- [ ] No Opacity/clipping animation traps; intrinsic widgets sparing

## State
- [ ] Logic in managers; DI external; repository layer present
- [ ] Immutable state + equality, or reactive-API-only mutation
- [ ] Sealed/async state shape; exhaustive UI handling; no flag soup
- [ ] Selectors narrow rebuilds; derived state computed, not stored
- [ ] Subscriptions/timers/controllers disposed; mounted/context guards
- [ ] Local vs global state proportionate; feature state disposed

## Tests, a11y, platform
- [ ] Unit/widget/integration/golden as appropriate; 80%+ logic coverage
- [ ] Transitions + edge cases; fakes at boundaries; no flaky timing
- [ ] Semantics, contrast ≥4.5:1, targets ≥48×48, text scaling
- [ ] SafeArea, permissions, breakpoints, overflow, landscape, back nav

## Security, deps, navigation, errors, l10n, DI, analysis
- [ ] Secure storage; no hardcoded/committed secrets; backend proxy for secrets
- [ ] Input validation; deep-link sanitisation; HTTPS; token lifecycle
- [ ] Package health checked; caret versions; outdated reviewed; no stray overrides
- [ ] One router; typed args; central guards; deep links both platforms
- [ ] Global error capture + reporting; friendly errors; offline path
- [ ] All strings localised; ICU; RTL; locale formatting
- [ ] DI lifetimes/environments clean; no cycles or scattered locator calls
- [ ] flutter analyze in CI; ignores justified; key lint rules enabled

## Severity guide
- **Critical**: security hole, data loss, crash on common path, secret leak.
- **High**: async/context crash, state corruption, rebuild storm, a11y blocker.
- **Medium**: maintainability drag, missing tests on logic, dependency risk.
- **Low**: style, naming, minor const/token misses.
Report critical/high with reproduction reasoning; batch lows as a list.
