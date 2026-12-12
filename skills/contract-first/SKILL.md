---
name: contract-first
description: Coordinate frontend/backend or service-to-service work through one authoritative machine-checkable contract (OpenAPI, AsyncAPI, Protobuf, JSON Schema) with generated types and contract-verified integration. Use when parallel teams or agents evolve an API or event schema.
---

# Contract-First Collaboration

When two sides build against a boundary in parallel — frontend/backend, service/service, producer/consumer — the boundary needs one authoritative, machine-checkable definition. Not a wiki page, not "look at my code", not types copied into both repos. A contract both sides generate from and verify against, so drift fails a build instead of reaching production.

## Pick the contract format

- **REST/HTTP APIs:** OpenAPI.
- **Events/messages:** AsyncAPI or JSON Schema per event.
- **RPC / strongly-typed services:** Protocol Buffers (or equivalent IDL).
- **Shared data shapes only:** JSON Schema.

Use the format the ecosystem already tools for; the win is having one source of truth, not the specific syntax.

## Workflow

### 1. Name the consumers and owners

List who consumes the boundary, who provides it, and who may change the contract. One owner for the artifact; consumers propose changes, they don't fork it.

### 2. Start from consumer jobs

Consumers state what they need to accomplish ("show order status with ETA", not "give me the orders table"). This keeps the contract shaped around use, not around the provider's storage model — the most common cause of bloated, leaky APIs.

### 3. Define the smallest useful contract

Endpoints/events, request/response shapes, required vs. optional, error formats, pagination, auth expectations, and examples for every shape. Examples are not decoration: they become mocks and test fixtures.

```yaml
# excerpt
/orders/{id}:
  get:
    responses:
      '200':
        content:
          application/json:
            schema: { $ref: '#/components/schemas/OrderStatus' }
            example: { id: "ord_123", status: "shipped", eta: "2026-12-15" }
```

Version the contract artifact itself (semver or dated versions) and keep it in a place both sides can depend on — a shared repo/package, not a chat attachment.

### 4. Generate, don't hand-copy

Consumer types/clients and provider stubs/scaffolding are generated from the contract in build/CI. Hand-maintained copies drift silently; generated ones fail loudly when the contract changes. Mock servers generated from examples let consumers build before the provider exists.

### 5. Verify the provider against the contract

Provider tests assert real responses conform to the schema (status codes, required fields, types, error shape) — ideally by validating actual handler output against the contract in CI. Consumer-side contract tests (consumer-driven, Pact-style) are the alternative when consumers are many and the provider must not break any of them.

Compile-time types alone are not verification: they prove the provider *intended* the shape, not that serialization, nullability, or error paths honor it at runtime.

### 6. Integrate on evidence

Integration is done when: consumer builds against generated types, provider passes contract validation, and both ran against the same contract version. "Works on my machine against my mock" is not evidence.

## Changing the contract

1. Propose the change in the contract first, with rationale — never change provider behavior and update the contract after.
2. Classify: **additive** (new optional field/endpoint — usually safe), **breaking** (remove/rename/retype, tighten validation, change semantics — needs version bump and migration window).
3. Regenerate both sides; let build failures enumerate the impact instead of guessing.
4. For breaking changes: run old and new versions in parallel, migrate consumers, then retire the old — with dates, not intentions.

Semantics changes are breaking even when the schema isn't: redefining what `status: "pending"` means breaks consumers no validator will catch. Call these out explicitly in the changelog.

## Anti-patterns

- **Provider guesswork:** backend invents shapes, frontend discovers them at integration.
- **Two sources of truth:** contract plus hand-edited types, DTOs, or docs that disagree.
- **Contract as afterthought:** written to describe whatever got built, blessing accidents as design.
- **Private field changes:** provider renames a field "nobody uses" without checking consumers.
- **Mock/production divergence:** mocks hand-written from memory instead of generated from the contract.

## Completion checklist

- [ ] One contract artifact, versioned, owned, discoverable by both sides.
- [ ] Consumer types generated; provider output validated against the contract in CI.
- [ ] Errors, pagination, and auth specified — not just happy paths.
- [ ] Examples present and used for mocks/fixtures.
- [ ] Change protocol (additive vs. breaking) written down where contributors will see it.

## Deep-dive references

- `references/contract-mechanics.md`
