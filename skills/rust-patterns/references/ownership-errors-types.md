# Ownership, errors, enums, traits, data modelling

## Ownership and borrowing

Design APIs so callers lend data instead of surrendering it:

```rust
fn checksum(data: &[u8]) -> u64 { /* borrows; caller keeps the Vec */ }
fn store(data: Vec<u8>) -> Record { /* takes ownership; stores it */ }

// Anti-patterns:
fn checksum_bad(data: &Vec<u8>) -> u64 {}   // &Vec where &[u8] is general
fn greet_bad(name: String) {}               // forces allocation; take &str
```

- Parameters: `&str` over `&String`, `&[T]` over `&Vec<T>`, `&Path` over
  `&PathBuf`. Return owned values, or references with lifetimes visibly
  tied to an input — never a reference to a local.
- Clone deliberately, at the point ownership is genuinely needed, and be
  able to say why. A `.clone()` added to silence the borrow checker in a
  hot path is a design question, not a fix. `Rc`/`Arc` share ownership
  when the graph really has multiple owners; `Cow` defers the copy:

```rust
use std::borrow::Cow;

fn normalize(input: &str) -> Cow<'_, str> {
    if input.contains('\t') {
        Cow::Owned(input.replace('\t', "    "))  // copy only when changed
    } else {
        Cow::Borrowed(input)                    // zero-copy common case
    }
}
```

- Interior mutability (`RefCell` single-thread, `Mutex`/`RwLock`
  multi-thread) is for when borrow rules cannot express the pattern
  (caches, graphs, FFI) — it moves borrow errors to runtime panics, so
  keep the critical sections tiny and never hold a lock across `.await`
  or unknown callbacks.

## Errors are values

```rust
use std::fs;

fn load_config(path: &Path) -> Result<Config, ConfigError> {
    let text = fs::read_to_string(path)?;       // ? propagates, converting
    let config: Config = toml::from_str(&text)?;
    config.validate()?;
    Ok(config)
}
```

- `unwrap()`/`expect()` only where failure is a programming bug or
  provably impossible, with `expect("reason it cannot fail")`. In
  production paths reachable by user input, `unwrap` is a crash bug.
  `panic!` is for invariant violations, not error reporting.
- **Libraries**: typed errors with `thiserror` so callers can match
  variants; include source errors via `#[from]`/`#[source]`.
- **Applications/binaries**: `anyhow::Result` with `.context("loading
  config")` at each layer — the context chain is the debugging trail.
- `Box<dyn Error>` in signatures loses matchability; reserve for glue.

```rust
#[derive(Debug, thiserror::Error)]
enum ConfigError {
    #[error("reading config: {0}")]
    Io(#[from] std::io::Error),
    #[error("parsing config: {0}")]
    Parse(#[from] toml::de::Error),
    #[error("invalid value for {field}: {reason}")]
    Invalid { field: &'static str, reason: String },
}
```

### Option combinators over nested matching

```rust
fn user_email(users: &[User], id: u64) -> Option<&str> {
    users.iter().find(|u| u.id == id).map(|u| u.email.as_str())
}
// map / and_then / filter / unwrap_or_else / ok_or chain instead of
// match-inside-match pyramids. `let ... else` for early-return extraction:
let Some(user) = find(id) else { return Err(NotFound) };
```

## Enums and exhaustive matching

Model states so illegal combinations cannot be constructed:

```rust
enum Connection {
    Disconnected,
    Connecting { attempt: u32 },
    Connected(Session),
    Failed { reason: String, retryable: bool },
}

fn describe(state: &Connection) -> &'static str {
    match state {
        Connection::Disconnected => "idle",
        Connection::Connecting { .. } => "connecting",
        Connection::Connected(_) => "live",
        Connection::Failed { retryable: true, .. } => "will retry",
        Connection::Failed { retryable: false, .. } => "dead",
    }
}
```

No catch-all `_` arm for business logic: adding a variant should break
compilation everywhere it must be handled — that is the feature. Reserve
`_` for genuinely irrelevant cases. Same discipline for `Result` handling
and boolean-flag pairs (two bools = four states, usually two are invalid;
an enum says which exist).

## Traits and generics

- Accept generics, return concrete types:
  `fn read_all(r: &mut impl Read) -> io::Result<Vec<u8>>`.
- Bounds state real requirements: `T: Display + Send + 'static` — each
  bound justified; over-constrained generics reject valid callers.
- Static dispatch (generics/`impl Trait`) by default: monomorphised,
  inlinable, zero runtime cost, but code size grows per instantiation.
- Dynamic dispatch (`Box<dyn Handler>`, `&dyn Handler`) when the set of
  types is heterogeneous or open (plugin registries, stored callbacks);
  trait must be object-safe (no generic methods, no `Self` returns).
  `dyn Handler + Send + Sync` when shared across threads.
- Extension traits add methods to foreign types within your crate;
  orphan rule: trait or type must be local.

### Newtypes for type safety

```rust
struct UserId(u64);
struct OrderId(u64);

fn get_order(user: UserId, order: OrderId) -> Result<Order, Error> { … }
// get_order(order_id, user_id) now fails to compile — argument swaps die.
```

Wrap primitives that carry meaning (ids, amounts, validated strings).
Constructors validate once (`Email::parse`), so downstream code trusts
the type. `#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]` as needed;
implement `Display`/`FromStr` at the boundary.

## Structs and builders

Plain struct literal for few fields; builder when construction has many
optional knobs or validation:

```rust
let server = ServerConfig::builder("0.0.0.0", 8080)
    .max_connections(512)
    .tls(cert_path)
    .build()?;            // fallible build validates combinations
```

Required fields as builder constructor arguments (cannot be forgotten),
optional fields as setters, `build()` returning `Result` when cross-field
rules exist. `#[non_exhaustive]` on public structs/enums you expect to
grow, so downstream matches/literals don't break on additions. Derive
`Default` only when the default is genuinely sensible.
