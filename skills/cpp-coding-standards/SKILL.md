---
name: cpp-coding-standards
description: Modern C++ (17/20/23) coding standards aligned with the C++ Core Guidelines — RAII, value semantics, type safety, immutability, safe concurrency. Use when writing, reviewing, or refactoring C++.
---

# C++ Coding Standards

Modern C++ done safely is mostly about making invalid states unrepresentable and letting types own resources. These standards follow the spirit of the C++ Core Guidelines; where a project has its own established style, consistency with the codebase wins over any rule here — flag deviations, don't silently reformat the world.

## Cross-cutting principles

- **Value semantics first.** Prefer values and standard containers over pointers and manual lifetime management.
- **RAII for every resource** — memory, files, locks, sockets. Acquisition in constructor, release in destructor, no manual cleanup paths.
- **Immutability by default:** `const` everything that doesn't change; `constexpr` what can be computed at compile time.
- **Type safety:** no implicit narrowing, no C-style casts, `enum class` over plain enums, strong types (or at least distinct structs) where raw `int`/`string` invite mix-ups.
- **Say it in the interface:** preconditions, ownership, and nullability should be readable from signatures, not comments.

## Interfaces and functions

- Pass cheap-to-copy types by value; expensive read-only by `const&`; sink parameters (stored/moved-from) by value + `std::move`; out-parameters only when return values genuinely can't express it (prefer returning structs/`std::optional`/`std::expected`-style results).
- Raw pointers in signatures mean "non-owning, may be null" — document or use `std::optional<std::reference_wrapper<>>`/span-like types to say more. `std::span` for array views, `std::string_view` for string views (mind lifetimes).
- One function, one job; if it needs a comment explaining sections, it wants splitting.
- Mark `noexcept` where true (move operations, destructors, swap) — it enables optimizations and documents guarantees. Never lie about it.
- `[[nodiscard]]` on functions whose return value is the point (factories, error codes, `empty()`-style queries).

## Classes

- **Rule of zero:** if members manage themselves (containers, smart pointers), declare no destructor/copy/move at all. **Rule of five:** if you declare one special member, decide all five explicitly (`= default` / `= delete`).
- Invariants established in constructors; no two-phase init, no `init()` methods. Invalid objects shouldn't exist.
- Prefer composition over inheritance. Public inheritance means substitutability (Liskov); if that's not true, don't inherit publicly.
- Polymorphic bases: virtual destructor, deleted or protected copy, `override` on every override, `final` where extension isn't intended.
- Keep data private; expose behavior. Public data only for plain aggregates with no invariants.

## Resource management

- `std::unique_ptr` is the default owning pointer; `std::shared_ptr` only for genuinely shared ownership (and audit cycles — use `weak_ptr` to break them).
- `new`/`delete` outside low-level infrastructure code is a review flag; use `make_unique`/`make_shared`.
- No owning raw pointers, no `malloc` in C++ code, no manual `lock()`/`unlock()` — `std::lock_guard`/`std::scoped_lock`.
- Beware `shared_ptr` from `this` — use `enable_shared_from_this` correctly or redesign.

## Expressions and errors

- Initialize every variable; brace initialization to catch narrowing. `auto` where the type is obvious or unwieldy, explicit where it documents intent.
- No magic numbers: named `constexpr` constants.
- Errors: exceptions for exceptional failures in codebases that use them; `expected`-style returns where failure is routine or exceptions are banned. Either way, one consistent strategy per codebase, and never error codes that callers can silently ignore.
- Validate at boundaries (input, parsing, FFI); trust invariants inside.
- Avoid undefined behavior bait: signed overflow, dangling views/references, iterator invalidation, data races, strict-aliasing violations. Compilers optimize on the assumption you didn't.

## Concurrency

- Prefer message passing / immutable shared data over shared mutable state.
- Every shared mutable datum has a documented synchronization story. `std::scoped_lock` for multiple mutexes; consistent lock ordering; never call unknown code (callbacks, virtuals) while holding a lock.
- Atomics only with understood memory ordering — default `seq_cst` unless you can explain why weaker is correct.
- ThreadSanitizer in CI for concurrent code (see `cpp-testing`).

## Templates and generic code

- Constrain with concepts (C++20) instead of SFINAE where possible; error messages alone justify it.
- Templates in headers (or explicit instantiation); keep template bodies as small and well-tested as regular code.
- Don't template what a function overload or `std::variant` expresses more simply.

## Headers, naming, layout

- `#pragma once` or include guards; headers self-contained and minimal (forward-declare where possible); no `using namespace` in headers; include what you use.
- Names: descriptive, consistent casing per project convention; avoid abbreviations that aren't domain-standard; macros only when unavoidable, uniquely prefixed.
- One class/concept per file pair where practical; file names match contents.

## Performance

- Measure before optimizing; profile, don't guess. The usual wins: fewer allocations (reserve, move semantics, small-string/small-buffer types), cache-friendly layout (contiguous containers over node-based), avoiding virtual dispatch in hot inner loops.
- Pass-by-value + move for sinks; return by value (NRVO/move makes it cheap).
- `constexpr`/`consteval` to move work to compile time where it genuinely helps.

## Review checklist

- [ ] No owning raw pointers; RAII everywhere; rule of zero/five respected.
- [ ] `const`/`constexpr`/`noexcept`/`[[nodiscard]]` applied where true.
- [ ] Signatures express ownership, nullability, and views safely.
- [ ] Error strategy consistent; no ignorable failures.
- [ ] No UB bait: lifetimes, invalidation, races, narrowing checked.
- [ ] Headers minimal and self-contained; naming matches project style.
- [ ] Warnings clean at the project's level (`-Wall -Wextra` or equivalent) and sanitizers pass in tests.

## References
- `references/guideline-map.md` — every rule family (P/I/F/C/R/ES/E/Con/CP/T/SL/Enum/SF/NL/Per) with anti-patterns.
- `references/review-playbook.md` — decision tables, worked refactors, grep sweep, verification, checklist.
