# pytest configuration and commands

## pytest.ini
```ini
[pytest]
testpaths = tests
addopts = --strict-markers -ra
markers =
    slow: long-running tests
    integration: tests hitting real infrastructure
    unit: fast isolated tests
filterwarnings =
    error::DeprecationWarning
```

## pyproject.toml equivalent
```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "--strict-markers -ra"
markers = [
    "slow: long-running tests",
    "integration: tests hitting real infrastructure",
    "unit: fast isolated tests",
]
asyncio_mode = "auto"

[tool.coverage.run]
source = ["app"]
branch = true
omit = ["*/migrations/*", "tests/*"]

[tool.coverage.report]
show_missing = true
fail_under = 80
```

## Running tests
```bash
pytest                              # all
pytest tests/test_cart.py           # one file
pytest tests/test_cart.py::test_cart_total
pytest -v                           # verbose names
pytest --cov=app --cov-report=term-missing
pytest -m "not slow"                # fast loop
pytest -m integration               # integration only
pytest -x                           # stop at first failure
pytest --maxfail=3                  # stop after 3
pytest --lf                         # last failed
pytest -k "login and not slow"      # name expression
pytest --pdb                        # debugger on failure
pytest -n auto                      # parallel (pytest-xdist)
pytest --durations=10               # slowest tests
```

## Decision table
| Situation | Tool |
|---|---|
| Shared setup/teardown | fixture (yield for teardown) |
| Expensive immutable setup | module/session scope |
| Input matrix | parametrize |
| External HTTP/payment/email | patch + autospec, failure path too |
| Env var / attribute swap | monkeypatch |
| File output | tmp_path |
| Async code | pytest-asyncio + AsyncMock |
| Slow/integration separation | markers + -m selection |
| Known bug | xfail(strict=True) with issue reference |

## Flakiness and speed playbook
Order dependence → shared state; run `--randomly` (pytest-randomly) in CI
to expose it. Time dependence → freeze/inject clock (`freezegun`).
Network → autouse socket guard + fakes. Sleep-based async → await events
with timeouts. Slow suite → `--durations`, widen fixture scopes carefully,
xdist parallel, move integration tests behind markers. A flaky test is
quarantined with an owner the day it flakes; retry plugins are a diagnostic,
not a policy.
