---
name: rails-patterns
description: Ruby on Rails (7.1+/8.x) architecture patterns — skinny controllers, service/form/query objects, idiomatic ActiveRecord without callback chains, background jobs, ViewComponent, Hotwire, and the Rails 8 Solid stack. Use when building or reviewing Rails controllers, models, services, jobs, or views.
---

# Rails Patterns

Rails gives you a directory contract and strong conventions; productivity
comes from putting logic where the convention expects it, and adding
plain Ruby objects (services, forms, queries) exactly where controllers
and models start to bloat — not as a parallel framework.

## Where logic lives

- **Controllers** orchestrate: authenticate, authorize, permit params,
  call one thing, render/redirect. Business rules in a controller are
  untestable and unreusable.
- **Models** own persistence, validations, associations, and small
  domain queries. A model with dozens of unrelated methods is several
  objects wearing a trench coat.
- **Service objects** (`app/services/...`) for multi-step operations with
  side effects: one public entry point, explicit result (success/failure
  with errors), dependencies passed in. Not every method needs one — a
  service wrapping a single `update` is ceremony.
- **Form objects** when a form spans models or has its own validation
  lifecycle (signup, checkout); avoids nested-attributes contortions.
- **Query objects** for complex, reused read queries (reporting, search);
  simple scopes stay on the model.
- **Concerns** only for genuinely cross-cutting behaviour shared by
  unrelated models. A concern included by exactly one model is that
  model's logic in hiding — put it back.

## ActiveRecord discipline

- Eager-load associations used in views (`includes`), select only needed
  columns on wide tables, counter caches for counts rendered in lists.
  Bullet or query logs in development; N+1 in production is a choice.
- Callbacks for pure data normalization only (strip whitespace, set a
  token). Side effects (email, payments, external calls) hidden in
  callbacks fire in tests, seeds, and consoles where nobody expects
  them — move them to services/jobs where they're explicit and opt-out-able.
- No `default_scope` on important models: it leaks into every query,
  association, and delete in ways that surprise. Use explicit scopes.
- Validations for user-facing correctness; database constraints (NOT
  NULL, unique indexes, foreign keys, check constraints) for integrity
  that must hold under races. Both, deliberately.
- Transactions around multi-write operations; idempotency keys where
  retries can double-apply (payments, imports).

## Jobs, views, Hotwire

- Background jobs: small, idempotent, arguments as IDs not objects,
  retries with backoff, dead-job visibility. Anything slow or external
  (email, webhooks, reports) leaves the request cycle.
- ViewComponent for reusable, testable UI pieces with logic; partials
  for simple markup reuse. Helpers for formatting, not domain logic.
- Hotwire (Turbo + Stimulus) first for interactivity; reach for a JS
  framework when the interaction model genuinely demands it, not by
  default. Rails 8's Solid stack (Solid Queue/Cache/Cable) removes
  Redis-shaped dependencies for many apps — evaluate before adding infra.

## Example shape

```ruby
# Controller: orchestrate only
def create
  result = Invoices::Create.call(account: current_account, params: invoice_params)
  result.success? ? redirect_to(result.invoice) : render(:new, status: :unprocessable_entity)
end
```

The service owns line-item building, totals, tax, persistence in a
transaction, and enqueueing the PDF job after commit — testable without
HTTP, reusable from console/jobs/API.

## Pitfalls

- God controllers, fat models, callback chains, logic in views/helpers.
- Nested attributes for complex multi-model forms.
- Reaching for gems/frameworks before checking what Rails 8 ships.
- Service-object-everything: abstraction without a second caller or a
  complexity reason.

## Verification gate

- [ ] Controllers thin; side effects explicit in services/jobs.
- [ ] Queries eager-loaded/paginated; constraints back validations.
- [ ] Jobs idempotent; Hotwire/components used before heavier machinery.
- [ ] Tests at the level of the object changed (service specs, request
      specs for HTTP contract, system specs for critical flows).

## Reference files

Load the reference that matches the sub-task; the main skill above is the map, these carry the depth.

- `references/jobs-views-hotwire-solid.md`
- `references/objects-and-activerecord.md`
