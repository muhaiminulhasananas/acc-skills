# Guideline Map: Rule Families With Working Detail

Rule IDs refer to the C++ Core Guidelines (isocpp.github.io). Use them in
review comments so findings are traceable; explain the reasoning, don't just
cite numbers.

## Philosophy and interfaces (P.*, I.*)

P.1 express ideas directly; P.3 express intent; P.4 static type safety;
P.5 compile-time over run-time checking; P.8 leak nothing; P.10 prefer
immutable data. I.1 explicit interfaces; I.2 no non-const globals;
I.4 precise, strong types; I.11 never transfer ownership via raw pointer or
reference; I.23 keep argument counts low (bundle into a struct past ~4).
Strong-type example: a `Temperature { double kelvin; }` parameter cannot be
confused with a bare `double*`, and units travel with the value.

## Functions (F.*)

F.1 named operations; F.2 single logical operation; F.3 short and simple;
F.4 `constexpr` if compile-time evaluation is possible; F.6 `noexcept` when
throwing is impossible; F.8 prefer pure functions; F.16 cheap types by value,
others by `const&`, sinks by value + move; F.20 return values over output
parameters; F.21 return a struct for multiple outputs; F.43 never return a
pointer/reference to a local. Anti-patterns: returning `T&&` (F.45),
C variadics/`va_arg` (F.55), capturing by reference into lambdas sent to other
threads (F.53), returning `const T` which inhibits moves (F.49). A
`constexpr` factorial with `static_assert(factorial(5) == 120)` is the shape
of F.4+F.8 done right.

## Classes (C.*)

C.2 `class` when an invariant exists, `struct` for independent data;
C.9 minimise member exposure; C.20 rule of zero; C.21 rule of five;
C.35 base destructor public-virtual or protected-non-virtual;
C.41 constructors produce fully initialised objects; C.46 single-argument
constructors `explicit`; C.67 polymorphic classes suppress public copy/move;
C.128 exactly one of `virtual`/`override`/`final` per function.
Anti-patterns: virtual calls in constructors/destructors (C.82);
`memset`/`memcpy` on non-trivial types (C.90); differing default arguments on
virtual vs. overrider (C.140); `const`/reference data members suppressing
copy/move assignment (C.12) — prefer a private member plus accessor.

Rule-of-five shape: a `Buffer` owning `unique_ptr<char[]>` deep-copies on
copy (allocate-then-copy for strong guarantee), defaults moves `noexcept`,
and self-assignment is guarded or made harmless by copy-and-swap.

## Resource management (R.*)

R.1 RAII; R.3 raw pointer = non-owning observer; R.5 prefer scoped objects
over heap allocation; R.10 no `malloc`/`free`; R.11 no explicit
`new`/`delete`; R.20 `unique_ptr`/`shared_ptr` express ownership;
R.21 prefer `unique_ptr` unless ownership is truly shared; R.22
`make_shared`. R.13: multiple owning allocations in one expression are an
exception-safety hazard. RAII wrapper shape (e.g. a file handle): acquire in
constructor and throw on failure, release in destructor, delete copy, move
with `std::exchange` to null the source.

## Expressions and statements (ES.*)

ES.5 small scopes; ES.20 always initialise; ES.23 prefer `{}` (catches
narrowing); ES.25 `const`/`constexpr` by default; ES.28 lambda-initialise
complex `const` objects; ES.45 no magic constants; ES.46 no narrowing/lossy
conversions; ES.47 `nullptr`, never `0`/`NULL`; ES.48 avoid casts, and when
unavoidable use named casts; ES.50 never cast away `const`; ES.12 don't reuse
names in nested scopes; ES.100 don't mix signed/unsigned arithmetic silently.

## Error handling (E.*)

E.1 choose the strategy early; E.2 throw when the task cannot be performed;
E.3 exceptions are not flow control; E.6 RAII prevents leaks on throw paths;
E.12 `noexcept` where throwing is impossible/unacceptable; E.14
purpose-designed exception types (never throw `int` or string literals);
E.15 throw by value, catch by `const&` (catching by value slices);
E.16 destructors/deallocation/swap never fail; E.17 don't catch everything in
every function — handle where you can act, let the rest propagate;
E.28 don't base handling on global state like `errno` without wrapping it
immediately. Empty catch blocks are a review blocker.

## Const correctness (Con.*)

Con.1 immutable objects by default; Con.2 member functions `const` by
default; Con.3 pass pointers/references to `const`; Con.4 `const` for values
fixed after construction; Con.5 `constexpr` for compile-time values. Note the
C.12 tension: a `const` data member kills assignment — use it only when the
type is genuinely never assigned.

## Concurrency (CP.*)

CP.2 avoid data races; CP.3 minimise shared writable data; CP.4 think tasks,
not threads; CP.8 `volatile` is for hardware I/O, never synchronisation;
CP.20 RAII locks, never bare `lock()`/`unlock()`; CP.21 `std::scoped_lock`
for multiple mutexes (deadlock-free ordering); CP.22 never call unknown code
(callbacks, virtuals) while holding a lock; CP.26 avoid detached threads —
lifetime becomes unmanageable; CP.42 never wait without a condition
predicate (spurious wakeups); CP.44 always name lock guards — an unnamed
temporary destroys immediately and locks nothing; CP.50 keep the mutex with
the data it guards; CP.100 lock-free only with deep expertise and proof.
Thread-safe queue shape: `lock_guard` + `notify_one` on push;
`unique_lock` + `cv.wait(lock, predicate)` on pop.

## Templates (T.*)

T.1/T.2 raise abstraction, express algorithms generically; T.10 concepts on
all template parameters; T.11 standard concepts first (`std::integral`,
ranges concepts); T.13 shorthand constrained-`auto` notation for simple
cases; T.43 `using` over `typedef`; T.47 no unconstrained templates in
visible namespaces; T.120 metaprogramming only when needed — `constexpr`
usually suffices; T.144 overload, don't specialise function templates.
Custom concepts state requirements with `requires` expressions and return-type
constraints, e.g. a `Serializable` concept demanding `serialize()` convertible
to `std::string`.

## Standard library (SL.*)

SL.1 use libraries; SL.2 prefer the standard library; SL.con.1
`std::array`/`std::vector` over C arrays; SL.con.2 `vector` by default;
SL.str.1 `std::string` owns, SL.str.2 `std::string_view` observes (mind
lifetime); SL.io.50 `'\n'` not `std::endl` (endl forces a flush).

## Enumerations (Enum.*)

Enum.1 enums over macros; Enum.3 `enum class` over plain `enum`;
Enum.5 no ALL_CAPS enumerators (macro collision); Enum.6 no unnamed enums.
`#define MAX_SIZE 100` becomes `constexpr int max_size = 100;`.

## Source files and naming (SF.*, NL.*)

SF.1 `.cpp` code, `.h` interface; SF.7 no `using namespace` at global scope in
headers; SF.8 include guards (or `#pragma once`); SF.10/SF.11 headers
self-contained, no inclusion-order dependence. NL.5 no Hungarian notation
(`strName`, `iCount`); NL.8 one consistent style; NL.9 ALL_CAPS for macros
only; NL.10 `underscore_style` preferred, trailing underscore for members.
Namespaces nest with `namespace project::module { … }`.

## Performance (Per.*)

Per.1/Per.2 don't optimise without reason or prematurely; Per.6 no
performance claims without measurements; Per.7 design to enable optimisation;
Per.10 rely on the static type system; Per.11 move computation to compile
time (e.g. a `constexpr` lookup table built by a lambda); Per.19 predictable
memory access — contiguous `vector<Point>` over `vector<unique_ptr<Point>>`
pointer chasing. Clever low-level code over clear abstraction (Per.4/Per.5)
needs profile evidence in the PR.
