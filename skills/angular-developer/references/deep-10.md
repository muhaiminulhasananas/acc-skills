# angular-developer — detailed reference 10

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Local Mutation

_Source area: `references/resource.md`._

**Local Mutation** is where this skill earns its keep: a component is a contract: inputs in, events out, projected content where composition beats configuration. The identifiers that pin it down are `'local'`. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Reactive Data Fetching with httpResource

_Source area: `references/resource.md`._

Derived state should be computed, not stored and synchronised by hand. Keep a single source of truth, derive everything else, and reserve side effects for genuine external interactions (logging, DOM, network) rather than state propagation. Applied to **Reactive Data Fetching with httpResource**, the concrete surface is `HttpClient`, `httpResource`.

## Hierarchical Injectors

_Source area: `references/hierarchical-injectors.md`._

Inject collaborators instead of constructing them, so tests can substitute fakes and lifetimes are explicit. For **Hierarchical Injectors**, write the expected behaviour down first, then implement to that note. Choose provider scope by lifetime: application-wide singletons for stateless or shared state, narrower scopes for per-feature or per-component state.

## Types of Injector Hierarchies

_Source area: `references/hierarchical-injectors.md`._

Inject collaborators instead of constructing them, so tests can substitute fakes and lifetimes are explicit. For **Types of Injector Hierarchies**, write the expected behaviour down first in terms of `EnvironmentInjector`, `@Injectable({ providedIn: 'root' })`, `ApplicationConfig.providers`, `ElementInjector`, `providers`, `viewProviders`, `@Component()`, `@Directive()`, then implement to that note. Choose provider scope by lifetime: application-wide singletons for stateless or shared state, narrower scopes for per-feature or per-component state.

## Resolution Rules

_Source area: `references/hierarchical-injectors.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Applied to **Resolution Rules**, the concrete surface is `ElementInjector`, `EnvironmentInjector`.

## Resolution Modifiers

_Source area: `references/hierarchical-injectors.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **Resolution Modifiers**, write the expected behaviour down first in terms of `inject()`, `optional`, `null`, `self`, `ElementInjector`, `skipSelf`, `host`, `MyService`, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## providers vs viewProviders

_Source area: `references/hierarchical-injectors.md`._

Inject collaborators instead of constructing them, so tests can substitute fakes and lifetimes are explicit. For **providers vs viewProviders**, write the expected behaviour down first in terms of `providers`, `<ng-content>`, `viewProviders`, then implement to that note. Choose provider scope by lifetime: application-wide singletons for stateless or shared state, narrower scopes for per-feature or per-component state.

## Component Host Elements

_Source area: `references/host-elements.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **Component Host Elements**, write the expected behaviour down first, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Binding to the Host Element

_Source area: `references/host-elements.md`._

**Binding to the Host Element** is where this skill earns its keep: a component is a contract: inputs in, events out, projected content where composition beats configuration. The identifiers that pin it down are `host`, `@Component`, `CustomSlider`, `KeyboardEvent`. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Legacy Decorators

_Source area: `references/host-elements.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **Legacy Decorators**, write the expected behaviour down first in terms of `@HostBinding`, `@HostListener`, `HostBinding`, `HostListener`, `CustomSlider`, `KeyboardEvent`, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Binding Collisions

_Source area: `references/host-elements.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Applied to **Binding Collisions**, that means naming the exact inputs, outputs and failure modes before touching anything.

## Injecting Host Attributes

_Source area: `references/host-elements.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Applied to **Injecting Host Attributes**, the concrete surface is `HostAttributeToken`, `inject`, `<ng-content />`, `AppButton`.

## Injection Context

_Source area: `references/injection-context.md`._

**Injection Context** is where this skill earns its keep: treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. The identifiers that pin it down are `inject()`. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

## Where is an Injection Context Available?

_Source area: `references/injection-context.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. For **Where is an Injection Context Available?**, write the expected behaviour down first in terms of `@Injectable`, `@Component`, `@Directive`, `@Pipe`, `useFactory`, `InjectionToken`, `HttpClient`, `AuthService`, then implement to that note. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).
