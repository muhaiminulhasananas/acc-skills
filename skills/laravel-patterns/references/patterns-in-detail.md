# Laravel Patterns in Detail

## Layout and layering

Structure around boundaries: controllers → services/actions → models.
Controllers parse/authorize/respond; services orchestrate use cases;
single-purpose action classes (`CreateOrder->handle($dto)`) when a use case
deserves a name; models own persistence and domain state. Recommended
layout keeps `app/Http` (controllers, requests, resources), `app/Services`
or `app/Actions`, `app/Models`, `app/Policies`, `app/Jobs`, `app/Events`
predictable. Fat controllers and fat models are the two failure modes;
the service/action layer is where transactions and multi-model rules live.

## Routing and controllers

`Route::middleware('auth:sanctum')->group(...)` for authenticated APIs;
`Route::apiResource('projects', ProjectController::class)` for RESTful
resources. Scoped bindings: `Route::scopeBindings()->group(...)` with
`/accounts/{account}/projects/{project}` ensures the project belongs to the
account (404 otherwise — authorization by routing). Nested resources name
bindings explicitly (`conversations` prefix group: store/show conversation,
`/{conversation}/messages` store, `/{conversation}/messages/{message}` show,
route names `conversations.store`, `conversation-messages.show`, …) so URLs,
names, and binding parameters stay unambiguous. Explicit binding when a
parameter resolves to a different model class: `Route::model('conversation',
AiConversation::class)`; custom logic via `Route::bind()` or
`resolveRouteBinding()` on the model. Controllers return resources/JSON
envelopes, not models.

## Service container bindings

Bind interfaces to implementations in a provider
(`$this->app->bind(OrderRepository::class, EloquentOrderRepository::class)`)
so services depend on contracts and tests can substitute fakes. Constructor
injection over facades in domain code; facades fine at framework edges.
Singleton only for genuinely stateless/shared services; request-scoped
state in singletons leaks across requests under Octane/long-running workers.

## Eloquent model patterns

Configuration on the model: casts (`'status' => ProjectStatus::class` enum
cast), fillable/guarded discipline, relationships with explicit keys where
convention misleads (`belongsTo(User::class, 'owner_id')`). Custom casts and
value objects: `Attribute::make(get: fn (int $v) => Money::fromCents($v),
set: fn (Money $m) => $m->toCents())` keeps cents in the DB and `Money` in
code — money as float is a bug farm. Eager loading against N+1:
`Order::query()->with(['customer', 'items.product'])->latest()->paginate(25)`;
`withCount` for aggregates; lazy-loading prevention in development
(`Model::preventLazyLoading`) turns N+1s into loud errors. Query objects for
complex filters: immutable, clone-on-write builders
(`$query = clone $this->query; return new self($query->where(...))`) with
named methods (`ownedBy`, `active`) composing to `->get()`. Global scopes
(e.g. `active` = `whereNull('archived_at')` via `addGlobalScope`) plus
`SoftDeletes`: powerful and surprising — document them, provide
`withoutGlobalScope` escape hatches, test that admin/reporting queries see
what they should. Local scopes for reusable filters:
`Project::ownedBy($user->id)`, `Project::query()->active()->paginate(25)`.

## Transactions

Multi-step updates in `DB::transaction(function (): void { ... })`: order
status + items' `paid_at` move together or not at all. Keep transactions
short; no external HTTP calls inside (locks held across network waits);
dispatch jobs/events after commit (`afterCommit`) so workers never read
uncommitted rows. Deadlock-prone paths: consistent lock ordering,
`lockForUpdate` where read-modify-write races matter, retry on deadlock
where the framework supports it.

## Migrations

Naming: `YYYY_MM_DD_HHMMSS_create_users_table.php`, snake_case, verb-first
(`create_`, `add_…_to_`, `drop_…_from_`). Example shape: `Schema::create
('orders', ...)` with `id()`, `foreignId('customer_id')->constrained()
->cascadeOnDelete()`, `string('status', 32)->index()`,
`unsignedInteger('total_cents')`, `timestamps()`; `down()` drops cleanly
(`dropIfExists`). Foreign-key delete behaviour is a product decision
(cascade vs restrict vs null) — choose explicitly. Indexes for filtered/
ordered/joined columns; large-table changes planned for lock impact;
migrations immutable once deployed — fix forward with a new migration.

## Form Requests and validation

Validation + authorization in Form Requests: `authorize()` delegates to
policies (`$this->user()?->can('create', Order::class) ?? false`), `rules()`
declare shape, controller consumes `$request->validated()` only — never raw
input into models. Convert validated data to a DTO at the boundary
(`customerId: (int) $this->validated('customer_id')`, items array) so
services receive typed input. Custom rules/messages where domain language
matters; validation errors are API contract, test them.

## API Resources

Resources shape output explicitly (allowlist fields, nested resources for
relations) — returning models leaks columns added later. Collections with
pagination envelope: `data`, `page` (currentPage), `per_page`, `total`
from the paginator, consistent across endpoints. Conditional fields
(`when`, `whenLoaded`) avoid N+1-by-serialisation: only include relations
that were eager-loaded.

## Events, jobs, queues

Events for facts (`OrderPaid`), listeners for reactions; queued jobs for
slow/retryable work (mail, exports, webhooks) with explicit queue names by
latency class, retry/backoff policy, and idempotent handlers (jobs can run
twice). `afterCommit` dispatch from transactions. Failed-job handling is
operational surface: monitoring, alerting, replay procedure. Horizon or
equivalent visibility in production; one queue for everything starves
urgent work behind bulk.

## Caching

Cache expensive, read-heavy, staleness-tolerant data with explicit keys and
TTLs; tag-based invalidation where the store supports it; never cache
per-user data under shared keys. Cache stampede protection (locks/early
refresh) on hot keys. Config/route/view caching in production
(`config:cache` etc.) as part of deployment, cleared on release.

## Configuration and environments

`.env` per environment, read through `config/*.php` — application code calls
`config('...')`, never `env()` outside config files (env() breaks under
`config:cache`). Secrets only in env/secret manager; `.env.example`
documents names without values. Environment differences (debug, log level,
queue driver, mail driver) are config, not code branches scattered through
the app.
