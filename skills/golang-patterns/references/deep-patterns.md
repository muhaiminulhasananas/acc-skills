# Go patterns — deep reference

Companion to SKILL.md: simplicity/zero-value/interface principles, error
handling, concurrency, interface design, package organization, struct
design, memory/performance, tooling, idiom table, anti-patterns.

## Core principles

**Simplicity and clarity.** Go favours obvious over clever: small functions,
early returns, happy path unindented, no framework magic. A little copying
is better than a little dependency — evaluate every external module for
maintenance, licence, and transitive weight. Clear is better than clever;
gofmt/goimports formatting is non-negotiable (nobody's favourite, everyone's
friend).

**Zero value useful.** Design types so the zero value works without
initialization: `sync.Mutex`, `bytes.Buffer`, a struct whose nil map is
lazily made on first write, counters starting at 0. Constructors only where
invariants/dependencies require them; document when zero is *not* usable.

**Accept interfaces, return structs.** Parameters take the smallest
interface the function needs; returns are concrete types callers can use
fully. Errors are values — handle them explicitly, every time.

## Error handling

Wrap with context using `%w` so chains stay inspectable:
```go
user, err := repo.ByID(ctx, id)
if err != nil { return fmt.Errorf("load user %s: %w", id, err) }
```
Context adds what the lower layer cannot know (operation, ids), without
repeating "failed to" at every level. Sentinel errors (`var ErrNotFound =
errors.New(...)`) for conditions callers branch on; custom error types when
callers need structured data (field, code, retryable). Check with
`errors.Is` (sentinel/wrapped identity) and `errors.As` (typed extraction) —
never string-match messages. Never ignore errors: `_ =` requires a comment
proving safety; deferred `Close` errors on writes must be surfaced (named
return + check). Panic only for programmer errors/unreachable invariants,
never for expected failures; recover only at boundaries (HTTP handler,
worker) to convert to error/log, then continue or exit deliberately.
Error strings lowercase, no trailing punctuation, no "error:" prefix noise.

## Concurrency

**Context** for cancellation/timeouts/deadlines: first parameter, named
`ctx`, never stored in structs, never `context.Background()` deep in call
chains where a caller's context exists. Values in context only for
request-scoped cross-cutting data (trace id, auth principal), not optional
parameters.

**Worker pool:** bounded workers consuming a jobs channel, results channel,
`sync.WaitGroup` or errgroup for completion; close jobs channel from the
producer side only; size pool by downstream capacity, not CPU count alone
for I/O work.
**errgroup** for coordinated goroutines: first error cancels the group
context; `SetLimit` bounds concurrency.
**Graceful shutdown:** signal handling → stop accepting → drain with
deadline context → close resources; HTTP `Server.Shutdown(ctx)`.
**Leak avoidance:** every goroutine has an owner and an exit path — blocked
sends/receives select on `ctx.Done()`; unbuffered channel sends to a
receiver that may have left are the classic leak; timers stopped/ticked
properly. Don't communicate by sharing memory — channels for coordination,
mutexes for protecting state; pick per problem, don't mix carelessly.
Race detector in CI (`go test -race`) is mandatory for concurrent code.
Shared maps need synchronization (`sync.RWMutex` or `sync.Map` for
read-heavy disjoint keys); slice append from goroutines needs protection.

## Interface design

Small, focused interfaces (1–3 methods: `io.Reader`, `io.Writer`,
`fmt.Stringer` are the model). Define interfaces where they are *used*
(consumer side), not where implemented — the consumer knows what it needs,
and implementations stay decoupled. Optional behaviour via type assertion to
a small interface (`interface{ Flush() error }`) with comma-ok. Interface
pollution — interfaces defined "for mocking" with one implementation and no
consumer need — adds indirection without value; concrete types with fakes
at real boundaries test just as well. Avoid `interface{}`/`any` in APIs
where generics or concrete types express the contract; generics for
type-safe containers/algorithms, not as a style upgrade everywhere.

## Package organization

Standard layout scaled to size: `cmd/<binary>/main.go` thin wiring,
`internal/` for private packages (compiler-enforced), domain packages named
for what they provide. Package names short, lowercase, no underscores, no
stutter (`http.Server` not `http.HTTPServer`; `user.Store` not
`user.UserStore`). Avoid package-level mutable state — pass dependencies
explicitly; globals make tests order-dependent and concurrency unsafe.
`init()` only for registration-style side effects, never heavy work or
failure-prone setup. Circular imports signal a missing boundary — extract
shared types to a lower package or invert with an interface. One package =
one cohesive responsibility; `util`/`common`/`helpers` packages are a smell
— name by domain concept.

## Struct design

**Functional options** for constructors with many optional settings:
```go
type Option func(*Server)
func WithTimeout(d time.Duration) Option { return func(s *Server) { s.timeout = d } }
func NewServer(addr string, opts ...Option) *Server { … }
```
Defaults valid without options (zero-value spirit). Options validate where
possible; error-returning variant when validation can fail.
**Embedding for composition:** embed to promote methods/fields
(`type LoggedStore struct { Store; log *slog.Logger }`), but embedding is
not inheritance — beware promoted methods surprising callers and ambiguous
selectors; explicit delegation when the surface must be controlled.
Struct field order: group by meaning, put mutex near guarded fields,
consider alignment only in measured hot structs. Exported fields vs methods:
export fields for plain data, methods where invariants/behaviour attach.
JSON tags explicit on wire types; separate wire DTOs from domain types when
they evolve independently.

## Memory and performance

Measure first (`go test -bench`, pprof CPU/heap, `benchstat`). Then:
preallocate slices/maps when size is known (`make([]T, 0, n)`) to avoid
growth copies; `strings.Builder` (with `Grow`) instead of concatenation in
loops; `sync.Pool` for frequent short-lived allocations — with the hard
rule: never return or retain `buf.Bytes()` from a pooled buffer past `Put`;
copy it, or let the caller pass an `io.Writer` so no copy is needed.
Avoid unnecessary pointer indirection/allocations escaping to heap
(`-gcflags='-m'` to inspect); pass large structs by pointer, small values by
value. Reuse buffers in hot paths; beware slice retention keeping huge
backing arrays alive (copy the small part you keep). Concurrency is not
parallelism and not automatically faster — benchmark worker counts.

## Tooling baseline

```bash
go build ./... && go vet ./...
go test ./... -race -count=1
go test -bench=. -benchmem -run=^$ ./...
go mod tidy && go mod verify
gofmt -l . ; goimports -w .
```
golangci-lint with a curated set: errcheck, gosimple, govet, ineffassign,
staticcheck, unused, gofmt, goimports, misspell, unconvert, unparam,
shadow (evaluate noise per codebase; pin linter version in CI). Modules:
`go.mod` Go version deliberate, dependencies minimal and updated, vendoring
only where required. `go generate` directives checked in and reproducible.

## Idiom table

| Idiom | Meaning |
|---|---|
| Accept interfaces, return structs | flexible inputs, concrete outputs |
| Errors are values | first-class, wrapped, inspected |
| Don't communicate by sharing memory | channels coordinate goroutines |
| Make the zero value useful | no mandatory initialization |
| A little copying > a little dependency | dependency discipline |
| Clear is better than clever | readability wins |
| gofmt is no one's favourite but everyone's friend | format always |
| Return early | errors first, happy path unindented |

## Anti-patterns

Ignoring errors; panic for control flow; goroutines without exit paths;
context stored in structs or `TODO()` in production paths; giant interfaces;
package-level mutable globals; `init()` doing real work; channel/mutex
mixing without a model; premature `sync.Pool`/generics/abstraction;
string concatenation in loops; retaining pooled buffer bytes; tests that
sleep instead of synchronizing; `time.Now` called deep in logic instead of
injected clock where determinism matters.

## Verification gate

`gofmt`/`goimports` clean, `go vet` + linter green, `go test -race`
passing, benchmarks recorded for hot paths, `go mod tidy` produces no diff,
goroutine profile shows no leak after shutdown test, errors wrapped with
context and checked via Is/As in tests.
