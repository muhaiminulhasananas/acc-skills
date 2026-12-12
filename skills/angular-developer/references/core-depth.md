# Core depth: modern Angular decisions

## Signals vs RxJS boundary

Signals own synchronous, local, derived state. RxJS owns streams over
time: HTTP with cancellation, websockets, debounced input, retry
policies. Bridge deliberately — `toSignal()` for consuming a stream in
a template, `toObservable()` when a signal must feed a stream pipeline —
and never maintain the same value in both worlds by hand. `computed()`
for pure derivation, `linkedSignal()` when derived state must remain
writable and reset when its source changes (selected item resetting
when the list reloads), `effect()` only for genuine side effects
(logging, DOM, storage) and never to propagate state.

## Change detection and rendering

OnPush plus signals gives predictable rendering: the view updates when
a signal it read changes, an input reference changes, or an event
fires inside it. Mutating an object in place and expecting the view to
notice is the most common Angular bug; replace references or use
signals. For SSR/hydration, avoid direct `window`/`document` access
during render, provide event replay expectations, and test hydration
mismatch warnings in dev mode — they point at real nondeterminism
(dates, random ids, locale formatting).

## Forms choice

| Need | Choose |
|---|---|
| Simple template form, few fields | template-driven with ngModel |
| Complex validation, dynamic arrays, typed model | reactive forms |
| Signal-native state, schema validation | signal forms where available |
| Server-driven field definitions | reactive with generated controls |

Whichever you choose: typed controls, errors shown after touch/submit,
server errors mapped back to fields, submit guarded against doubles.

## Routing and loading economics

Lazy-load by feature boundary, preload only what analytics says is
likely next, and keep guards synchronous and cheap — data fetching
belongs in resolvers or component resources with visible pending UI.
Route `data`, titles and providers live with the route definition.
Test routing with RouterTestingHarness: navigate, assert rendered
component and URL, cover guard denial and redirect chains.

## DI lifetimes

`providedIn: 'root'` for stateless/shared services; route-level
providers for feature state that should die with the feature;
component `viewProviders` when content children must not see the
instance. InjectionTokens for configuration values and third-party
objects. `inject()` in field initialisers and factory functions —
anywhere else, check you are in an injection context or use
`runInInjectionContext`.

## Accessibility with headless primitives

Angular Aria patterns (accordion, listbox, combobox, menu, tabs,
toolbar, tree, grid) separate behaviour/ARIA from styling: you supply
markup and CSS, the primitive supplies roles, keyboard interaction and
focus management. Verify with keyboard only: tab order, arrow-key
navigation inside composites, Escape behaviour, visible focus, and
screen-reader announcements for dynamic changes.

## Verification

- [ ] `ng build` clean with strict templates; no `any` leaking into templates.
- [ ] @for blocks track by stable id; lists do not re-render wholesale.
- [ ] Unit tests use harnesses/TestBed async-first; e2e covers one golden path.
- [ ] Bundle budget checked after adding a lazy feature.
- [ ] Keyboard-only pass over interactive components.
