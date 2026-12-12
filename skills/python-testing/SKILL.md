---
name: python-testing
description: pytest testing practice — fixtures and scopes, parametrization, markers, mocking at the right boundary with autospec, async tests, tmp_path, exception/side-effect assertions, and coverage used as a signal rather than a target. Use when writing or fixing Python tests, setting up pytest, or chasing flaky/slow suites.
---

# Python Testing

Tests should fail for one clear reason, run fast, and read as behaviour
specifications. pytest fixtures/parametrization/markers, mocking at the
right boundary with autospec, async tests, tmp_path, coverage as signal.
Examples: [references/examples.md](references/examples.md);
config/commands: [references/config-commands.md](references/config-commands.md).

## When to use
Writing/fixing Python tests, pytest setup, flaky or slow suites, TDD,
mocking external services, async code, file/DB/API test patterns.

## Philosophy
TDD loop where design is uncertain: **RED** failing test for the desired
behaviour, **GREEN** minimal implementation, **REFACTOR** with suite green.
Coverage: 80%+ overall, 100% on critical paths (auth, money, data loss) —
a floor-finder for untested branches, not a target to game with
assertion-free tests. One behaviour per test, descriptive names
(`test_user_login_with_invalid_credentials_fails`), fixtures over
duplication, external dependencies mocked, edge cases (empty, `None`,
boundaries) explicit.

## pytest fundamentals
Plain `assert` with pytest's rewritten failure introspection — no
assertion library needed. Assert equality/inequality, truthiness,
membership, comparisons, types where contractual. Exceptions:
`with pytest.raises(ValueError, match="...")` preferred; capture
`excinfo` to assert message/attributes. Never catch-and-pass in tests;
a test that cannot fail is worse than no test. Arrange/act/assert
structure visible in every test body.

## Fixtures
- Basic fixtures return objects; yield fixtures do setup/teardown
  (create resource, yield, clean up — teardown runs even on failure).
- Scopes: function (default, isolation), module/class (shared expensive
  setup), session (once per run — DB container, app instance). Wider scope
  = faster but shared-state risk; widen only with immutable/reset state.
- Parametrized fixtures run dependent tests per parameter (e.g. two DB
  backends); `request.param` carries the value, `ids=` names cases.
- Multiple fixtures compose by naming them as test arguments; autouse
  fixtures for universal setup (env vars, network blocking) — use sparingly,
  autouse hides dependencies.
- `conftest.py` shares fixtures per directory tree (Flask/FastAPI app +
  client fixtures are the classic case); keep conftest fixtures generic,
  test-specific data in the test module.

## Parametrization
`@pytest.mark.parametrize("input,expected", [...])` for input matrices;
multiple parameters cross-product deliberately; `pytest.param(..., id=...)`
for readable case names; parametrize stacked decorators for combinations.
A parametrized failure names the exact case — duplicated test methods with
one changed literal do not.

## Markers and selection
Register custom markers (`slow`, `integration`, `unit`) in config with
`--strict-markers`; select with `-m "not slow"`, `-m integration`,
`-m "integration or slow"`, `-m "unit and not slow"`. Built-ins: `skip`,
`skipif` (with reason), `xfail` (known bug, strict=True so an unexpected
pass fails), `usefixtures`. Markers separate the fast inner loop from the
full CI suite — keep the fast loop under a minute or people stop running it.

## Mocking and patching
Patch where the name is looked up: `@patch("app.service.requests.post")`,
not where requests defines it. `MagicMock`/`Mock` with `return_value`,
`side_effect` for exceptions and sequences, context-manager mocks
(`__enter__/__exit__`), `autospec=True` / `create_autospec` so mock
signatures match reality (a renamed argument breaks the test, as it should),
class-instance mocks, `PropertyMock` for properties. Assert calls where
the call is the contract (`assert_called_once_with`), not internal
choreography. Mock external boundaries (HTTP, payment, email, clock);
never mock the code under test or pure functions you could just call.
`monkeypatch` for env vars/attributes with automatic undo.

## Async testing
pytest-asyncio: `@pytest.mark.asyncio` (or auto mode), async fixtures
(FastAPI `AsyncClient` over ASGI transport), `AsyncMock` for async
collaborators, await tasks with `asyncio.wait_for` timeouts so hangs fail
fast. Test cancellation and timeout paths, not only success. Event-loop
scope configured once in config, not per-test improvisation.

## Exceptions and side effects
Expected exceptions via `pytest.raises` + message/attribute assertions.
Side effects asserted directly: file contents (via `tmp_path`, the modern
fixture — `tmpdir` is legacy), DB rows, sent messages captured by fakes,
state transitions. File tests never touch the real filesystem paths of
the project; `tmp_path` gives an isolated directory per test.

## Organisation
`tests/` mirroring package structure, `test_*.py` modules, test classes
grouping related behaviour (`TestUserLogin`) without shared mutable state
— class-level setup via fixtures, not mutated class attributes. Helpers
in `tests/helpers.py` or conftest, imported explicitly.

## Common patterns
Flask/FastAPI endpoints via test client fixtures (status, JSON body, auth
headers); database operations against a test DB with transaction rollback
or truncation between tests; class methods via public interface; CLI via
`capsys`/runner fixtures. Detail in examples reference.

## Do / don't
Do: TDD where it fits; one behaviour per test; descriptive names;
fixtures; mock externals; edge cases; 80%+ coverage focus on critical
paths; markers for speed.
Don't: test implementation internals; complex conditionals in tests;
ignore failures; test third-party code; share state between tests; catch
exceptions instead of `pytest.raises`; print-debug in committed tests;
brittle over-specific mocks.

## Quick reference
| Pattern | Usage |
|---|---|
| `pytest.raises()` | expected exceptions |
| `@pytest.fixture()` | reusable fixtures |
| `@pytest.mark.parametrize()` | input matrices |
| `@pytest.mark.slow`, `pytest -m "not slow"` | selection |
| `@patch()` / `monkeypatch` | mocking |
| `tmp_path` | isolated temp directory |
| `pytest --cov` | coverage report |
| plain `assert` | readable assertions |

## Verification gate
- [ ] Test seen failing for the right reason (new behaviour/bug fix)
- [ ] Mocks autospec'd at boundaries; failure paths tested
- [ ] Fast loop (`-m "not slow"`) stays fast; full suite green in CI
- [ ] Coverage reviewed for missing branches, not just the percentage

Additional worked material: [references/extra-depth.md](references/extra-depth.md).
