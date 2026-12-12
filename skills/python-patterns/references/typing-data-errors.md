# Typing, data modelling, errors, resources

## Core principles in practice

- **Readability**: names carry meaning (`active_users`, not `u`); a clever
  one-liner that needs a comment loses to three plain lines.
- **Explicit over implicit**: configuration passed in, not read from globals
  deep inside functions; side effects visible at call sites.
- **EAFP** (try/except around the operation) over LBYL (check-then-act)
  when the check can race or duplicates the operation's own validation:

```python
def get_value(mapping: dict, key: str, default=None):
    try:
        return mapping[key]
    except KeyError:
        return default
# LBYL equivalent (if key in mapping) does two lookups and still races
# if another thread mutates the dict between check and use.
```

EAFP is not "catch everything": catch the specific exception the operation
raises, as narrowly as possible, so bugs inside the block are not swallowed.

## Type hints that earn their keep

Modern builtins (3.9+): `list[str]`, `dict[str, int]`, `X | None` (3.10+).
Annotate public function signatures, dataclass fields, and anything crossing
a module boundary; local variables usually infer fine.

```python
from collections.abc import Iterable, Iterator, Mapping, Sequence

def summarise(rows: Iterable[Mapping[str, float]]) -> dict[str, float]:
    totals: dict[str, float] = {}
    for row in rows:
        for key, value in row.items():
            totals[key] = totals.get(key, 0.0) + value
    return totals
```

Accept broad, return concrete: parameters `Iterable`/`Sequence`/`Mapping`,
returns `list`/`dict`. Callers then pass tuples, generators, or dict views
without conversion.

### Aliases, TypeVar, generics

```python
from typing import TypeVar

JSON = dict[str, "JSON"] | list["JSON"] | str | int | float | bool | None
T = TypeVar("T")

def first(items: Sequence[T]) -> T | None:
    return items[0] if items else None
```

3.12+ syntax: `type JSON = ...` and `def first[T](items: Sequence[T]) -> T | None`.
Use `NewType` for ids that must not mix (`UserId = NewType("UserId", int)`)
— zero runtime cost, catches argument-order bugs statically.

### Protocols (structural typing)

```python
from typing import Protocol

class Renderable(Protocol):
    def render(self) -> str: ...

def render_all(items: Iterable[Renderable]) -> str:
    return "\n".join(item.render() for item in items)
```

Any class with a compatible `render` satisfies this without inheriting —
duck typing the checker can verify. Prefer Protocols for interfaces you
don't own the implementations of; use ABCs when you want shared code or
runtime `isinstance` checks (`@runtime_checkable` Protocols check method
presence only, not signatures).

## Dataclasses and NamedTuples

```python
from dataclasses import dataclass, field

@dataclass(frozen=True, slots=True)
class Money:
    amount_minor: int          # integer minor units; never float for money
    currency: str = "USD"

    def __post_init__(self):
        if self.currency not in {"USD", "EUR", "BDT"}:
            raise ValueError(f"unsupported currency {self.currency!r}")

@dataclass
class Cart:
    items: list[str] = field(default_factory=list)   # never = [] default
    total: Money = field(default_factory=lambda: Money(0))
```

- `frozen=True` for value objects (hashable, safe as dict keys/set members,
  no accidental mutation); `slots=True` (3.10+) cuts memory and forbids
  typo'd attribute creation.
- `field(default_factory=...)` for every mutable default — the classic
  shared-list bug in dataclass form.
- Validation in `__post_init__`; with `frozen=True`, normalisation needs
  `object.__setattr__`.
- `NamedTuple` when tuple behaviour (unpacking, indexing, immutability) is
  the point:

```python
from typing import NamedTuple
import math

class Point(NamedTuple):
    x: float
    y: float
    def distance(self, other: "Point") -> float:
        return math.hypot(self.x - other.x, self.y - other.y)
```

Choose: plain class when behaviour/identity dominates, dataclass for
records, NamedTuple for small immutable tuples, `TypedDict` for dict-shaped
JSON you cannot change, Pydantic when runtime validation of external data
is required (dataclasses do not validate types at runtime).

## Error handling

```python
class AppError(Exception): """Base for domain errors callers may catch."""
class ValidationError(AppError): ...
class NotFoundError(AppError): ...

def load_config(path: str) -> Config:
    try:
        with open(path, encoding="utf-8") as fh:
            return parse(fh.read())
    except FileNotFoundError as exc:
        raise NotFoundError(f"config not found: {path}") from exc
```

- Catch specific exceptions; bare `except:` also catches `KeyboardInterrupt`
  and `SystemExit`. `except Exception` only at process/task boundaries,
  with logging.
- Chain with `from exc` (explicit cause) or `from None` (deliberately hide
  internals); losing the chain makes production debugging guesswork.
- Custom hierarchy lets callers catch `AppError` broadly or one subclass
  precisely. Include structured context (ids, values) in the exception,
  not only in the message string.
- Don't use exceptions for ordinary control flow across hot loops, and
  don't return `None`/sentinel + log as a substitute for raising where the
  caller cannot proceed.

## Context managers

```python
from contextlib import contextmanager, suppress, ExitStack
import time

@contextmanager
def timer(name: str):
    start = time.perf_counter()
    try:
        yield
    finally:
        print(f"{name}: {time.perf_counter() - start:.3f}s")

with timer("import"), open(path, encoding="utf-8") as fh:
    data = fh.read()

with suppress(FileNotFoundError):
    os.unlink(tmp_path)
```

Class form when state must be exposed (`__enter__` returns the resource,
`__exit__` commits/rolls back a transaction and returns `False` to
propagate exceptions — returning `True` swallows them, rarely intended).
`ExitStack` manages a dynamic number of resources (files from a list) with
correct unwinding on partial failure. Async twins: `async with`,
`@asynccontextmanager`.

Rule: anything with `close()`/`release()`/commit semantics gets a context
manager at the acquisition site; manual try/finally scattered through code
is where leaks breed.
