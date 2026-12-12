# angular-developer — detailed reference 11

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## runInInjectionContext

_Source area: `references/injection-context.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. For **runInInjectionContext**, write the expected behaviour down first in terms of `runInInjectionContext`, `EnvironmentInjector`, `Injector`, `MyService`, then implement to that note. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

## assertInInjectionContext

_Source area: `references/injection-context.md`._

Start **assertInInjectionContext** from the contract, not from habit. Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log). Concretely, `assertInInjectionContext`, `ElementRef` must keep their documented meaning.

## Inputs

_Source area: `references/inputs.md`._

Forms are a state machine, not a bag of fields: pristine/dirty, touched, valid/invalid, submitting, and server-rejected states all need deliberate handling. Validate on the client for speed of feedback and again on the server for truth. Applied to **Inputs**, the concrete surface is `input`.

## Signal-based Inputs

_Source area: `references/inputs.md`._

Forms are a state machine, not a bag of fields: pristine/dirty, touched, valid/invalid, submitting, and server-rejected states all need deliberate handling. Validate on the client for speed of feedback and again on the server for truth. Applied to **Signal-based Inputs**, the concrete surface is `input()`, `InputSignal`, `Name: ${this.name()}`.

## Configuration Options

_Source area: `references/inputs.md`._

Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. Keep secrets out of the repository and document every variable beside a safe placeholder. Applied to **Configuration Options**, the concrete surface is `input`, `CustomButton`.

## Model Inputs (Two-Way Binding)

_Source area: `references/inputs.md`._

**Model Inputs (Two-Way Binding)** is where this skill earns its keep: forms are a state machine, not a bag of fields: pristine/dirty, touched, valid/invalid, submitting, and server-rejected states all need deliberate handling. The identifiers that pin it down are `model()`, `<button (click)="increment()">+</button>`, `CustomCounter`. Validate on the client for speed of feedback and again on the server for truth.

## Decorator-based Inputs (@Input)

_Source area: `references/inputs.md`._

Forms are a state machine, not a bag of fields: pristine/dirty, touched, valid/invalid, submitting, and server-rejected states all need deliberate handling. For **Decorator-based Inputs (@Input)**, write the expected behaviour down first, then implement to that note. Validate on the client for speed of feedback and again on the server for truth.

## Dependent State with linkedSignal

_Source area: `references/linked-signal.md`._

Start **Dependent State with linkedSignal** from the contract, not from habit. Derived state should be computed, not stored and synchronised by hand. Keep a single source of truth, derive everything else, and reserve side effects for genuine external interactions (logging, DOM, network) rather than state propagation. Concretely, `linkedSignal` must keep their documented meaning.

## Advanced Usage: Accounting for Previous State

_Source area: `references/linked-signal.md`._

Derived state should be computed, not stored and synchronised by hand. Keep a single source of truth, derive everything else, and reserve side effects for genuine external interactions (logging, DOM, network) rather than state propagation. Applied to **Advanced Usage: Accounting for Previous State**, the concrete surface is `source`, `computation`, `previous`, `linkedSignal`, `ShippingMethod`, `ShippingMethodPicker`.

## When to use linkedSignal vs computed vs effect

_Source area: `references/linked-signal.md`._

Derived state should be computed, not stored and synchronised by hand. Keep a single source of truth, derive everything else, and reserve side effects for genuine external interactions (logging, DOM, network) rather than state propagation. Applied to **When to use linkedSignal vs computed vs effect**, the concrete surface is `computed`, `linkedSignal`, `effect`.

## Route Loading Strategies

_Source area: `references/loading-strategies.md`._

**Route Loading Strategies** is where this skill earns its keep: routing decisions are product decisions: URL shape, loading cost, guard behaviour and error states should be chosen deliberately. Keep guards cheap and side-effect free; heavy data belongs in resolvers or component-level loading with a visible pending state.

## Eager Loading

_Source area: `references/loading-strategies.md`._

Energy decisions are portfolio decisions: price, volume shape, term, flexibility and counterparty risk trade against each other. For **Eager Loading**, write the expected behaviour down first in terms of `JavaScript`, then implement to that note. Compare options on total delivered cost under several load and price scenarios, not on headline rate alone.

## Lazy Loading

_Source area: `references/loading-strategies.md`._

Energy decisions are portfolio decisions: price, volume shape, term, flexibility and counterparty risk trade against each other. For **Lazy Loading**, write the expected behaviour down first in terms of `JavaScript`, then implement to that note. Compare options on total delivered cost under several load and price scenarios, not on headline rate alone.

## Lazy Loading Components

_Source area: `references/loading-strategies.md`._

Start **Lazy Loading Components** from the contract, not from habit. A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Concretely, `loadComponent`, `AdminComponent` must keep their documented meaning.
