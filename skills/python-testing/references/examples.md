# Python testing examples (original code)

## Basics and exceptions
```python
import pytest

def test_cart_total():
    cart = Cart(items=[Item(price_cents=500), Item(price_cents=250)])
    assert cart.total_cents == 750
    assert len(cart) == 2
    assert cart.items[0] in cart

def test_invalid_quantity_rejected():
    with pytest.raises(ValueError, match="quantity must be positive"):
        Cart().add(Item(price_cents=100), quantity=0)

def test_exception_attributes():
    with pytest.raises(PaymentError) as excinfo:
        charge(amount_cents=-1)
    assert excinfo.value.code == "invalid_amount"
```

## Fixtures: yield, scopes, params, autouse, conftest
```python
@pytest.fixture
def db_connection():
    conn = connect_test_db()
    yield conn
    conn.rollback()
    conn.close()

@pytest.fixture(scope="session")
def app():
    return create_app(testing=True)

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture(params=["sqlite", "postgres"], ids=["sqlite", "pg"])
def database(request):
    db = make_database(request.param)
    yield db
    db.drop_all()

@pytest.fixture(autouse=True)
def block_network(monkeypatch):
    def guard(*a, **k):
        raise RuntimeError("network disabled in tests")
    monkeypatch.setattr("socket.socket.connect", guard)
```
Flask conftest shape: session-scoped `app`, function-scoped `client` and
`runner`, DB reset fixture per test. Autouse network guard turns accidental
external calls into loud failures.

## Parametrization
```python
@pytest.mark.parametrize("raw,expected", [
    ("  Ada  ", "ada"),
    ("ADA", "ada"),
    pytest.param("", "", id="empty"),
    pytest.param(None, "", id="none"),
])
def test_normalise_username(raw, expected):
    assert normalise_username(raw) == expected

@pytest.mark.parametrize("role", ["admin", "member"])
@pytest.mark.parametrize("action", ["read", "write"])
def test_permissions(role, action):
    assert can(role, action) == EXPECTED[(role, action)]
```

## Mocking
```python
from unittest.mock import patch, MagicMock, PropertyMock, mock_open

@patch("app.service.requests.post", autospec=True)
def test_notify_posts_payload(mock_post):
    mock_post.return_value.status_code = 200
    notify("https://hooks.example.com", {"event": "paid"})
    mock_post.assert_called_once()
    assert mock_post.call_args.kwargs["json"] == {"event": "paid"}

@patch("app.service.requests.post", autospec=True)
def test_notify_failure_raises(mock_post):
    mock_post.side_effect = ConnectionError("down")
    with pytest.raises(NotifyError):
        notify("https://hooks.example.com", {})

def test_context_manager_mock():
    with patch("app.service.open", mock_open(read_data="cfg")) as m:
        assert load_config() == "cfg"
        m.assert_called_once()

def test_property_mock():
    account = MagicMock()
    type(account).balance = PropertyMock(return_value=100)
    assert account.balance == 100
```

## Async
```python
import pytest
from unittest.mock import AsyncMock

@pytest.mark.asyncio
async def test_fetch_user():
    client = AsyncMock()
    client.get.return_value = {"id": 1, "name": "Ada"}
    service = UserService(client)
    user = await service.fetch_user(1)
    assert user.name == "Ada"
    client.get.assert_awaited_once()

@pytest.fixture
async def async_client(app):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport,
                           base_url="http://test") as client:
        yield client
```

## Files and side effects with tmp_path
```python
def test_export_writes_csv(tmp_path):
    out = tmp_path / "export.csv"
    export_users(out, [User("ada"), User("grace")])
    lines = out.read_text().splitlines()
    assert lines[0] == "username"
    assert lines[1:] == ["ada", "grace"]
```
`tmp_path` (pathlib) replaces legacy `tmpdir`; per-test isolation, automatic
cleanup, no project-tree pollution.

## API, database, class patterns
```python
def test_create_user_endpoint(client):
    resp = client.post("/users", json={"username": "ada"})
    assert resp.status_code == 201
    assert resp.get_json()["username"] == "ada"

def test_repository_round_trip(db_session):
    repo = UserRepository(db_session)
    repo.add(User(username="ada"))
    db_session.commit()
    assert repo.by_username("ada") is not None

class TestCartDiscount:
    def test_no_discount_under_threshold(self):
        assert Cart(total_cents=500).discount_cents == 0
    def test_discount_over_threshold(self):
        assert Cart(total_cents=5000).discount_cents == 500
```
