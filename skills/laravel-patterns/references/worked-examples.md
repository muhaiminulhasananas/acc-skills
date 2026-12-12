# Worked Examples and Decision Tables (Laravel)

Pattern detail: `references/patterns-in-detail.md`.

## Decision tables

Service vs action vs model method:

| Shape | Home |
|---|---|
| Multi-model use case with transaction | Service or action class |
| Single named operation, reusable | Action (`CreateOrder`) |
| State transition on one model | Model method + policy check at edge |
| Complex read/filter composition | Query object |
| Formatting for API | Resource |

Eager-load or not: load relations the response actually serialises
(`with`, `withCount`, `whenLoaded` in resources); loading everything
"just in case" trades N+1 for memory and stale-shape bugs.

## Worked example: create order end to end

Route `POST /orders` under `auth:sanctum`. `StoreOrderRequest` authorizes
via policy, validates customer/items; controller converts validated data to
a DTO and calls `CreateOrder->handle($dto)`. Action runs in
`DB::transaction`: creates order (status enum cast, `total_cents` integer),
creates items, reserves stock with `lockForUpdate` on product rows in ID
order (deadlock discipline). After commit: `OrderCreated` event + queued
confirmation mail on the `mail` queue. Response: `OrderResource` with
items eager-loaded, 201. Tests: feature test for 201/403/422 matrix, unit
test for total calculation with `Money` value object, job fake asserting
mail queued after commit, query-count assertion on the index endpoint.

## Worked example: nested conversation messages

Scoped bindings make `/conversations/{conversation}/messages/{message}`
404 when the message belongs to another conversation — no manual checks to
forget. Explicit `Route::model('conversation', AiConversation::class)`
keeps the parameter name stable while the model class differs. Policy still
checks the user participates in the conversation; routing scope is not a
substitute for authorization.

## Edge cases

- **Octane/long-running workers:** no request state in singletons/statics;
  reset per request where needed.
- **Soft-delete uniqueness:** unique indexes must account for trashed rows
  (partial indexes or restore-aware validation).
- **Mass assignment:** `$fillable` allowlists; DTOs at boundaries reduce
  reliance on it.
- **N+1 in resources:** `whenLoaded` + `preventLazyLoading` in dev.

## Verification gate

- [ ] Controllers thin; transactions in services/actions; afterCommit jobs.
- [ ] Scoped bindings + policies; Form Request validation; DTO boundary.
- [ ] Eager loading deliberate; query counts asserted on hot endpoints.
- [ ] Migrations reversible, FK behaviour explicit, indexes present.
- [ ] Resources allowlist output; pagination envelope consistent.
- [ ] Config via `config()`, env only in config files; queues split.
