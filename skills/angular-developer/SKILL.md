---
name: angular-developer
description: Build Angular applications the modern way — standalone components, signals for reactivity, signal/reactive/template forms chosen by version and complexity, dependency injection with inject(), lazy routing with guards and resolvers, SSR/hydration, accessibility, and TestBed/harness testing. Use when creating or modifying Angular projects, components, services, routes, or forms, or debugging Angular build/test failures.
---

# Angular Developer

Angular changes fast, and idioms from two versions ago are often today's
anti-patterns. The first move in any Angular codebase is therefore not
writing code — it's establishing which Angular you're in.

## Step 0: Establish the Version and House Style

- Read `package.json` (`@angular/core` version) and `angular.json` before
  generating anything. Features like signal forms, `resource`, and newer
  control flow depend on version; never use an API the project's version
  doesn't have.
- Match the existing style: standalone vs NgModule, signals vs RxJS-heavy,
  form strategy, test runner. Consistency with the codebase beats the
  newest idiom in an old app; in a new app, prefer current idioms.
- Scaffold with the CLI (`ng generate component|service|guard|…`) so file
  layout, naming, and test stubs match project conventions.
- New project: if the user names a version, use
  `npx @angular/cli@<version> new <name>`; else use an installed CLI
  (`ng version` to check) or `npx @angular/cli@latest new <name>`.

## Components

- Standalone components by default in modern Angular; declare dependencies
  in the component's `imports`.
- Inputs/outputs via signal APIs where supported: `input()`,
  `input.required()`, `model()` for two-way, `output()` for events.
  Treat inputs as read-only; derive with `computed()`, don't mutate.
- Templates use built-in control flow (`@if`, `@for` with `track`,
  `@switch`). `@for` without a stable `track` expression is a performance
  and correctness bug in lists that change.
- Keep components presentational where possible: data in via inputs,
  events out via outputs, fetching/state in services or smart containers.
- Host bindings via the `host` metadata object, not decorators scattered
  through the class.

## Reactivity: Signals First, RxJS Where It Fits

- Local/component state: `signal()`. Derived state: `computed()` — never
  an `effect()` writing to another signal to "keep them in sync"; that's
  derived state wearing a side-effect costume.
- Writable state that resets when a source changes: `linkedSignal()`.
- Async data as signal state: `resource()`/`rxResource()` where the
  version supports it, with explicit loading/error states in the template.
- `effect()` is for true side effects (logging, third-party DOM, storage
  sync) — and `afterRenderEffect` for DOM measurement. If an effect's
  only job is computing a value, it should be a `computed`.
- RxJS remains right for event streams (websockets, complex async
  orchestration, operators like `switchMap` for search-as-you-type).
  Bridge with `toSignal()`/`toObservable()` at the boundary instead of
  mixing paradigms inside one component. Mind subscription teardown
  (`takeUntilDestroyed`) for manual subscribes.

## Forms: Pick by Version and Complexity

- **Signal forms** (where the Angular version supports them): preferred
  for new forms. Field state is read by *calling* the field —
  `form.email().valid()`, not `form.email.valid()`. Initialize fields
  with `''`, `0`, or `[]`, never `null`/`undefined`. Constraints
  (required, min/max, disabled, readonly) are schema rules, not HTML
  attributes on `[formField]` inputs.
- **Reactive forms**: complex, dynamic, or heavily validated forms in
  apps not on signal forms; typed `FormGroup`/`FormControl`.
- **Template-driven**: genuinely simple forms only.
- In an existing app, match its current strategy unless migrating on
  purpose. Show validation errors only after touch/submit, tie messages
  to fields with `aria-describedby`, and never rely on color alone.

## Dependency Injection

- `inject()` in field initializers/constructor context; `providedIn:
  'root'` for app-wide singletons, component `providers` for scoped
  instances with a lifecycle.
- Tokens (`InjectionToken`) for config/primitives and interface-like
  abstractions; `useClass`/`useValue`/`useFactory` providers when the
  default construction doesn't fit.
- `inject()` outside an injection context throws — wrap callbacks with
  `runInInjectionContext` when you must create/inject lazily.
- Services own data access and shared state; components ask services,
  they don't fetch directly (except trivial, local cases).

## Routing

- Lazy-load feature routes (`loadComponent`/`loadChildren`) so initial
  bundles stay small; eager-load only the shell/first screen.
- Guards (`CanActivate`, `CanMatch`) for auth/feature access — remember
  client guards are UX, not security; the API must enforce authorization.
- Resolvers (`ResolveFn`) for data that must exist before activation;
  component-level `resource` when showing a loading state is better UX.
- Route params/query as inputs (`withComponentInputBinding`) where
  supported; typed, parsed, and validated — params are strings from an
  untrusted URL.
- Rendering: CSR by default; SSR + hydration for public/SEO-critical
  pages; prerender (SSG) for static routes. View Transitions for route
  animation where supported, respecting reduced-motion.

## Styling, Accessibility, Animation

- Component-scoped styles by default; global styles only for design
  tokens/base. Tailwind integrates via PostCSS if the project uses it —
  don't introduce it unasked.
- Prefer native CSS animations/transitions; reach for the legacy
  animations DSL only in codebases already using it.
- Accessibility: semantic elements first; for custom widgets (accordion,
  listbox, combobox, menu, tabs, tree, grid) follow the ARIA pattern
  fully — roles, states, and keyboard contract — or use Angular Aria
  headless primitives where available. Visible focus, labels on every
  control, errors announced (see the `accessibility` skill).

## Testing

- Unit/component tests with TestBed; query by role/text and interact as a
  user would. Component harnesses for Material/CDK-style components
  instead of brittle DOM selectors.
- Router tests via `RouterTestingHarness`; guard/resolver unit tests with
  mocked dependencies.
- E2E (Playwright/Cypress) for critical journeys only — few, stable,
  meaningful.
- Test behavior and rendered output, not private fields or signal
  internals.

## Verification Gate

After generating or changing code, always:

1. `ng build` (or the project's build script) — fix every error before
   declaring done; never hand back code that doesn't compile.
2. Run the affected tests; add tests for new behavior.
3. If UI changed, sanity-check rendering and keyboard interaction, not
   just compilation.

## Pitfalls

- Using APIs from a newer Angular than the project has.
- `effect()` for derived state; mutating signal values in place instead
  of setting new references.
- `@for` without `track`; nested loops assuming `$parent` exists (capture
  the outer index with `let`).
- Signal-form field flags read without calling the field; constraints as
  HTML attributes instead of schema rules.
- `inject()` in event handlers/callbacks outside injection context.
- Guards treated as a security boundary.
- Skipping the build because "the code looks right".

## Detailed reference index

The reference files below expand every topic of this skill with procedures,
worked examples, decision tables, edge cases and verification checklists.
Read the entry for the exact topic you are touching before improvising.

- [references/deep-01.md](references/deep-01.md)
- [references/deep-02.md](references/deep-02.md)
- [references/deep-03.md](references/deep-03.md)
- [references/deep-04.md](references/deep-04.md)
- [references/deep-05.md](references/deep-05.md)
- [references/deep-06.md](references/deep-06.md)
- [references/deep-07.md](references/deep-07.md)
- [references/deep-08.md](references/deep-08.md)
- [references/deep-09.md](references/deep-09.md)
- [references/deep-10.md](references/deep-10.md)
- [references/deep-11.md](references/deep-11.md)
- [references/deep-12.md](references/deep-12.md)
- [references/deep-13.md](references/deep-13.md)
- [references/deep-14.md](references/deep-14.md)
- [references/deep-15.md](references/deep-15.md)
- [references/deep-16.md](references/deep-16.md)
- [references/deep-17.md](references/deep-17.md)
- [references/deep-18.md](references/deep-18.md)
- [references/deep-19.md](references/deep-19.md)

- [references/core-depth.md](references/core-depth.md) — hand-written core depth: decision tables, worked examples, verification

### Topic coverage

- Angular Developer Guidelines
- When to Activate
- Creating New Projects
- Components
- Reactivity and Data Management
- Forms
- Dependency Injection
- Angular Aria
- Routing
- Styling and Animations
- Testing
- Tooling
- Anti-Patterns
- Related Skills
- Angular Animations
- Native CSS Animations (v20.2+ Recommended)
- animate.enter and animate.leave
- Event Bindings and Third-party Libraries
- Advanced CSS Animations
- Animating State and Styles
- Animating Auto Height
- Staggering and Parallel Animations
- Programmatic Control
- Legacy Animations DSL (Deprecated)
- Setup
- Defining Transitions
- Styling Headless Components
- Accordion
- Listbox
- Combobox, Select, and Multiselect
- Menu and Menubar
- Tabs
- Toolbar
- Tree
- Grid
- General Rules for Agents
- Angular CLI Guide for Agents
- Managing Dependencies
- Generating Code (ng generate or ng g)
- Development Server & Proxying
- Backend API Proxying
- Building the Application
- Deployment
- Testing with Component Harnesses
- Why Use Harnesses?
- Using a Harness in a Unit Test
- Example: Testing with a MatButtonHarness
- Key Concepts
- Component Styling
- Defining Styles
- View Encapsulation
- Usage
- Special Selectors
- :host
- :host-context()
- ::ng-deep
- Styles in Templates
- External Styles
- Component Definition
- Metadata Options
