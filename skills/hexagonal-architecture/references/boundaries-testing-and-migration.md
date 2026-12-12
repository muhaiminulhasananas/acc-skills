# Boundaries, testing per layer, and slice-by-slice migration

Companion to the main skill. Ports & Adapters keeps business logic
independent of frameworks, transport, and persistence: the core depends on
abstract ports, adapters implement them at the edges, and dependencies point
inward only.

## When it pays, when it does not

Use it for features where maintainability/testability matter long-term;
refactoring layered or framework-heavy code where domain logic is mixed with
I/O; supporting several interfaces for one use case (HTTP, CLI, queue
workers, cron); replacing infrastructure (database, external APIs, message
bus) without rewriting business rules. Skip the ceremony for throwaway
scripts and thin CRUD with no rules — ports around nothing are just files.

## The pieces, precisely

- **Domain model** — entities/value objects and business rules. No framework
  imports, ever.
- **Use cases (application layer)** — orchestrate domain behaviour and
  workflow steps; validate application-level invariants; return plain data.
- **Inbound ports** — contracts for what the application can do
  (commands/queries/use-case interfaces).
- **Outbound ports** — contracts for what the application needs: repositories,
  gateways, event publishers, clock, UUID. They model capabilities, not
  technologies (`OrderRepositoryPort`, `BillingGatewayPort`, `LoggerPort`,
  `ClockPort` — not `PostgresPort` or `StripePort`). They usually live in the
  application layer; domain only when the abstraction is truly domain-level.
- **Adapters** — inbound (HTTP controllers, CLI, queue consumers) convert
  protocol input to use-case input; outbound (DB repositories, SDK wrappers)
  map app contracts to concrete APIs/ORMs. Mapping stays in adapters.
- **Composition root** — the single wiring location binding concrete adapters
  to use cases. Centralized, explicit, auditable; no hidden service locator
  or global singletons spread across files.

Dependency direction: adapters → application/domain; application → port
interfaces; domain → domain-only abstractions and nothing external.

```mermaid
flowchart LR
  Client["Client (HTTP/CLI/Worker)"] --> InboundAdapter["Inbound Adapter"]
  InboundAdapter -->|"calls"| UseCase["UseCase (Application Layer)"]
  UseCase -->|"uses"| OutboundPort["OutboundPort (Interface)"]
  OutboundAdapter["Outbound Adapter"] -->|"implements"| OutboundPort
  OutboundAdapter --> ExternalSystem["DB/API/Queue"]
  UseCase --> DomainModel["DomainModel"]
```

## Building one slice, step by step

1. Model the use-case boundary: one use case, clear input/output DTOs.
   Transport details (Express `req`, GraphQL `context`, job payload wrappers)
   stay outside.
2. Define outbound ports first: every side effect becomes a port.
3. Implement the use case as pure orchestration: ports arrive via
   constructor/arguments; it coordinates domain rules and returns plain
   structures. Prefer immutable transformations — e.g. `markAuthorized`
   returns a new `Order` rather than mutating in place.
4. Build adapters at the edge; inbound converts protocol → input, outbound
   maps contract → concrete API/query. Errors are translated across
   boundaries (infra errors → application/domain errors).
5. Wire in the composition root: instantiate adapters, inject into use cases.
6. Test per boundary (below).

Feature-first layout:

```text
src/features/orders/
  domain/            Order.ts, OrderPolicy.ts
  application/
    ports/inbound/   CreateOrder.ts
    ports/outbound/  OrderRepositoryPort.ts, PaymentGatewayPort.ts
    use-cases/       CreateOrderUseCase.ts
  adapters/
    inbound/http/    createOrderRoute.ts
    outbound/postgres/ PostgresOrderRepository.ts
    outbound/stripe/   StripePaymentGateway.ts
  composition/       ordersContainer.ts
```

Worked example in words: `CreateOrderUseCase` receives
`OrderRepositoryPort` (`save`, `findById`) and `PaymentGatewayPort`
(`authorize({orderId, amountCents}) → {authorizationId}`). Execute: create the
`Order` via its factory, authorize payment, produce the authorized order
immutably, save it, return `{orderId, authorizationId}`. The Postgres adapter
implements `save` with a parameterized insert and `findById` by mapping the
row back through `Order.rehydrate(row)` — database rows never leak upward.
The composition root is a factory taking `{db, stripe}` clients and returning
the wired use case.

## Multi-language mapping (same rules, different syntax)

| Ecosystem | Ports | Use cases | Composition |
|---|---|---|---|
| TypeScript/JS | interfaces/types in `application/ports/*` | classes/functions, constructor/argument injection | explicit factory/container module |
| Java | interfaces in `application.port.in/out` | plain classes; Spring `@Service` optional, not required | Spring config or manual wiring class, outside domain/use-case classes |
| Kotlin | Kotlin interfaces; packages mirror Java split | constructor injection (Koin/Dagger/Spring/manual) | module definitions or composition functions; avoid service locator |
| Go | small interfaces owned by the consuming application package | structs with interface fields + explicit `New...` constructors | `cmd/<app>/main.go` or a dedicated wiring package |

Go packages: `internal/<feature>/domain`, `application`, `ports`,
`adapters/inbound`, `adapters/outbound`.

## Testing guidance, same boundaries

- **Domain tests** — pure rules, no mocks, no framework setup.
- **Use-case unit tests** — fakes/stubs for outbound ports; assert business
  outcomes and port interactions. If a use case needs heavy mocking, a port
  is probably too wide.
- **Outbound adapter contract tests** — one shared suite at port level, run
  against every adapter implementation (in-memory fake included; the fake
  must honour the same contract or unit tests lie).
- **Inbound adapter tests** — protocol mapping both ways, including
  output/error translation back to HTTP/CLI/queue shapes.
- **Adapter integration tests** — real infrastructure for serialization,
  schema/query behaviour, retries, timeouts.
- **End-to-end** — critical journeys through inbound adapter → use case →
  outbound adapter.
- **Refactor safety** — characterization tests before extraction; keep until
  new boundary behaviour is proven equivalent.

## Migration playbook (no big-bang rewrites)

1. Pick one vertical slice (single endpoint/job) with frequent change pain.
   Slice-selection rule: high churn, low blast radius first.
2. Extract the use-case boundary with explicit input/output types.
3. Introduce outbound ports around existing infrastructure calls — facade
   first: wrap legacy services behind ports before replacing internals.
4. Move orchestration from controllers/services into the use case.
5. Keep old adapters, delegating to the new use case (strangler approach:
   current endpoints stay, one use case at a time moves behind ports).
6. Add boundary tests (unit + adapter integration).
7. Repeat slice by slice. Freeze composition early so new dependencies cannot
   leak into domain/use-case layers. Keep a reversible toggle or route switch
   per migrated slice until production behaviour is verified — that is the
   rollback path.

## Anti-patterns

Domain entities importing ORM models, web framework types, or SDK clients;
use cases reading `req`/`res`/queue metadata; returning DB rows from use
cases unmapped; adapters calling each other instead of flowing through
use-case ports; wiring scattered with hidden global singletons; ports named
after technologies; validation only in the adapter (invariants belong in the
use case/domain too) or only in the domain (boundary shape validation belongs
in the adapter).

## Best-practices checklist

- [ ] Domain/use-case layers import only internal types and ports
- [ ] Every external dependency sits behind an outbound port
- [ ] Validation at boundaries: adapter shape + use-case invariants
- [ ] Immutable transformations; errors translated across boundaries
- [ ] Composition root explicit and easy to audit
- [ ] Use cases testable with simple in-memory fakes
- [ ] Refactor starts from one slice with behaviour-preserving tests
- [ ] Language/framework specifics confined to adapters
