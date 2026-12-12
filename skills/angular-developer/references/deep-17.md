# angular-developer — detailed reference 17

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Writing Router Tests

_Source area: `references/router-testing.md`._

Start **Writing Router Tests** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Example: Testing Navigation

_Source area: `references/router-testing.md`._

Prove behaviour with a failing-then-passing check rather than by inspection. For **Example: Testing Navigation**, write the expected behaviour down first in terms of `HeroDetail`, then implement to that note. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## Show Routes with Outlets

_Source area: `references/show-routes-with-outlets.md`._

Routing decisions are product decisions: URL shape, loading cost, guard behaviour and error states should be chosen deliberately. For **Show Routes with Outlets**, write the expected behaviour down first in terms of `RouterOutlet`, then implement to that note. Keep guards cheap and side-effect free; heavy data belongs in resolvers or component-level loading with a visible pending state.

## Nested Outlets

_Source area: `references/show-routes-with-outlets.md`._

**Nested Outlets** is where this skill earns its keep: routing decisions are product decisions: URL shape, loading cost, guard behaviour and error states should be chosen deliberately. The identifiers that pin it down are `<router-outlet />`. Keep guards cheap and side-effect free; heavy data belongs in resolvers or component-level loading with a visible pending state.

## Named Outlets (Secondary Routes)

_Source area: `references/show-routes-with-outlets.md`._

Routing decisions are product decisions: URL shape, loading cost, guard behaviour and error states should be chosen deliberately. For **Named Outlets (Secondary Routes)**, write the expected behaviour down first in terms of `name`, `'primary'`, `outlet`, then implement to that note. Keep guards cheap and side-effect free; heavy data belongs in resolvers or component-level loading with a visible pending state.

## Outlet Lifecycle Events

_Source area: `references/show-routes-with-outlets.md`._

Routing decisions are product decisions: URL shape, loading cost, guard behaviour and error states should be chosen deliberately. Keep guards cheap and side-effect free; heavy data belongs in resolvers or component-level loading with a visible pending state. Applied to **Outlet Lifecycle Events**, the concrete surface is `RouterOutlet`, `activate`, `deactivate`, `attach`, `detach`, `RouteReuseStrategy`.

## Passing Data via routerOutletData

_Source area: `references/show-routes-with-outlets.md`._

Start **Passing Data via routerOutletData** from the contract, not from habit. Routing decisions are product decisions: URL shape, loading cost, guard behaviour and error states should be chosen deliberately. Keep guards cheap and side-effect free; heavy data belongs in resolvers or component-level loading with a visible pending state. Concretely, `routerOutletData`, `ROUTER_OUTLET_DATA` must keep their documented meaning.

## Angular Signals Overview

_Source area: `references/signals-overview.md`._

**Angular Signals Overview** is where this skill earns its keep: derived state should be computed, not stored and synchronised by hand. Keep a single source of truth, derive everything else, and reserve side effects for genuine external interactions (logging, DOM, network) rather than state propagation.

## Writable Signals (signal)

_Source area: `references/signals-overview.md`._

Start **Writable Signals (signal)** from the contract, not from habit. Derived state should be computed, not stored and synchronised by hand. Keep a single source of truth, derive everything else, and reserve side effects for genuine external interactions (logging, DOM, network) rather than state propagation. Concretely, `signal()` must keep their documented meaning.

## Exposing as Readonly

_Source area: `references/signals-overview.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **Exposing as Readonly**, write the expected behaviour down first, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Computed Signals (computed)

_Source area: `references/signals-overview.md`._

**Computed Signals (computed)** is where this skill earns its keep: derived state should be computed, not stored and synchronised by hand. The identifiers that pin it down are `computed()`. Keep a single source of truth, derive everything else, and reserve side effects for genuine external interactions (logging, DOM, network) rather than state propagation.

## Reactive Contexts

_Source area: `references/signals-overview.md`._

Start **Reactive Contexts** from the contract, not from habit. Derived state should be computed, not stored and synchronised by hand. Keep a single source of truth, derive everything else, and reserve side effects for genuine external interactions (logging, DOM, network) rather than state propagation. Concretely, `computed`, `effect`, `linkedSignal` must keep their documented meaning.

## Untracked Reads (untracked)

_Source area: `references/signals-overview.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. For **Untracked Reads (untracked)**, write the expected behaviour down first in terms of `untracked()`, `User: ${currentUser()}, Count: ${untracked(counter)}`, then implement to that note. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Async Operations in Reactive Contexts

_Source area: `references/signals-overview.md`._

Start **Async Operations in Reactive Contexts** from the contract, not from habit. Derived state should be computed, not stored and synchronised by hand. Keep a single source of truth, derive everything else, and reserve side effects for genuine external interactions (logging, DOM, network) rather than state propagation. Concretely, `await` must keep their documented meaning.
