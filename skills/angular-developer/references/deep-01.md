# angular-developer — detailed reference 1

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Angular Developer Guidelines

_Source area: `SKILL.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Applied to **Angular Developer Guidelines**, that means naming the exact inputs, outputs and failure modes before touching anything.

## When to Activate

_Source area: `SKILL.md`._

**When to Activate** is where this skill earns its keep: a component is a contract: inputs in, events out, projected content where composition beats configuration. The identifiers that pin it down are `linkedSignal`, `resource`, `ng build`, `ARIA`. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Creating New Projects

_Source area: `SKILL.md`._

Start **Creating New Projects** from the contract, not from habit. A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Concretely, `ng new`, `npx`, `npx @angular/cli@<requested_version> new <project-name>`, `ng version`, `ng new <project-name>`, `npx @angular/cli@latest new <project-name>`, `requested_version`, `references/signal-forms.md` must keep their documented meaning.

## Components

_Source area: `SKILL.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Applied to **Components**, the concrete surface is `https://angular.dev/guide/components`, `references/components.md`, `references/inputs.md`, `references/outputs.md`, `references/host-elements.md`.

## Reactivity and Data Management

_Source area: `SKILL.md`._

Derived state should be computed, not stored and synchronised by hand. For **Reactivity and Data Management**, write the expected behaviour down first in terms of `signal`, `computed`, `untracked`, `linkedSignal`, `resource`, `effect`, `afterRenderEffect`, `references/signals-overview.md`, then implement to that note. Keep a single source of truth, derive everything else, and reserve side effects for genuine external interactions (logging, DOM, network) rather than state propagation.

## Forms

_Source area: `SKILL.md`._

Forms are a state machine, not a bag of fields: pristine/dirty, touched, valid/invalid, submitting, and server-rejected states all need deliberate handling. For **Forms**, write the expected behaviour down first in terms of `references/signal-forms.md`, `references/template-driven-forms.md`, `references/reactive-forms.md`, then implement to that note. Validate on the client for speed of feedback and again on the server for truth.

## Dependency Injection

_Source area: `SKILL.md`._

Start **Dependency Injection** from the contract, not from habit. Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log). Concretely, `inject()`, `providedIn: 'root'`, `InjectionToken`, `useClass`, `useValue`, `useFactory`, `runInInjectionContext`, `assertInInjectionContext` must keep their documented meaning.

## Angular Aria

_Source area: `SKILL.md`._

Start **Angular Aria** from the contract, not from habit. A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Concretely, `ARIA`, `references/angular-aria.md` must keep their documented meaning.

## Routing

_Source area: `SKILL.md`._

Routing decisions are product decisions: URL shape, loading cost, guard behaviour and error states should be chosen deliberately. For **Routing**, write the expected behaviour down first in terms of `<router-outlet>`, `RouterLink`, `Router`, `CanActivate`, `CanMatch`, `ResolveFn`, `references/define-routes.md`, `references/loading-strategies.md`, then implement to that note. Keep guards cheap and side-effect free; heavy data belongs in resolvers or component-level loading with a visible pending state.

## Styling and Animations

_Source area: `SKILL.md`._

**Styling and Animations** is where this skill earns its keep: a component is a contract: inputs in, events out, projected content where composition beats configuration. The identifiers that pin it down are `references/tailwind-css.md`, `references/angular-animations.md`, `references/component-styling.md`. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Testing

_Source area: `SKILL.md`._

Start **Testing** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `TestBed`, `RouterTestingHarness`, `references/testing-fundamentals.md`, `references/component-harnesses.md`, `references/router-testing.md`, `references/e2e-testing.md` must keep their documented meaning.

## Tooling

_Source area: `SKILL.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **Tooling**, write the expected behaviour down first in terms of `references/cli.md`, `references/mcp.md`, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Anti-Patterns

_Source area: `SKILL.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **Anti-Patterns**, write the expected behaviour down first in terms of `null`, `undefined`, `''`, `, or`, `form.field.valid()`, `form.field().valid()`, `min`, `max`, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Related Skills

_Source area: `SKILL.md`._

Start **Related Skills** from the contract, not from habit. A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Concretely, `tdd-workflow`, `security-review`, `frontend-patterns`, `React/Next.js` must keep their documented meaning.
