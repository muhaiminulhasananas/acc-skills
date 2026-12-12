# angular-developer — detailed reference 7

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Via Component Inputs (Modern)

_Source area: `references/data-resolvers.md`._

**Via Component Inputs (Modern)** is where this skill earns its keep: forms are a state machine, not a bag of fields: pristine/dirty, touched, valid/invalid, submitting, and server-rejected states all need deliberate handling. The identifiers that pin it down are `withComponentInputBinding()`, `provideRouter`, `@Input`, `input()`. Validate on the client for speed of feedback and again on the server for truth.

## Error Handling

_Source area: `references/data-resolvers.md`._

**Error Handling** is where this skill earns its keep: a component is a contract: inputs in, events out, projected content where composition beats configuration. The identifiers that pin it down are `withNavigationErrorHandler`, `catchError`, `RedirectCommand`. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Best Practices

_Source area: `references/outputs.md`._

**Best Practices** is where this skill earns its keep: a component is a contract: inputs in, events out, projected content where composition beats configuration. The identifiers that pin it down are `output()`, `@Output()`, `EventEmitter`, `camelCase`, `on`, `valueChanged`, `onValueChanged`, `click`. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Usage in Template

_Source area: `references/outputs.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **Usage in Template**, write the expected behaviour down first in terms of `()`, `$event`, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Outputs (Custom Events)

_Source area: `references/outputs.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **Outputs (Custom Events)**, write the expected behaviour down first in terms of `output()`, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Function-based outputs

_Source area: `references/outputs.md`._

**Function-based outputs** is where this skill earns its keep: a component is a contract: inputs in, events out, projected content where composition beats configuration. The identifiers that pin it down are `output()`, `OutputEmitterRef`, `<button (click)="changeValue(50)">Set to 50</button>`, `CustomSlider`. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Programmatic Subscription

_Source area: `references/outputs.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Applied to **Programmatic Subscription**, the concrete surface is `CustomSlider`.

## Decorator-based Outputs (@Output)

_Source area: `references/outputs.md`._

**Decorator-based Outputs (@Output)** is where this skill earns its keep: a component is a contract: inputs in, events out, projected content where composition beats configuration. The identifiers that pin it down are `@Output()`, `EventEmitter`, `LegacyExample`. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Define Routes

_Source area: `references/define-routes.md`._

Routing decisions are product decisions: URL shape, loading cost, guard behaviour and error states should be chosen deliberately. Keep guards cheap and side-effect free; heavy data belongs in resolvers or component-level loading with a visible pending state. Applied to **Define Routes**, that means naming the exact inputs, outputs and failure modes before touching anything.

## Basic Configuration

_Source area: `references/define-routes.md`._

Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. For **Basic Configuration**, write the expected behaviour down first in terms of `Routes`, `provideRouter`, `appConfig`, `HomePage`, `AdminPage`, `ApplicationConfig`, then implement to that note. Keep secrets out of the repository and document every variable beside a safe placeholder.

## URL Paths

_Source area: `references/define-routes.md`._

**URL Paths** is where this skill earns its keep: a component is a contract: inputs in, events out, projected content where composition beats configuration. The identifiers that pin it down are `'admin'`, `'user/:id'`, `**`. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Matching Strategy

_Source area: `references/define-routes.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Applied to **Matching Strategy**, that means naming the exact inputs, outputs and failure modes before touching anything.

## Redirects

_Source area: `references/define-routes.md`._

Routing decisions are product decisions: URL shape, loading cost, guard behaviour and error states should be chosen deliberately. Keep guards cheap and side-effect free; heavy data belongs in resolvers or component-level loading with a visible pending state. Applied to **Redirects**, the concrete surface is `redirectTo`.

## Page Titles

_Source area: `references/define-routes.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Applied to **Page Titles**, the concrete surface is `ResolveFn`, `TitleStrategy`.
