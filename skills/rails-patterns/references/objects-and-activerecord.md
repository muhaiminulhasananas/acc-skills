# Where logic lives: controllers, services, forms, queries, models

## The directory contract

Rails' productivity comes from predictable homes: `app/controllers`
(HTTP), `app/models` (persistence + domain rules that are always true),
`app/services` (multi-step operations), `app/forms` (input that spans
models or isn't a model), `app/queries` (complex reads), `app/jobs`
(async work), `app/components` (ViewComponents), `app/javascript`
(Stimulus controllers). New folders are fine when the team agrees what
belongs there; logic with no agreed home ends up in controllers.

## Skinny controllers

A controller action does four things: authenticate/authorise, gather
params, call one operation, render/redirect. Business rules, calculations,
and multi-model writes do not belong here — they cannot be reused from a
job, console, or API without duplicating HTTP plumbing.

```ruby
# Bad: pricing, persistence, mail, and audit tangled into the action
class InvoicesController < ApplicationController
  def create
    @invoice = Invoice.new(invoice_params)
    @invoice.total = @invoice.line_items.sum { |i| i.qty * i.price }
    if @invoice.save
      InvoiceMailer.created(@invoice).deliver_later
      redirect_to @invoice
    else
      render :new, status: :unprocessable_entity
    end
  end
end

# Good: orchestrate only
class InvoicesController < ApplicationController
  def create
    result = Invoices::Create.call(params: invoice_params, user: current_user)
    if result.success?
      redirect_to result.invoice, notice: "Invoice created."
    else
      @invoice = result.invoice
      render :new, status: :unprocessable_entity
    end
  end
end
```

## Service objects

One operation, one class, a result object instead of exceptions for
expected failures:

```ruby
# app/services/invoices/create.rb
module Invoices
  class Create
    Result = Struct.new(:invoice, :errors) do
      def success? = errors.empty?
    end

    def self.call(params:, user:) = new(params:, user:).call

    def initialize(params:, user:)
      @params, @user = params, user
    end

    def call
      invoice = @user.invoices.build(@params)
      invoice.total = invoice.line_items.sum { |i| i.quantity * i.unit_price }
      return Result.new(invoice, invoice.errors) unless invoice.save

      InvoiceMailer.created(invoice).deliver_later
      Result.new(invoice, [])
    end
  end
end
```

Conventions that keep services honest: keyword arguments, no HTTP objects
(`params` as a plain hash/attributes, never `request`), transaction
boundaries explicit (`Invoice.transaction do … end` when several writes
must be atomic), side effects (mail, webhooks) after commit
(`after_commit` or enqueue post-transaction) so a rollback doesn't send
mail about a record that doesn't exist. Don't create a service for a
single `model.save` — indirection must pay for itself.

## Form objects

Use when one form writes several models, or validates input that isn't a
model (signup creating User + Account + Membership, search filters,
password change with current-password check):

```ruby
# app/forms/signup_form.rb
class SignupForm
  include ActiveModel::Model
  include ActiveModel::Attributes

  attribute :email, :string
  attribute :password, :string
  attribute :account_name, :string

  validates :email, :password, :account_name, presence: true

  def save
    return false unless valid?

    ActiveRecord::Base.transaction do
      account = Account.create!(name: account_name)
      account.users.create!(email:, password:, role: :owner)
    end
    true
  rescue ActiveRecord::RecordInvalid => e
    errors.merge!(e.record.errors)
    false
  end
end
```

This replaces `accepts_nested_attributes_for` for complex forms, which
hides validation order, makes partial updates painful, and couples the
form to model internals.

## Query objects

Extract reads that are reused, tested, or gnarly; keep scopes for simple
composable filters on the model:

```ruby
# app/queries/invoices/overdue.rb
module Invoices
  class Overdue
    def self.call(scope: Invoice.all, as_of: Time.current)
      new(scope:, as_of:).call
    end

    def initialize(scope:, as_of:)
      @scope, @as_of = scope, as_of
    end

    def call
      @scope.where(status: :sent)
            .where(due_on: ...@as_of.to_date)
            .where.not(id: paid_invoice_ids)
            .includes(:customer)
            .order(:due_on)
    end

    private

    def paid_invoice_ids
      Payment.where("amount >= invoices.total") # shape only; real code joins
    end
  end
end
```

Accepting a `scope:` keeps authorisation composable:
`Invoices::Overdue.call(scope: current_user.invoices)` can never leak
another tenant's rows.

## ActiveRecord discipline

- **N+1 prevention**: eager-load associations the view touches
  (`Post.includes(:author, :tags)`); use `strict_loading` in development
  to raise on lazy loads; check with Bullet or query-count assertions in
  tests. `preload` vs `eager_load` (LEFT JOIN) matters when filtering on
  the association.
- **Counter cache** for counts rendered in lists:
  `belongs_to :post, counter_cache: true` + `comments_count` column —
  replaces a COUNT per row. Backfill and add a reset task; counters drift
  after bulk SQL.
- **Callbacks**: acceptable for pure data normalisation on the record
  itself (`before_validation :normalize_email` — strip/downcase).
  Unacceptable for side effects: `after_create :send_welcome_email` fires
  in seeds, imports, and tests, cannot be opted out of cleanly, and hides
  ordering. Put side effects in the service that caused them.
- **Concerns**: only for genuinely cross-cutting behaviour shared by
  unrelated models (`SoftDeletable` with `soft_delete!`/`restore!` used by
  many models). A concern included by exactly one model is that model's
  logic in disguise — move it back.
- **Default scopes** on critical models are a trap: they silently apply to
  deletes, counts, and admin queries; `unscoped` archaeology follows.
  Prefer explicit scopes (`Model.active`) at call sites.
- **Validations vs constraints**: validations are UX; database constraints
  (NOT NULL, unique index, foreign keys, check constraints) are truth.
  Uniqueness validation without a unique index races.
- **Fat models** (30+ public methods, several unrelated responsibilities)
  split into services/queries/value objects; **god controllers** split the
  same way. Models named after database artefacts (`InvoiceRow`) instead
  of domain concepts signal the same smell.
- Money as integer minor units or `money-rails`; never float. Time zones:
  store UTC, `Time.current`/`Time.zone` in app code, never `Time.now`.
