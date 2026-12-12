# Jobs, components, Hotwire, Rails 8 Solid stack, verification

## Background jobs

```ruby
class AccountingExportJob < ApplicationJob
  queue_as :exports
  retry_on Net::OpenTimeout, wait: :polynomially_longer, attempts: 5
  discard_on ActiveRecord::RecordNotFound

  def perform(invoice_id)          # ids, not records: arguments serialise
    invoice = Invoice.find(invoice_id)
    AccountingExporter.new(invoice).export
  end
end

AccountingExportJob.perform_later(invoice.id)
```

Rules: jobs are idempotent (at-least-once delivery means perform may run
twice — guard with state checks or unique keys); pass ids and re-fetch
(records change between enqueue and run); retry transient failures with
backoff, discard permanent ones, and alert on dead jobs rather than
letting them vanish; keep jobs thin — the work lives in a service the job
calls, so console/console-run and tests don't need the queue. Long work
gets its own queue so exports don't starve password-reset mail.

## ViewComponent over partial soup

Partials with implicit locals rot; components make inputs explicit and
testable in isolation:

```ruby
# app/components/invoice_status_badge_component.rb
class InvoiceStatusBadgeComponent < ViewComponent::Base
  def initialize(invoice:)
    @invoice = invoice
  end

  def call
    tag.span(@invoice.status.humanize, class: "badge #{status_class}")
  end

  private

  def status_class
    { "paid" => "badge-green", "overdue" => "badge-red" }
      .fetch(@invoice.status, "badge-gray")
  end
end
# render InvoiceStatusBadgeComponent.new(invoice: @invoice)
```

Use components for repeated, stateful, or variant-heavy UI; a plain
partial is still right for a one-off template fragment. Slots
(`renders_one`, `renders_many`) handle composition (card header/body)
without yield archaeology.

## Hotwire: Turbo and Stimulus before an SPA

- **Turbo Drive** gives SPA-like navigation for free; mind
  `data-turbo-track="reload"` on assets and forms that must do full loads.
- **Turbo Frames** scope partial updates (inline edit forms, lazy-loaded
  panels via `src`); frame ids must match between page and response or
  Turbo silently discards the update.
- **Turbo Streams** push DOM changes over Action Cable or as form
  responses (`turbo_stream.replace`, `append`, `remove`) — the response to
  a successful create can append the row and reset the form in one round
  trip. Broadcast from models only via `after_commit` callbacks or
  explicit service calls, never mid-transaction.
- **Stimulus** controllers are small, single-purpose JS attached via
  `data-controller`; values/targets/actions declared in markup. Reach for
  a JS framework only when the UI is genuinely app-like (offline, complex
  client state) — most CRUD-plus-realtime products are faster to build
  and maintain server-rendered.
- Progressive enhancement: forms work without JS where feasible; Turbo
  enhances rather than gates.

## Rails 8 Solid stack

Rails 8 defaults reduce external dependencies for small/medium apps:

| Piece | Replaces | Notes |
|---|---|---|
| Solid Queue | Sidekiq/Resque + Redis | DB-backed jobs; `bin/jobs`; recurring tasks in `config/recurring.yml` |
| Solid Cache | Redis/Memcached cache | DB-backed, size-capped; fine until cache traffic dominates the DB |
| Solid Cable | Redis Action Cable | DB-backed pub/sub for Turbo Streams |
| Kamal | Capistrano/Heroku-style deploys | Docker-based, zero-downtime, accessories for DB |
| Propshaft | Sprockets | Simpler asset pipeline; importmap or jsbundling for JS |
| Built-in auth generator | Devise (for simple needs) | `bin/rails generate authentication`; extend deliberately |

Adopt piecemeal: Solid Queue on the primary database is the usual first
win; keep Redis when cache/cable load or latency demands it. Database-
backed everything means the DB is now on the critical path for jobs and
cache — size connections (`pool` in database.yml) for web + job processes
together.

## Testing shape

- Request/system specs for user-visible flows; model specs for validations
  and scopes; service specs for operations (success, expected failure,
  side effects enqueued); component specs rendering in isolation.
- Assert enqueued jobs/mail (`assert_enqueued_with`) rather than performing
  them inline everywhere; one integration test proves the wiring.
- Query-count or `strict_loading` checks on list pages to keep N+1s out.
- Factories minimal and explicit; traits for variants. Fixtures are fine
  too — consistency beats dogma.

## Anti-pattern quick table

| Smell | Fix |
|---|---|
| God controller (auth+pricing+mail+audit in action) | Service object; controller orchestrates |
| Fat model, 30+ methods, mixed concerns | Extract services/queries/value objects |
| Callback chains triggering mail/webhooks | Explicit calls from services, after commit |
| Nested attributes for complex forms | Form object |
| `default_scope` hiding rows everywhere | Named scopes at call sites |
| Concern used by one model | Logic back on the model |
| SPA by reflex for CRUD | Hotwire first; framework when earned |
| Job receiving whole records | Pass ids, re-fetch, idempotent perform |
| `Time.now`, float money | `Time.current`, integer minor units |

## Worked example: adding "mark invoice paid"

Controller: authorise, call `Invoices::MarkPaid.call(invoice:, user:)`,
redirect with notice or re-render with errors. Service: guard state
(only `sent`/`overdue` can be paid — else result failure, no exception),
transaction updates status + `paid_at`, enqueues receipt mail after
commit, returns result. View: Turbo Stream replaces the badge component
and removes the pay button. Job: none needed beyond mailer. Tests:
service spec (happy, already-paid, wrong-tenant scope), request spec
(redirect + stream), component spec for the paid badge.

## Verification gate

`bin/rails test` (or rspec) green including system tests for touched
flows; `bin/rubocop` clean on the diff; list pages checked for N+1
(logs/Bullet/strict_loading); jobs idempotent under double-perform;
migrations reversible or explicitly irreversible with reason; no new
callback side effects; authorisation scope present on every new query
path (tenant/user scoping test included).
