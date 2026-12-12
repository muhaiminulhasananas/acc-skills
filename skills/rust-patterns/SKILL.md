---
name: rust-patterns
description: Write idiomatic, safe Rust — ownership and borrowing, error handling with Result, enums for state, traits and generics, newtypes, iterators, concurrency with channels and Arc, async discipline, and when unsafe is justified. Use when writing or reviewing Rust code.
---

# Rust Patterns

## Ownership first
Design APIs around borrowing: take `&str`/`&[T]`/`&T` unless ownership is needed; return owned values or lifetimes tied to inputs, and say which. Clone deliberately at boundaries, not to silence the borrow checker in hot paths — a clone that fixes a design smell today becomes the performance bug tomorrow. `Cow` fits "usually borrowed, sometimes owned" (normalization, escaping).

## Errors are values
- `Result` + `?` for anything that can fail; `unwrap`/`expect` only where failure is a proven invariant (with a message saying why) or in tests.
- Libraries: typed errors (`thiserror`-style enums) so callers can match. Applications: contextual errors (`anyhow`-style) with `.context(...)` at each layer so the final message tells the story.
- `Option` combinators (`map`, `and_then`, `ok_or`, `unwrap_or_else`) over nested matching; convert `Option` to `Result` at the boundary where absence becomes an error.

## Model states as types
Enums with data for state machines; exhaustive matching without catch-all arms for business logic, so adding a variant forces every site to decide. Newtypes (`struct UserId(u64)`) to stop id mix-ups at compile time. Builders for structs with many optional fields; `#[non_exhaustive]` on public enums/structs you expect to grow.

## Traits and generics
Accept generics/`impl Trait`, return concrete types where possible. Trait objects (`Box<dyn Trait>`) when heterogeneity or plugin-style dispatch is real, accepting the vtable and object-safety limits. Implement standard traits (`Display`, `From`, `Iterator`, `Default`) instead of inventing parallel conventions; derive what you can (`Debug`, `Clone`, `PartialEq`) consciously — deriving `Clone` on a huge struct invites accidental copies.

## Iterators over index loops
Iterator chains express intent and dodge bounds checks; `collect::<Result<Vec<_>, _>>()` short-circuits on first error. Reach for a plain loop when side effects or early exits make the chain contorted — readability wins.

## Concurrency
- Shared mutable state: `Arc<Mutex<T>>` (or `RwLock` for read-heavy), held for the shortest scope; never hold a lock across `.await`.
- Message passing via channels when ownership transfer fits better than sharing.
- Async (Tokio): spawn for concurrency, not parallelism; blocking work goes to `spawn_blocking`; every spawned task's handle is awaited, aborted, or deliberately detached with a comment.
- `Send`/`Sync` errors are design feedback, not obstacles to `unsafe impl` away.

## Unsafe: a last resort with paperwork
Acceptable only for FFI, proven performance needs, or building a safe abstraction — wrapped in a safe API, minimal in scope, with a `// SAFETY:` comment stating invariants and how they are upheld. If you cannot write that comment convincingly, do not write the unsafe block.

## Pitfalls
- Fighting the borrow checker with `Rc<RefCell<_>>` everywhere instead of restructuring ownership.
- Stringly-typed errors in libraries; panics across FFI boundaries.
- Holding locks across await points; unbounded channels as memory leaks.

## Verification gate
- `cargo clippy` clean (or warnings explicitly justified), `cargo fmt` applied, tests pass.
- No `unwrap` on fallible paths in non-test code without an invariant comment.
- Every `unsafe` block has a SAFETY comment; public API docs compile (`cargo test --doc`).

## Reference files

Load the reference that matches the sub-task; the main skill above is the map, these carry the depth.

- `references/iterators-concurrency-tooling.md`
- `references/ownership-errors-types.md`
