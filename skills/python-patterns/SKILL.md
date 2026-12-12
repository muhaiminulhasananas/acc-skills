---
name: python-patterns
description: Idiomatic Python for production code — typing with Protocols and modern generics, dataclasses, context managers, EAFP error handling, generators, decorators, concurrency choice (threads vs processes vs asyncio), package layout, and tooling via pyproject. Use when writing or reviewing Python and structure, typing, or PEP 8 idiom is in question.
---

# Python Patterns

Readability is the feature: explicit over implicit, simple over clever,
and standard-library idioms over hand-rolled equivalents. Match the
project's Python version and existing style before applying any pattern
here — check `pyproject.toml` first.

## Typing that earns its keep

- Annotate public function signatures; use built-in generics (`list[int]`,
  `dict[str, X]`, `X | None`) on modern Python, `typing` equivalents only
  for old versions.
- Prefer `Protocol` for structural interfaces ("anything with `.read()`")
  over inheritance hierarchies built for one implementation.
- Aliases/`TypeVar` for genuinely repeated complex types; don't type-alias
  a plain `str` into obscurity. Run the project's checker (mypy/pyright)
  — annotations nobody verifies rot into lies.

## Data modelling

- `@dataclass` (frozen where immutability helps) for record-like values;
  validate in `__post_init__`. `NamedTuple` for small immutable tuples
  with named fields. Plain dicts only at serialization boundaries.
- Mutable defaults are the classic trap: `def f(items=[])` shares state
  across calls — default to `None` and create inside.

## Errors and resources

- EAFP where the operation itself is the check (`try: d[k] except KeyError`)
  but LBYL where checking is clearer or the exception is expensive/rare
  in a hot path — idiom serves clarity, not dogma.
- Catch specific exceptions, chain with `raise ... from e`, and define a
  small domain exception hierarchy at package boundaries. Bare `except:`
  swallows KeyboardInterrupt and real bugs alike.
- Context managers for anything with a lifecycle (files, locks,
  connections, temp dirs); write custom ones with `@contextmanager` when
  setup/teardown pairs recur.

## Iteration and functions

- Comprehensions for simple map/filter; a named generator function when
  logic needs branches or reuse. Generator expressions to avoid building
  lists you only consume once (sums, `any`, streaming file lines).
- Decorators: always `functools.wraps`; parameterized decorators are
  three nested functions — if that confuses readers, a plain helper call
  may be better. Beware decorators hiding signatures from tooling.
- `is` for `None`/sentinels, `isinstance` over `type() ==`, explicit
  imports over `import *`, `join` over `+=` string building in loops.

## Concurrency: pick by bottleneck

- I/O-bound, many waits → `asyncio` (if the stack is async end-to-end) or
  threads. CPU-bound → processes (the GIL makes threads useless there) or
  native extensions. Mixing sync blocking calls into async code stalls the
  loop — that's the most common async bug.
- Bound concurrency (semaphores/pool sizes), propagate cancellation, and
  give every network call a timeout.

## Layout and tooling

`src/` layout for packages, tests mirroring modules, `__init__.py`
exporting the deliberate public API. One `pyproject.toml` configuring
formatter, linter (e.g. Ruff), type checker, and pytest; run them in CI
exactly as locally. `__slots__` only when profiling shows many small
instances matter.

## Example

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class RetryPolicy:
    attempts: int = 3
    base_delay: float = 0.5
    def __post_init__(self) -> None:
        if self.attempts < 1:
            raise ValueError("attempts must be >= 1")
```

Immutable, validated at construction, typed — callers can't create a
nonsense policy and mutate it later.

## Pitfalls

- Clever one-liners that need a comment to decode; nested comprehensions.
- Catching `Exception` and continuing silently.
- Global mutable state dressed as configuration.
- Optimizing before profiling; `__slots__`/micro-tricks by default.

## Verification gate

- [ ] Formatter, linter, type checker, and tests pass with project config.
- [ ] Public APIs typed; no mutable defaults, bare excepts, or star imports.
- [ ] Concurrency model matches the bottleneck; timeouts on external calls.

## Reference files

Load the reference that matches the sub-task; the main skill above is the map, these carry the depth.

- `references/iteration-concurrency-tooling.md`
- `references/typing-data-errors.md`
