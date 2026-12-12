---
name: golang-patterns
description: Idiomatic Go for services and tools — error handling, small interfaces, context and concurrency discipline, package layout, and performance habits that matter. Use when writing, reviewing, or refactoring Go code or designing package boundaries.
---

# Go Patterns

Go rewards boring code: explicit errors, small interfaces, goroutines with
owners. Write the version a tired reviewer can verify at a glance.

## Errors are values — treat them that way

Wrap with context at each layer so the final message reads like a trail,
and keep the chain inspectable:

```go
user, err := repo.Find(ctx, id)
if err != nil {
	return fmt.Errorf("load profile %s: %w", id, err)
}
```

- `%w` preserves the chain for `errors.Is` / `errors.As`; `%v` severs it.
  Use sentinel errors (`var ErrNotFound = errors.New(...)`) for conditions
  callers branch on, typed errors when callers need fields.
- Never discard an error with `_` unless you can write the comment
  explaining why it cannot matter. Close errors on writes must be checked.
- Handle an error once: either wrap-and-return or log-and-recover, not both
  at every layer, or logs fill with duplicates of the same failure.
- Error strings: lowercase, no trailing punctuation, no "failed to" prefix
  at every layer — context nouns compose better.

## Interfaces: small, consumer-defined

Accept interfaces, return concrete structs. Define the interface in the
package that *uses* it, with only the methods that package calls:

```go
// in the billing package, not in the storage package
type invoiceStore interface {
	Save(ctx context.Context, inv Invoice) error
	ByID(ctx context.Context, id string) (Invoice, error)
}
```

One-to-three-method interfaces compose; a ten-method interface is a class
in disguise and forces every fake to implement everything. Optional
behavior via type assertion to a small interface beats widening the main
one. Make the zero value useful where you can (`sync.Mutex`,
`bytes.Buffer` are the model): a type that works without a constructor
removes a whole class of initialization bugs.

## Context and concurrency

- `context.Context` is the first parameter of anything that blocks, calls
  out, or spawns work. Never store it in a struct; pass it along. Derive
  timeouts at the call site that knows the budget:
  `ctx, cancel := context.WithTimeout(ctx, 3*time.Second); defer cancel()`.
- Every goroutine needs an owner and an exit path. Before writing `go f()`,
  answer: who waits for it, and what stops it? `errgroup` covers fan-out
  with first-error; a worker pool with a bounded job channel covers
  throughput work — unbounded goroutine-per-request is a memory incident
  waiting for traffic.
- Channels transfer ownership; mutexes protect state. Pick per problem,
  and do not mix both around the same data.
- Graceful shutdown: listen for signals, stop accepting, drain with a
  deadline, then exit. `http.Server.Shutdown(ctx)` plus a bounded wait is
  the standard shape.
- Run `go test -race ./...` in CI. A data race found by users is a
  correctness bug, not a performance quirk.

## Package layout

```
cmd/<binary>/main.go     wiring only: flags, config, construction, run
internal/<domain>/       business logic, no framework imports
internal/<adapter>/      HTTP handlers, SQL, external clients
```

Package names are short lowercase nouns, no underscores, no `util` /
`common` / `helpers` dumping grounds — name the concept (`pricing`,
`retry`, `httpx`). Avoid package-level mutable state; pass dependencies
explicitly from `main`. Constructors validate and return errors rather
than panicking on bad config.

For many optional settings, functional options keep call sites readable:

```go
srv := NewServer(addr, WithTimeout(5*time.Second), WithLogger(log))
```

Use them when options are genuinely optional and numerous; a plain config
struct is clearer when most fields are required. Embedding composes
behavior, but embedded exported types leak their whole API — embed
deliberately, not by reflex.

## Performance, in the right order

1. Measure first (`go test -bench`, `pprof`). Most Go services are bound
   by I/O, not allocations.
2. Preallocate slices/maps when the size is known: `make([]T, 0, n)`.
3. Build strings with `strings.Builder` in loops, not `+=`.
4. `sync.Pool` only for proven hot paths with large, reusable buffers —
   it complicates lifetimes and can retain memory.
5. Pass large structs by pointer when copying shows in profiles; small
   values by value for clarity.

## Tooling baseline

```bash
gofmt -l .            # must print nothing
go vet ./...
go build ./...
go test ./... -race -count=1
```

Add `golangci-lint` with a conservative set (errcheck, staticcheck, govet,
ineffassign) and pin its version in CI. Keep `go.mod` tidy and the Go
version current enough to receive security fixes.

## Verification gate

- [ ] `gofmt`, `go vet`, build, and race-enabled tests all pass
- [ ] Every error is wrapped with context or deliberately handled; no `_`
      discards without a justifying comment
- [ ] Interfaces are defined by consumers and stay small
- [ ] Every goroutine has a cancellation path and an owner that waits
- [ ] No package-level mutable state; wiring happens in `main`

## Pitfalls

- Returning a typed nil as an `error` interface — it compares non-nil and
  baffles callers. Return bare `nil`.
- Loop-variable capture in goroutines — know your Go version's semantics.
- Deferring inside a loop over many files/rows; close explicitly per
  iteration.
- `time.After` in a hot loop leaking timers; reuse a `time.Timer`.
- JSON tags forgotten on exported fields, silently changing API contracts.

## Deep reference

Read [`references/deep-patterns.md`](references/deep-patterns.md) for the full detail: decision tables, worked examples, edge cases, pitfalls, and verification steps beyond this summary.
