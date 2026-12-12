# Django test examples (original code)

## Factories
```python
# tests/factories.py
import factory
from django.contrib.auth import get_user_model

class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = get_user_model()
    username = factory.Sequence(lambda n: f"user{n}")
    email = factory.LazyAttribute(lambda o: f"{o.username}@example.com")
    password = factory.PostGenerationMethodCall("set_password", "test-pass")

    class Params:
        admin = factory.Trait(is_staff=True, is_superuser=True)

class ProductFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = "shop.Product"
    name = factory.Faker("words", nb=3)
    price_cents = factory.Faker("random_int", min=100, max=10000)
    owner = factory.SubFactory(UserFactory)

    class Params:
        inactive = factory.Trait(is_active=False)
```

## Model tests
```python
import pytest
from tests.factories import ProductFactory

@pytest.mark.django_db
def test_product_creation_defaults():
    product = ProductFactory()
    assert product.is_active is True
    assert product.owner is not None

@pytest.mark.django_db
def test_product_with_tags(tag_factory):
    product = ProductFactory()
    product.tags.add(tag_factory(), tag_factory())
    assert product.tags.count() == 2

@pytest.mark.django_db
def test_multiple_products_and_active_queryset():
    ProductFactory.create_batch(3)
    ProductFactory(inactive=True)
    assert Product.objects.active().count() == 3

@pytest.mark.django_db
def test_full_clean_rejects_negative_price():
    product = ProductFactory.build(price_cents=-5)
    with pytest.raises(ValidationError):
        product.full_clean()
```

## View tests
```python
@pytest.mark.django_db
def test_login_required(client):
    response = client.get("/dashboard/")
    assert response.status_code == 302
    assert "/login/" in response.url

@pytest.mark.django_db
def test_owner_sees_product(client, user, product):
    client.force_login(user)
    response = client.get(f"/products/{product.pk}/")
    assert response.status_code == 200
    assert product.name in response.content.decode()
```

## Serializer and API tests
```python
@pytest.mark.django_db
def test_serializer_rejects_blank_name():
    serializer = ProductSerializer(data={"name": "", "price_cents": 100})
    assert not serializer.is_valid()
    assert "name" in serializer.errors

@pytest.mark.django_db
def test_serializer_save_creates_product(user):
    serializer = ProductSerializer(
        data={"name": "Widget", "price_cents": 1999})
    assert serializer.is_valid(), serializer.errors
    product = serializer.save(owner=user)
    product.refresh_from_db()
    assert product.owner == user

@pytest.mark.django_db
def test_api_other_user_cannot_delete(api_client, other_user, product):
    api_client.force_authenticate(other_user)
    response = api_client.delete(f"/api/products/{product.pk}/")
    assert response.status_code == 403
    assert Product.objects.filter(pk=product.pk).exists()
```

## Mocking external services and email
```python
@patch("apps.orders.services.stripe")
@pytest.mark.django_db
def test_checkout_charges_card(mock_stripe, api_client, user):
    mock_stripe.Charge.create.return_value = {"id": "ch_1"}
    api_client.force_authenticate(user)
    response = api_client.post("/api/checkout/", {"amount_cents": 5000})
    assert response.status_code == 200
    mock_stripe.Charge.create.assert_called_once()

@patch("apps.orders.services.stripe")
@pytest.mark.django_db
def test_checkout_gateway_failure_keeps_order_unpaid(
        mock_stripe, api_client, user):
    mock_stripe.Charge.create.side_effect = StripeError("declined")
    api_client.force_authenticate(user)
    response = api_client.post("/api/checkout/", {"amount_cents": 5000})
    assert response.status_code == 402
    assert not Order.objects.filter(status="paid").exists()

@pytest.mark.django_db
@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
def test_confirmation_email_sent(order):
    order.send_confirmation_email()
    assert len(mail.outbox) == 1
    assert mail.outbox[0].to == [order.user.email]
```

## Integration flow
```python
@pytest.mark.django_db
def test_register_verify_login_create(client, mailoutbox):
    client.post("/register/", {"username": "ada",
                               "email": "ada@example.com",
                               "password": "test-pass-123"})
    assert len(mailoutbox) == 1
    # follow verification link extracted from the email, then log in
    # and create a product; assert each step's observable effect
```
