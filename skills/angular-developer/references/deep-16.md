# angular-developer — detailed reference 16

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Route Guards

_Source area: `references/route-guards.md`._

Start **Route Guards** from the contract, not from habit. Routing decisions are product decisions: URL shape, loading cost, guard behaviour and error states should be chosen deliberately. Keep guards cheap and side-effect free; heavy data belongs in resolvers or component-level loading with a visible pending state.

## Types of Guards

_Source area: `references/route-guards.md`._

Start **Types of Guards** from the contract, not from habit. Routing decisions are product decisions: URL shape, loading cost, guard behaviour and error states should be chosen deliberately. Keep guards cheap and side-effect free; heavy data belongs in resolvers or component-level loading with a visible pending state. Concretely, `CanActivate`, `CanActivateChild`, `CanDeactivate`, `CanMatch`, `false` must keep their documented meaning.

## Creating a Guard

_Source area: `references/route-guards.md`._

Routing decisions are product decisions: URL shape, loading cost, guard behaviour and error states should be chosen deliberately. For **Creating a Guard**, write the expected behaviour down first in terms of `CanActivateFn`, `AuthService`, then implement to that note. Keep guards cheap and side-effect free; heavy data belongs in resolvers or component-level loading with a visible pending state.

## Applying Guards

_Source area: `references/route-guards.md`._

**Applying Guards** is where this skill earns its keep: routing decisions are product decisions: URL shape, loading cost, guard behaviour and error states should be chosen deliberately. Keep guards cheap and side-effect free; heavy data belongs in resolvers or component-level loading with a visible pending state.

## Return Values

_Source area: `references/route-guards.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Applied to **Return Values**, the concrete surface is `boolean`, `true`, `false`, `UrlTree`, `RedirectCommand`, `Observable`, `Promise`.

## Security Note

_Source area: `references/route-guards.md`._

Start **Security Note** from the contract, not from habit. Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

## Router Lifecycle and Events

_Source area: `references/router-lifecycle.md`._

Start **Router Lifecycle and Events** from the contract, not from habit. Routing decisions are product decisions: URL shape, loading cost, guard behaviour and error states should be chosen deliberately. Keep guards cheap and side-effect free; heavy data belongs in resolvers or component-level loading with a visible pending state. Concretely, `Router.events` must keep their documented meaning.

## Common Router Events (Chronological)

_Source area: `references/router-lifecycle.md`._

Start **Common Router Events (Chronological)** from the contract, not from habit. Routing decisions are product decisions: URL shape, loading cost, guard behaviour and error states should be chosen deliberately. Keep guards cheap and side-effect free; heavy data belongs in resolvers or component-level loading with a visible pending state. Concretely, `NavigationStart`, `RoutesRecognized`, `GuardsCheckStart`, `End`, `canActivate`, `canMatch`, `ResolveStart`, `NavigationEnd` must keep their documented meaning.

## Subscribing to Events

_Source area: `references/router-lifecycle.md`._

**Subscribing to Events** is where this skill earns its keep: a component is a contract: inputs in, events out, projected content where composition beats configuration. The identifiers that pin it down are `Router`, `events`, `NavigationStart`, `NavigationEnd`, `MyService`. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Debugging

_Source area: `references/router-lifecycle.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **Debugging**, write the expected behaviour down first, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Common Use Cases

_Source area: `references/router-lifecycle.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Applied to **Common Use Cases**, the concrete surface is `NavigationStart`, `NavigationEnd`, `Cancel`, `Error`, `Scroll`.

## Testing with the RouterTestingHarness

_Source area: `references/router-testing.md`._

Start **Testing with the RouterTestingHarness** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `RouterTestingHarness` must keep their documented meaning.

## Setting Up for Router Testing

_Source area: `references/router-testing.md`._

**Setting Up for Router Testing** is where this skill earns its keep: prove behaviour with a failing-then-passing check rather than by inspection. The identifiers that pin it down are `RouterTestingHarness`, `provideRouter`, `TestBed`. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Example Setup

_Source area: `references/router-testing.md`._

Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. Keep secrets out of the repository and document every variable beside a safe placeholder. Applied to **Example Setup**, the concrete surface is `TestBed`, `RouterTestingHarness`, `HeroDetail`.
