# Setup, configuration, and coverage detail

## pytest configuration
```ini
# pytest.ini
[pytest]
DJANGO_SETTINGS_MODULE = config.settings.test
python_files = tests.py test_*.py *_tests.py
addopts = --strict-markers --reuse-db
markers =
    slow: long-running tests
    integration: cross-layer flow tests
```
Or the `[tool.pytest.ini_options]` table in `pyproject.toml`. Register
every marker; `--strict-markers` turns typos into errors instead of
silently unmarked tests.

## Test settings
```python
# config/settings/test.py
from .base import *  # noqa

class DisableMigrations:
    def __contains__(self, item): return True
    def __getitem__(self, item): return None

MIGRATION_MODULES = DisableMigrations()   # inner-loop speed only
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True
CACHES = {"default": {"BACKEND":
    "django.core.cache.backends.locmem.LocMemCache"}}
```
CI must also run with migrations enabled (separate job or flag) — disabled
migrations cannot catch a broken migration, a missing `makemigrations`, or
data-migration errors. Likewise test on the production database engine in
CI even if local runs use SQLite: JSON fields, constraints, and locking
behave differently.

## conftest fixtures
```python
# tests/conftest.py
import pytest
from rest_framework.test import APIClient
from tests.factories import UserFactory, ProductFactory

@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def user(db):
    return UserFactory()

@pytest.fixture
def other_user(db):
    return UserFactory()

@pytest.fixture
def product(db, user):
    return ProductFactory(owner=user)
```

## Coverage configuration and commands
```ini
# .coveragerc
[run]
source = apps
omit = */migrations/*, */tests/*, manage.py, config/*
branch = True
[report]
show_missing = True
fail_under = 80
```
```bash
pytest --cov=apps --cov-report=term-missing
pytest --cov=apps --cov-report=html   # htmlcov/index.html
pytest -m "not slow"                  # inner loop
pytest --nomigrations --reuse-db      # fastest local cycle
pytest -x -q                          # stop at first failure
pytest --lf                           # last failed only
```

## Decision table: where does this test belong?
| Behaviour | Test type |
|---|---|
| Validation rule, computed property | Model/serializer unit test |
| QuerySet filtering/aggregation | Model test with factories |
| Permission matrix on endpoint | API test, force_authenticate per role |
| Real token/session issuance | Integration test, real login |
| Payment/email/SMS effects | Mock/fake + failure path |
| Multi-step user journey | Integration, marked slow |
| Migration correctness | CI job with migrations on, empty DB |

## Speed and flakiness
Biggest wins: `--reuse-db`, `--nomigrations` locally, fast password
hasher, factories with `build()` where persistence is irrelevant,
`pytest-xdist` (`-n auto`) with per-worker databases. Flake sources:
shared cache state (clear in fixtures), time dependence (freeze with
`freezegun` or inject clock), ordering assumptions (assert sets/sorted),
async tasks (eager mode + propagate exceptions). A flaky test gets an
owner and a fix, not a retry decorator as permanent policy.
