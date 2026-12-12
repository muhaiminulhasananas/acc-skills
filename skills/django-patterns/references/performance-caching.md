# Performance and caching depth

## N+1: recognise and fix
```python
# Bad: one query for products + one per product for category + tags
for p in Product.objects.all():
    print(p.category.name, [t.name for t in p.tags.all()])

# Good: join FK, prefetch M2M — three queries total
products = (Product.objects.select_related("category")
            .prefetch_related("tags"))
for p in products:
    print(p.category.name, [t.name for t in p.tags.all()])

# Counts without per-object queries
categories = Category.objects.annotate(
    product_count=models.Count("products"))
```
Nested prefetch with filtering:
`Prefetch("items", queryset=OrderItem.objects.select_related("product"))`.
Detect with Django Debug Toolbar locally, `connection.queries` or
`assertNumQueries` in tests, and query logging in staging. Serializers
are N+1 factories: every `SerializerMethodField` touching relations needs
the queryset to have prefetched them.

## Indexing and bulk operations
- Index: foreign keys (automatic), fields in `filter/order_by` on large
  tables, composite indexes in query order (`(is_active, category)`),
  partial indexes for hot subsets (`condition=Q(is_active=True)`).
  Verify with `EXPLAIN ANALYZE`; unused indexes tax every write.
- Bulk: `bulk_create(objs, batch_size=1000)`, `bulk_update(objs, fields)`,
  `queryset.update(...)`, `queryset.delete()`. They skip `save()`,
  signals, and `auto_now` — set timestamps explicitly where needed.
  `bulk_create` returns objects without PKs on some backends/versions —
  check before relying on ids.
- Large scans: `.iterator(chunk_size=2000)`, `.values_list(..., flat=True)`
  for id lists, database-side aggregation over Python loops.

## Caching patterns
```python
# View-level (anonymous pages only)
@method_decorator(cache_page(60 * 15), name="dispatch")
class LandingView(TemplateView): ...

# Low-level with invalidation
def get_featured_products():
    products = cache.get("featured-products")
    if products is None:
        products = list(Product.objects.active()
                        .order_by("-sales")[:12])
        cache.set("featured-products", products, timeout=600)
    return products

def get_popular_categories():
    return cache.get_or_set(
        "popular-categories",
        lambda: list(Category.objects.annotate(
            n=models.Count("products")).order_by("-n")[:10]),
        timeout=3600)
```
Template fragments: `{% cache 900 sidebar user.pk %}...{% endcache %}` —
include every varying dimension in the key. Invalidate on write (signal
or service) for data that must be fresh; TTL-only for data that may lag.
Cache stampede: many workers recomputing one hot key simultaneously —
use `get_or_set` with lock where available, jittered TTLs, or
stale-while-revalidate patterns for expensive keys.

## Decision table: optimisation order
| Symptom | First check | Typical fix |
|---|---|---|
| List page slow, queries scale with rows | query count | select/prefetch_related, annotate |
| Single query slow | EXPLAIN | index, rewrite filter, avoid function on column |
| Same expensive read repeated | cache hit rate | low-level cache + invalidation |
| Write path slow | signals/save() side effects | move to queue, bulk operations |
| Memory blow-up on export | queryset materialisation | iterator(), values(), streaming response |
| Connection exhaustion | pool/worker count | PgBouncer, CONN_MAX_AGE tuning |

## Extra production checks
- `python manage.py check --deploy` clean; migrations reviewed for
  locking behaviour on large tables (add column nullable → backfill →
  constrain, in separate deploys).
- Static/media via CDN/object storage; `collectstatic` in build, not at
  runtime. Health endpoint that does not touch the DB for liveness,
  readiness that does.
- Celery/queue for email, exports, webhooks; idempotent tasks with
  retries and dead-letter visibility. (See django-celery patterns.)
