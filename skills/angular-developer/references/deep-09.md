# angular-developer — detailed reference 9

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## End-to-End (E2E) Testing

_Source area: `references/e2e-testing.md`._

Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Applied to **End-to-End (E2E) Testing**, that means naming the exact inputs, outputs and failure modes before touching anything.

## Running E2E Tests

_Source area: `references/e2e-testing.md`._

Start **Running E2E Tests** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `package.json`, `angular.json`, `npm run`, `ng e2e` must keep their documented meaning.

## Test Structure

_Source area: `references/e2e-testing.md`._

Start **Test Structure** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `cypress/e2e/`, `e2e/` must keep their documented meaning.

## Cypress Example

_Source area: `references/e2e-testing.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Applied to **Cypress Example**, that means naming the exact inputs, outputs and failure modes before touching anything.

## Playwright Example

_Source area: `references/e2e-testing.md`._

Start **Playwright Example** from the contract, not from habit. A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Side Effects with effect and afterRenderEffect

_Source area: `references/effects.md`._

Start **Side Effects with effect and afterRenderEffect** from the contract, not from habit. Derived state should be computed, not stored and synchronised by hand. Keep a single source of truth, derive everything else, and reserve side effects for genuine external interactions (logging, DOM, network) rather than state propagation.

## When to use effect

_Source area: `references/effects.md`._

Derived state should be computed, not stored and synchronised by hand. For **When to use effect**, write the expected behaviour down first in terms of `localStorage`, `sessionStorage`, `<canvas>`, `.set()`, `.update()`, `ExpressionChangedAfterItHasBeenChecked`, `computed()`, `linkedSignal()`, then implement to that note. Keep a single source of truth, derive everything else, and reserve side effects for genuine external interactions (logging, DOM, network) rather than state propagation.

## DOM Manipulation with afterRenderEffect

_Source area: `references/effects.md`._

**DOM Manipulation with afterRenderEffect** is where this skill earns its keep: derived state should be computed, not stored and synchronised by hand. The identifiers that pin it down are `effect`, `afterRenderEffect`. Keep a single source of truth, derive everything else, and reserve side effects for genuine external interactions (logging, DOM, network) rather than state propagation.

## Render Phases

_Source area: `references/effects.md`._

Separate gathering evidence from judging it. For **Render Phases**, write the expected behaviour down first in terms of `afterRenderEffect`, `earlyRead`, `write`, `mixedReadWrite`, `read`, `NEVER`, `ElementRef`, then implement to that note. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered.

## Basic Usage

_Source area: `references/resource.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Applied to **Basic Usage**, the concrete surface is `resource`, `params`, `computed`, `loader`, `/api/users/${params.id}`, `UserProfile`.

## Async Reactivity with resource

_Source area: `references/resource.md`._

Derived state should be computed, not stored and synchronised by hand. For **Async Reactivity with resource**, write the expected behaviour down first in terms of `resource`, `Resource`, `IMPORTANT`, then implement to that note. Keep a single source of truth, derive everything else, and reserve side effects for genuine external interactions (logging, DOM, network) rather than state propagation.

## Aborting Requests

_Source area: `references/resource.md`._

Start **Aborting Requests** from the contract, not from habit. Treat the API contract as versioned and observable: stable field names, explicit error shapes, timeouts, and provenance (source, retrieval time, freshness) on every response you consume or produce. Concretely, `params`, `Resource`, `abortSignal`, `fetch` must keep their documented meaning.

## Reloading Data

_Source area: `references/resource.md`._

**Reloading Data** is where this skill earns its keep: keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. The identifiers that pin it down are `.reload()`. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible.

## Resource Status Signals

_Source area: `references/resource.md`._

**Resource Status Signals** is where this skill earns its keep: derived state should be computed, not stored and synchronised by hand. The identifiers that pin it down are `Resource`, `value()`, `undefined`, `hasValue()`, `true`, `isLoading()`, `error()`, `status()`. Keep a single source of truth, derive everything else, and reserve side effects for genuine external interactions (logging, DOM, network) rather than state propagation.
