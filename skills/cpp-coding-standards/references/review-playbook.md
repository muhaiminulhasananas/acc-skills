# Review Playbook: Decision Tables, Examples, Verification

Rule-family detail: `references/guideline-map.md`. This file is for applying
the standards in real reviews and refactors without turning them into churn.

## When to apply, when to adapt

Apply when writing, reviewing, or refactoring C++ (17/20/23), making
architectural choices, enforcing codebase consistency, or choosing between
features (`enum` vs `enum class`, raw vs smart pointer). Adapt selectively
for legacy C that cannot adopt modern features and for embedded/bare-metal
where hardware constraints conflict (no exceptions, no heap): keep RAII,
const-correctness, strong types, and explicit ownership; drop what the
platform forbids and document the deviation. Project style wins on naming
and formatting; safety rules (ownership, lifetimes, races) do not yield to
style.

## Decision tables

Ownership:

| Situation | Choice |
|---|---|
| Single owner, scoped lifetime | Value / `unique_ptr` |
| Genuinely shared, last-user frees | `shared_ptr` (+ `weak_ptr` for back-edges) |
| Observe, may be null | Raw pointer, documented non-owning |
| Observe, never null | Reference |
| View of contiguous data | `std::span` |
| View of text | `std::string_view` (lifetime-checked) |
| Transfer ownership | Return `unique_ptr` by value; never raw pointer (I.11) |

Parameter passing:

| Parameter kind | Form |
|---|---|
| Cheap to copy (int, enum, small struct) | By value |
| Expensive, read-only | `const&` |
| Sink (stored or moved-from) | By value + `std::move` |
| Optional read-only | `const T*` or `std::optional<std::reference_wrapper<const T>>` |
| Multiple outputs | Return a struct (F.21) |
| Routine failure | `std::expected`-style return or `std::optional` |
| Exceptional failure | Throw a purpose-designed type (E.14) |

Class shape:

| Signal | Choice |
|---|---|
| Invariant to protect | `class`, private data, validating constructor |
| Independent fields, no invariant | `struct` aggregate |
| Members self-manage | Rule of zero (C.20) |
| Manual resource | Rule of five (C.21) or better, wrap in RAII member |
| Substitutable behaviour | Public inheritance, virtual dtor (C.35), `override` (C.128) |
| Reuse without substitutability | Composition |

## Worked refactor: from C-flavoured to modern

Before (multiple violations): a function taking `double* temp`, a non-const
global counter, `malloc`/`free`, magic numbers, `NULL`, C-style cast, output
parameters, unnamed lock guard. After: strongly typed value parameter
(`Temperature`), counter owned by an object or `std::atomic` with a stated
synchronisation story, `make_unique`, named `constexpr` limits, `nullptr`,
`static_cast` only where provably safe, struct return, named `scoped_lock`.
Review comment style: name the rule, the risk, and the fix in one breath —
"R.11/I.11: raw owning pointer; return `unique_ptr` so ownership is in the
type." Bare rule numbers without reasoning teach nothing.

## Worked example: exception-safe container insert

Inserting into a vector of owning pointers: build the new element fully
(`make_unique`) before mutating the container; if construction throws, the
container is untouched (strong guarantee). Multiple allocations in one
expression (R.13) can leak or half-commit; sequence them. Mark move
operations `noexcept` so vector growth moves instead of copies — a throwing
move silently degrades to copying or breaks the strong guarantee.

## Worked example: concurrency review

A queue guarded by a mutex: check the mutex lives with the data (CP.50),
guards are named (CP.44), waits carry predicates (CP.42), no callback runs
under the lock (CP.22 — copy what you need, unlock, then call), multi-mutex
paths use `scoped_lock` (CP.21), no `volatile` synchronisation (CP.8), no
detached threads capturing references (CP.26/F.53). Then demand evidence:
ThreadSanitizer run in CI, plus a stress test with contention, not just a
happy-path unit test.

## Anti-pattern sweep (grep-able review pass)

`new`/`delete` outside infrastructure · `malloc`/`free` · `NULL` or `0` as
pointer · C-style casts · `using namespace` in headers · `typedef` ·
plain `enum` · ALL_CAPS non-macros · `std::endl` in hot paths · empty catch
blocks · catch by value · throwing literals · `memset` on class types ·
virtual calls in constructors · unnamed lock guards · `volatile` shared
state · detached threads · returning references to locals · magic numbers ·
signed/unsigned comparisons. Each hit is a question, not an automatic
verdict: confirm context before flagging.

## Verification steps

1. Build warning-clean at the project's level (`-Wall -Wextra -Wpedantic`
   or MSVC `/W4`); treat new warnings as failures.
2. Sanitizers in tests: AddressSanitizer + UndefinedBehaviorSanitizer for
   memory/UB; ThreadSanitizer for concurrent code; LeakSanitizer where
   available.
3. Static analysis where configured (clang-tidy with cppcoreguidelines
   checks maps directly onto these rules).
4. Tests cover error paths, not only success: throwing constructors,
   moved-from objects, empty containers, boundary values.
5. Header hygiene: each header compiles standalone (SF.11) — test by
   including it first in a scratch TU.

## Quick-reference checklist

- [ ] No raw `new`/`delete`; RAII/smart pointers express ownership (R.11/R.20)
- [ ] Initialised at declaration, `{}` syntax (ES.20/ES.23)
- [ ] `const`/`constexpr` by default; member functions `const` (Con.1/Con.2)
- [ ] `enum class`, `nullptr`, no narrowing, no C-style casts (Enum.3/ES.47/ES.46/ES.48)
- [ ] Single-argument constructors `explicit` (C.46)
- [ ] Rule of zero or five (C.20/C.21); base destructors correct (C.35)
- [ ] Concepts constrain templates (T.10); `using` not `typedef` (T.43)
- [ ] Headers guarded, self-contained, no `using namespace` (SF.7/SF.8/SF.11)
- [ ] RAII locks, named, predicates on waits (CP.20/CP.44/CP.42)
- [ ] Custom exceptions, throw by value, catch by reference (E.14/E.15)
- [ ] `'\n'` not `std::endl` (SL.io.50); no magic numbers (ES.45)
- [ ] Warnings clean; sanitizers pass; deviations documented
