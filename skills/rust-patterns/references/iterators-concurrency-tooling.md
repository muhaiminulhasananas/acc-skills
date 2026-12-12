# Iterators, concurrency, async, unsafe, modules, tooling

## Iterators over index loops

```rust
let total: u64 = orders.iter()
    .filter(|o| o.is_paid())
    .map(|o| o.amount_minor)
    .sum();

let by_id: HashMap<UserId, &User> =
    users.iter().map(|u| (u.id, u)).collect();   // collect needs the type

let (paid, unpaid): (Vec<_>, Vec<_>) =
    orders.into_iter().partition(|o| o.is_paid());
```

- Chains state intent (filter/map/fold) and avoid index/bounds bugs;
  reach for a `for` loop when control flow (early exit, complex state)
  reads clearer — clarity wins over chain length records.
- `collect::<Result<Vec<_>, _>>()` short-circuits on first error;
  `try_fold` for fallible accumulation.
- Borrow discipline: `.iter()` borrows, `.iter_mut()` mutates in place,
  `.into_iter()` consumes. Mutating a collection while iterating it is
  rejected — collect keys first, or use `retain`/`drain_filter`-style APIs.
- Lazy adapters do nothing until consumed; a bare `.map(...)` statement
  is a bug the compiler warns about (`unused_must_use`).

## Concurrency

### Shared state: Arc + Mutex

```rust
use std::sync::{Arc, Mutex};

let counter = Arc::new(Mutex::new(0u64));
let handle = {
    let counter = Arc::clone(&counter);
    std::thread::spawn(move || {
        *counter.lock().unwrap() += 1;   // poison = another thread panicked
    })
};
```

Lock poisoning: `lock().unwrap()` propagates panics; decide consciously
whether poisoned state is usable (`into_inner`) or fatal. Prefer
`RwLock` only when reads dominate and are long — it can starve writers
and is not automatically faster.

### Message passing: channels

```rust
let (tx, rx) = std::sync::mpsc::channel::<Job>();
std::thread::spawn(move || {
    while let Ok(job) = rx.recv() { process(job); }
});
tx.send(job)?;   // Err when receiver dropped — handle, don't unwrap blindly
```

Channels suit pipelines and ownership transfer (send the buffer, don't
share it). Bounded channels (`sync_channel(n)`, tokio `mpsc` with
capacity) apply backpressure; unbounded queues convert overload into
memory growth. `Arc<Mutex<T>>` vs channel: shared *state* → lock;
work *distribution* → channel.

### Async with Tokio

- `#[tokio::main]`, spawn tasks for concurrency, `tokio::select!` for
  racing futures (timeouts, shutdown signals).
- Never block the runtime: no `std::thread::sleep`, blocking file I/O, or
  CPU-heavy loops inside async fns — use `tokio::task::spawn_blocking`.
- Futures are lazy and cancellation is drop: a future dropped at an
  `.await` point stops mid-operation, so operations must be
  cancellation-safe (no half-written state) or shielded.
- `Send` bounds: holding a non-`Send` guard (e.g. `std::MutexGuard`)
  across `.await` makes the future non-`Send` and unspawnable on the
  multi-thread runtime; scope guards tightly or use `tokio::sync::Mutex`
  when the lock must span awaits (and question the design).
- Bound concurrency with `Semaphore`; unbounded `tokio::spawn` per
  request is a self-inflicted DoS under load.

## Unsafe: last resort with paperwork

Acceptable: FFI boundaries, proven-hot data structures the borrow checker
cannot express, implementing safe abstractions over raw pointers.
Not acceptable: silencing borrow errors, "optimising" without profiling,
transmuting between unrelated types.

Every `unsafe` block carries a `// SAFETY:` comment stating the invariant
and why it holds (pointer validity, aliasing, alignment, lifetime,
thread-safety). Keep unsafe surface minimal, wrap it in a safe API whose
contract callers cannot violate, and test with Miri where feasible
(`cargo +nightly miri test`). `unsafe impl Send/Sync` requires proof the
type is actually thread-safe — the compiler trusted you.

## Modules and crate structure

Organise by domain (`billing::invoice`, `auth::session`), not by type
(`models/`, `controllers/` dumping grounds). Visibility minimal:
private by default, `pub(crate)` for internal sharing, `pub` only for
the intended API; re-export the public surface from `lib.rs` so users
don't depend on internal paths. Binary crates stay thin: `main.rs`
parses args and calls the library, which is where tests live.
Workspaces split crates when compile times or boundaries demand it, not
preemptively.

## Tooling

```bash
cargo check            # fast type/borrow feedback
cargo clippy --all-targets -- -D warnings
cargo fmt --check
cargo test             # unit + integration + doc tests
cargo test -- --nocapture        # see println! output
cargo add <crate>      # dependency management
cargo update           # lockfile refresh (review the diff)
cargo audit            # known-vulnerability scan of dependencies
cargo bench            # criterion benchmarks for hot paths
RUSTFLAGS="-C target-cpu=native" cargo build --release   # when justified
```

`Cargo.lock` committed for binaries (reproducible builds), optional for
libraries. Features must be additive (enabling one never breaks another);
default features minimal. MSRV stated if you publish.

## Idiom / anti-pattern table

| Avoid | Prefer |
|---|---|
| `fn f(name: String)` read-only | `&str` |
| `&Vec<T>`, `&String` params | `&[T]`, `&str` |
| `unwrap()` on user-reachable paths | `?` with context / typed error |
| Boolean flag pairs for state | Enum variants |
| `_ =>` catch-all in business match | Exhaustive arms |
| Clone to appease borrow checker | Restructure borrows; `Cow` |
| `Box<dyn Error>` in library API | `thiserror` enum |
| Index loops with manual bounds | Iterators / slices |
| Holding locks across `.await`/callbacks | Scope guard; message passing |
| `unsafe` without SAFETY comment | Safe abstraction + invariant proof |

## Verification gate

`cargo fmt --check`, `clippy -D warnings`, `cargo test` all green;
doc examples compile (`cargo test --doc`); new public API has docs with
an example; unsafe blocks each carry SAFETY justification; benchmarks
run before/after any claimed optimisation.
