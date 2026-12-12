# Extra depth: transactions, tenancy, migrations, admin

## Transaction boundaries and concurrency
`transaction.atomic` in services around multi-write operations;
`select_for_update()` for read-modify-write races (stock decrement,
balance updates) inside atomic blocks, with consistent lock ordering to
avoid deadlocks. Optimistic locking via version field where contention is
low and conflicts can be retried/reported. `F()` expressions for atomic
counter updates instead of read-add-save. Database constraints as the
final invariant (unique, check, exclusion) — application checks race,
constraints do not; handle `IntegrityError` as a domain outcome (409),
not a 500. Long transactions holding locks across external calls are an
outage pattern: call out first or use outbox, commit fast.

## Multi-tenancy and scoping
Tenant/user scoping at the queryset layer by default: base manager or
`get_queryset` filtering, never relying on object-permission checks alone
(list endpoints leak existence). Cross-tenant access tests in the suite
for every resource type. Schema-per-tenant vs shared-schema with tenant
FK is an early, expensive-to-reverse decision: shared is simpler and
usually sufficient; schema isolation suits strict compliance/enterprise
needs. Background tasks carry tenant context explicitly — thread-local
tenant state leaks between tasks on reused workers.

## Migrations safely
Additive first: add nullable column → deploy code writing it → backfill
in batches → add constraint/not-null → remove old column in a later
deploy. Separate schema and data migrations; data migrations idempotent
and batched (`iterator`, bulk update) for large tables. Never edit a
deployed migration; squash only with care for deployed history.
`makemigrations --check` in CI catches missing migrations. Index creation
on large tables: `AddIndexConcurrently` (Postgres) outside transactions.
Review generated SQL (`sqlmigrate`) for locking operations before release.

## Admin and internal tools
Admin is a production surface: register with `list_display`, search,
filters, readonly audit fields; restrict by staff permissions per model;
custom actions bulk-safe and logged. Admin `save_model` overrides are
hidden business logic — call the same services the API uses. Sensitive
fields masked/readonly; export actions permission-gated. Django admin
performance: `list_select_related` to avoid N+1 in changelists.

## API evolution
Additive changes freely (new optional fields); removals/renames/type
changes via versioning (URL or header) with deprecation windows and
client communication. Serializer field additions are safe; tightening
validation on existing fields breaks clients silently — treat as breaking.
Pagination shape, error shape, and ordering defaults are contract once
clients depend on them. Contract tests/snapshots of OpenAPI schema in CI
catch accidental breaks.

## Worked example: stock decrement without oversell
```python
@transaction.atomic
def reserve_stock(product_id: int, quantity: int) -> None:
    updated = (Product.objects
               .filter(pk=product_id, stock__gte=quantity)
               .update(stock=models.F("stock") - quantity))
    if updated == 0:
        raise InsufficientStock(product_id)
```
Single conditional UPDATE: atomic, no lock ordering issues, no oversell
race. Prefer this shape over select-then-save wherever the invariant is
expressible in the WHERE clause.
