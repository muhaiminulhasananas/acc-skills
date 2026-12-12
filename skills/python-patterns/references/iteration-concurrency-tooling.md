# Iteration, decorators, concurrency, layout, performance, tooling

## Comprehensions and generators

```python
squares = [n * n for n in range(100) if n % 2 == 0]      # list: need it all
total = sum(n * n for n in range(10**6))                  # genexp: stream it
by_id = {u.id: u for u in users}                          # dict comp
unique_tags = {tag for post in posts for tag in post.tags}
```

Keep one condition and one transformation; nested loops + conditions in a
comprehension become write-only — expand to a loop or generator function:

```python
def read_lines(path: str) -> Iterator[str]:
    with open(path, encoding="utf-8") as fh:
        yield from (line.rstrip("\n") for line in fh if line.strip())
```

Generators are lazy and single-pass: exhausting one twice yields nothing
the second time (a classic bug when passing a generator to two consumers).
Materialise with `list(...)` when you need length, indexing, or reuse.
`yield from` delegates to sub-generators; `itertools` (`chain`, `islice`,
`groupby` — input must be sorted by the key — `batched` 3.12+) covers most
hand-rolled loops.

## Decorators

```python
import functools, time
from collections.abc import Callable

def timed[F: Callable](func: F) -> F:          # 3.12 generic syntax
    @functools.wraps(func)                     # preserves name/doc/signature
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            print(f"{func.__name__} {time.perf_counter() - start:.3f}s")
    return wrapper

def repeat(times: int):                        # parameterised: one more layer
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            return [func(*args, **kwargs) for _ in range(times)]
        return wrapper
    return decorator
```

Without `@functools.wraps`, introspection, help(), and some frameworks
break. Class-based decorators suit stateful wrappers (call counters,
caches); `functools.lru_cache`/`cache` already solve memoisation — bound
the size for unbounded inputs, and remember arguments must be hashable.
Decorators that change signatures need `ParamSpec` typing to stay honest.

## Concurrency: choose by bottleneck

| Workload | Tool | Why |
|---|---|---|
| I/O-bound, many sockets/files, sync libraries | `ThreadPoolExecutor` | GIL released during I/O waits |
| I/O-bound, thousands of connections, async libraries | `asyncio` | One thread, cooperative; blocking call stalls everything |
| CPU-bound pure Python | `ProcessPoolExecutor` | Bypasses GIL; pickling cost per task |
| CPU-bound with numpy/pandas | Threads often fine | Native code releases the GIL |

```python
from concurrent.futures import ThreadPoolExecutor, as_completed

def fetch_all(urls: list[str]) -> dict[str, str]:
    with ThreadPoolExecutor(max_workers=16) as pool:
        futures = {pool.submit(fetch, url): url for url in urls}
        return {futures[f]: f.result() for f in as_completed(futures)}
```

- `f.result()` re-raises worker exceptions — decide per-item failure policy
  (fail fast vs collect errors) explicitly.
- Processes: arguments/results must pickle; guard entry points with
  `if __name__ == "__main__":`; chunk small tasks (`map(..., chunksize=)`)
  so IPC doesn't dominate.
- Async: never call blocking I/O or `time.sleep` in a coroutine; offload
  with `asyncio.to_thread`. Bound concurrency with `asyncio.Semaphore`;
  `asyncio.gather(..., return_exceptions=True)` when partial failure is OK;
  cancellation must clean up (`try/finally`, `asyncio.timeout` 3.11+).
- Shared mutable state: prefer queues/message passing; if locks are needed,
  hold them briefly and never call unknown code while holding one.

## Package layout and imports

```
project/
  pyproject.toml
  src/mypackage/
    __init__.py        # curated public exports (__all__)
    core.py
    cli.py
  tests/
    test_core.py
```

- `src/` layout prevents accidentally importing the working tree instead of
  the installed package in tests.
- Import order: stdlib, third-party, local — enforced by ruff/isort, not by
  hand. Absolute imports by default; relative imports within a package are
  fine and refactor-friendly. No `from module import *` outside a deliberate
  `__init__` re-export with `__all__`.
- Circular imports signal tangled responsibilities: extract shared types to
  a leaf module, or defer one import into the function (documented smell,
  not a habit).

## Memory and performance habits

- `__slots__` (or dataclass `slots=True`) for millions of small instances.
- Stream large data (generators) instead of building lists; process files
  line by line.
- Build strings with `"".join(parts)` or `io.StringIO`, never `+=` in a
  long loop (quadratic copying).
- Profile before optimising: `cProfile`/`py-spy` for CPU, `tracemalloc`
  for allocations. The hot spot is rarely where intuition points.
- Cache with intent: `functools.cache` on pure functions; watch unbounded
  growth and stale results after data changes.

## Tooling via pyproject.toml

```toml
[project]
name = "mypackage"
requires-python = ">=3.11"
dependencies = ["httpx>=0.27"]

[tool.ruff]
line-length = 88
[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP", "SIM"]

[tool.mypy]
strict = true            # or start with disallow_untyped_defs and tighten

[tool.pytest.ini_options]
testpaths = ["tests"]
```

Essential commands: `ruff check .` + `ruff format .` (lint+format),
`mypy src` (types), `pytest -q` (tests, with coverage where meaningful),
`pip-audit` (dependency CVEs), `uv`/`pip` + lockfile for reproducible
installs. Pin direct dependencies with compatible ranges, lock everything
for applications.

## Idiom quick reference / anti-patterns

| Avoid | Prefer |
|---|---|
| `def f(items=[])` mutable default | `items=None`, create inside |
| `type(x) == list` | `isinstance(x, list)` (respects subclasses) |
| `x == None` | `x is None` |
| Bare `except:` | Specific exception; log + reraise at boundaries |
| `from x import *` | Explicit names |
| Manual index loops | `enumerate`, `zip(..., strict=True)` |
| `len(x) == 0` checks | Truthiness `if not x:` (mind numpy arrays) |
| String `%`/concat formatting | f-strings |
| Global mutable state | Pass dependencies; module constants immutable |
| Catching to silence | Handle, convert, or let it propagate with context |

## Verification gate

`ruff check` + format clean, `mypy` clean on changed modules, tests pass
including a failure-path test per new exception branch, and a quick
generator-reuse / mutable-default grep on the diff.
