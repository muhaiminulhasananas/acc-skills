# angular-developer — detailed reference 15

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Property 'value' does not exist on type 'FieldTree'

_Source area: `references/signal-forms.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **Property 'value' does not exist on type 'FieldTree'**, write the expected behaviour down first in terms of `.value()`, `WRONG`, `RIGHT`, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Property 'set' does not exist on type 'FieldTree'

_Source area: `references/signal-forms.md`._

Start **Property 'set' does not exist on type 'FieldTree'** from the contract, not from habit. A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Concretely, `WRONG`, `RIGHT` must keep their documented meaning.

## Type 'string[]' is not assignable to type 'string'

_Source area: `references/signal-forms.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **Type 'string[]' is not assignable to type 'string'**, write the expected behaviour down first in terms of `[formField]`, `<select>`, `WRONG`, `RIGHT`, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Rendering Strategies

_Source area: `references/rendering-strategies.md`._

Start **Rendering Strategies** from the contract, not from habit. A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Client-Side Rendering (CSR)

_Source area: `references/rendering-strategies.md`._

Treat the API contract as versioned and observable: stable field names, explicit error shapes, timeouts, and provenance (source, retrieval time, freshness) on every response you consume or produce. Applied to **Client-Side Rendering (CSR)**, that means naming the exact inputs, outputs and failure modes before touching anything.

## Static Site Generation (SSG / Prerendering)

_Source area: `references/rendering-strategies.md`._

**Static Site Generation (SSG / Prerendering)** is where this skill earns its keep: a component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Server-Side Rendering (SSR)

_Source area: `references/rendering-strategies.md`._

**Server-Side Rendering (SSR)** is where this skill earns its keep: a component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Hydration

_Source area: `references/rendering-strategies.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Applied to **Hydration**, the concrete surface is `@defer`.

## Decision Matrix

_Source area: `references/rendering-strategies.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Applied to **Decision Matrix**, that means naming the exact inputs, outputs and failure modes before touching anything.

## Route Transition Animations

_Source area: `references/route-animations.md`._

Start **Route Transition Animations** from the contract, not from habit. Routing decisions are product decisions: URL shape, loading cost, guard behaviour and error states should be chosen deliberately. Keep guards cheap and side-effect free; heavy data belongs in resolvers or component-level loading with a visible pending state.

## Enabling View Transitions

_Source area: `references/route-animations.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. For **Enabling View Transitions**, write the expected behaviour down first in terms of `withViewTransitions()`, then implement to that note. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

## How it Works

_Source area: `references/route-animations.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **How it Works**, write the expected behaviour down first, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Customizing with CSS

_Source area: `references/route-animations.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **Customizing with CSS**, write the expected behaviour down first in terms of `::view-transition-old()`, `::view-transition-new()`, `90ms`, `210ms`, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Advanced Control

_Source area: `references/route-animations.md`._

Start **Advanced Control** from the contract, not from habit. A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Concretely, `onViewTransitionCreated` must keep their documented meaning.
