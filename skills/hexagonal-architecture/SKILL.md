---
name: hexagonal-architecture
description: Design or refactor toward Ports & Adapters — a framework-free domain, use cases behind inbound ports, infrastructure behind outbound ports, and one composition root. Use when business logic is entangled with I/O or one use case needs several entry points (HTTP, CLI, queue, cron).
---

# Hexagonal Architecture (Ports & Adapters)

The point is dependency direction: business rules depend on nothing
external; everything external depends on the rules. Databases, frameworks,
and APIs become replaceable details at the edge instead of load-bearing
walls through the middle of the codebase.

## The pieces

- **Domain** — entities, value objects, invariants. Pure code, no
  framework or ORM imports, testable with plain assertions.
- **Use cases (application layer)** — orchestrate one business operation:
  load, decide via domain, persist, publish. They speak in application
  input/output types, never HTTP requests or SQL rows.
- **Inbound ports** — the contracts use cases expose ("place order",
  "register user"). HTTP controllers, CLI commands, queue consumers, and
  cron jobs are *inbound adapters* that translate protocol input into
  use-case calls.
- **Outbound ports** — interfaces the application needs from the world:
  repositories, payment gateways, event publishers, clock, ID generator.
  Defined by the application, in its vocabulary.
- **Outbound adapters** — implementations of those ports using real
  infrastructure; all mapping between domain types and wire/DB shapes
  lives here.
- **Composition root** — the single place concrete adapters are wired into
  use cases (usually `main`). No service locators, no hidden singletons
  scattered through modules.

Dependency rule, mechanically checkable: adapters → application → domain;
domain → nothing. If a domain file imports a web framework, the
architecture has already leaked.

## Building a slice

1. **Name the use case and its boundary types.** Input: plain data the
   operation needs. Output: result or typed errors. No protocol types.
2. **Define outbound ports from the use case's needs**, not from the
   database schema: `OrderRepository.save(order)`, not a generic CRUD
   interface mirroring tables.
3. **Write the use case against ports only.** Validation of invariants
   lives in the domain; orchestration (order of steps, transaction
   boundaries) lives here.
4. **Write adapters.** Inbound: parse/validate protocol input, call the
   use case, map result/errors back to status codes or exit codes.
   Outbound: translate domain objects to rows/API payloads, translate
   infrastructure failures into application errors.
5. **Wire in the composition root** and add tests per boundary (below).

```ts
// application/ports.ts — defined by the application, in its own words
export interface PaymentGateway {
  charge(amount: Money, source: PaymentSource): Promise<ChargeResult>;
}

// application/place-order.ts
export class PlaceOrder {
  constructor(private orders: OrderRepository, private payments: PaymentGateway) {}
  async execute(input: PlaceOrderInput): Promise<PlaceOrderResult> {
    const order = Order.create(input.items);        // domain invariants
    const charge = await this.payments.charge(order.total(), input.payment);
    if (!charge.ok) return { status: "payment-declined", reason: charge.reason };
    await this.orders.save(order.markPaid(charge.id));
    return { status: "placed", orderId: order.id };
  }
}
```

The HTTP adapter then only translates JSON ↔ `PlaceOrderInput`; a CLI or
queue adapter reuses the identical use case.

## Testing per boundary

- **Domain:** pure unit tests, no mocks.
- **Use cases:** in-memory fakes for outbound ports; assert outcomes and
  that the right ports were called.
- **Outbound adapters:** contract tests shared across implementations of
  a port (fake and real both pass), plus integration tests against real
  infrastructure for serialization, queries, retries, timeouts.
- **Inbound adapters:** protocol mapping tests — malformed input, error
  mapping, status codes.
- **End to end:** a few critical journeys through the real stack.

## Migrating an existing codebase

Do not rewrite. Strangle slice by slice:

1. Pick a high-churn, low-blast-radius flow (one endpoint or job).
2. Add characterization tests pinning current behavior.
3. Extract the use case; wrap existing infrastructure calls behind
   outbound ports (facade first, replace internals later).
4. Point the old controller at the new use case; keep a toggle or route
   switch until production behavior is verified, then remove the old path.
5. Centralize wiring early so new dependencies stop leaking inward.
6. Repeat. The architecture emerges from migrated slices, not from a
   big-bang folder restructure.

## When not to use it

A small CRUD app with one interface and no meaningful domain rules does
not need ports; the indirection would cost more than it saves. Adopt
hexagonal structure where rules are complex, interfaces multiply, or
infrastructure churn is real — and apply it per bounded context, not as
a uniform tax on every module.

## Verification gate

- [ ] Domain and use-case code import no framework/ORM/SDK types
      (enforced by lint/import rules where possible)
- [ ] Every external dependency sits behind an outbound port
- [ ] Use cases run in tests with in-memory fakes, no infrastructure
- [ ] Errors are translated at boundaries; infra exceptions do not leak inward
- [ ] Wiring happens in one composition root
- [ ] Migrated slices have characterization tests and a rollback toggle

## Pitfalls

- Ports that mirror database tables or vendor SDKs one-to-one — the
  application ends up speaking infrastructure anyway.
- Anemic domain: entities as data bags, all rules in use cases. Push
  invariants into the domain where they cannot be bypassed.
- Adapters calling each other directly, bypassing use cases.
- One giant "application service" per aggregate doing everything; prefer
  one class per use case.
- Returning ORM entities from use cases "temporarily" — temporary leaks
  become the API.

## Deep-dive reference

See [`references/boundaries-testing-and-migration.md`](references/boundaries-testing-and-migration.md) for boundary rules, slice construction, multi-language mapping, per-layer testing, strangler migration playbook.
