# Django code patterns (original examples)

## Split settings
```python
# config/settings/base.py
import os
SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]
INSTALLED_APPS = ["django.contrib.admin", "django.contrib.auth",
                  "rest_framework", "apps.orders", "apps.users"]
DATABASES = {"default": {"ENGINE": "django.db.backends.postgresql",
                         "NAME": os.environ.get("DB_NAME", "app"),
                         "HOST": os.environ.get("DB_HOST", "localhost")}}
LOGGING = {"version": 1, "disable_existing_loggers": False,
           "handlers": {"console": {"class": "logging.StreamHandler"}},
           "root": {"handlers": ["console"], "level": "INFO"}}

# config/settings/development.py
from .base import *  # noqa
DEBUG = True
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]

# config/settings/production.py
from .base import *  # noqa
DEBUG = False
ALLOWED_HOSTS = os.environ["ALLOWED_HOSTS"].split(",")
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000
```

## Model, QuerySet, manager
```python
class ProductQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_active=True)
    def in_stock(self):
        return self.filter(stock__gt=0)
    def with_category(self):
        return self.select_related("category")

class Product(models.Model):
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    price_cents = models.PositiveIntegerField()
    stock = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    category = models.ForeignKey("Category", on_delete=models.PROTECT,
                                 related_name="products")
    tags = models.ManyToManyField("Tag", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = ProductQuerySet.as_manager()

    class Meta:
        indexes = [models.Index(fields=["is_active", "category"])]
        constraints = [models.CheckConstraint(
            condition=models.Q(price_cents__gt=0), name="price_positive")]

    def __str__(self): return self.name

# usage: Product.objects.active().in_stock().with_category()
```

## Serializer and ViewSet with custom action
```python
class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name",
                                          read_only=True)
    margin_band = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = ["id", "name", "slug", "price_cents",
                  "category_name", "margin_band"]
        read_only_fields = ["id", "slug"]

    def get_margin_band(self, obj):
        return "high" if obj.price_cents > 10000 else "standard"

    def validate_price_cents(self, value):
        if value <= 0:
            raise serializers.ValidationError("must be positive")
        return value

class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (Order.objects.filter(user=self.request.user)
                .select_related("user").prefetch_related("items"))

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        order = self.get_object()
        services.cancel_order(order)      # domain rules in service
        return Response(OrderSerializer(order).data)
```

## Service layer with transaction
```python
# apps/orders/services.py
@transaction.atomic
def create_order(user, cart) -> Order:
    items = list(cart.items.select_related("product"))
    if not items:
        raise EmptyCartError()
    order = Order.objects.create(user=user, status="pending")
    OrderItem.objects.bulk_create([
        OrderItem(order=order, product=i.product,
                  quantity=i.quantity,
                  unit_price_cents=i.product.price_cents)
        for i in items])
    cart.items.all().delete()
    transaction.on_commit(lambda: enqueue_confirmation(order.pk))
    return order
```
`on_commit` for emails/tasks: never send for a transaction that rolls back.
Function-based API views (`@api_view`, `@permission_classes`) suit one-off
endpoints; ViewSets suit resource collections — do not mix styles randomly.

## Signals (used deliberately)
```python
# apps/users/signals.py
@receiver(post_save, sender=get_user_model(), dispatch_uid="make_profile")
def create_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.get_or_create(user=instance)

# apps/users/apps.py
class UsersConfig(AppConfig):
    name = "apps.users"
    def ready(self):
        from . import signals  # noqa
```
`get_or_create` keeps the receiver idempotent; `dispatch_uid` prevents
double registration on reload.

## Middleware
```python
class ActiveUserMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            cache_key = f"last-seen:{request.user.pk}"
            if not cache.get(cache_key):        # throttle DB writes
                request.user.profile.last_seen = timezone.now()
                request.user.profile.save(update_fields=["last_seen"])
                cache.set(cache_key, True, timeout=300)
        return self.get_response(request)
```
