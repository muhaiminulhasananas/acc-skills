---
name: golang-testing
description: Go testing that earns its keep — table-driven cases, subtests, helpers, golden files, interface fakes, benchmarks, fuzzing, and coverage used as a signal rather than a target. Use when writing Go tests or adding coverage to existing code.
---

# Go Testing

Tests should describe behavior in the language of the domain, run fast
enough to execute on every save, and fail with messages that locate the
problem without a debugger.

## Table-driven by default

When cases share a shape, one table beats a dozen near-identical
functions. Name each case for its scenario; the name becomes the subtest
path you will read in failure output.

```go
func TestParsePort(t *testing.T) {
	tests := []struct {
		name    string
		input   string
		want    int
		wantErr bool
	}{
		{name: "typical", input: "8080", want: 8080},
		{name: "empty", input: "", wantErr: true},
		{name: "out of range", input: "70000", wantErr: true},
		{name: "not numeric", input: "http", wantErr: true},
	}
	for _, tc := range tests {
		t.Run(tc.name, func(t *testing.T) {
			t.Parallel()
			got, err := ParsePort(tc.input)
			if tc.wantErr {
				if err == nil {
					t.Fatalf("ParsePort(%q) = %d, want error", tc.input, got)
				}
				return
			}
			if err != nil {
				t.Fatalf("ParsePort(%q) error: %v", tc.input, err)
			}
			if got != tc.want {
				t.Errorf("ParsePort(%q) = %d, want %d", tc.input, got, tc.want)
			}
		})
	}
}
```

Failure messages follow `got X, want Y` with the inputs included. Use
`t.Fatalf` when continuing is meaningless (setup failed, unexpected
error), `t.Errorf` when later assertions still add information. Check
error identity with `errors.Is`, not string matching.

## Structure and helpers

- `t.Helper()` in every helper so failures point at the caller.
- `t.Cleanup(...)` for teardown; it runs even when the test fails.
- `t.TempDir()` for filesystem work — auto-removed, parallel-safe.
- `t.Parallel()` for independent tests; never share mutable fixtures
  across parallel tests, and remember parallel subtests resume after the
  parent returns, so parent cleanup must not free their inputs.
- Test through the public API (`package foo_test` where practical). Tests
  welded to private internals break on every refactor and prove little.
- No `time.Sleep` synchronization: poll a condition with a deadline, or
  wait on a channel. Sleeps make suites slow *and* flaky.

## Fakes over mock frameworks

Define a small interface at the consumer (see `golang-patterns`) and write
a hand-rolled fake with programmable fields. It reads like documentation,
needs no code generation, and fails in ways you control:

```go
type fakeStore struct {
	byID map[string]Invoice
	err  error
}

func (f *fakeStore) ByID(_ context.Context, id string) (Invoice, error) {
	if f.err != nil {
		return Invoice{}, f.err
	}
	inv, ok := f.byID[id]
	if !ok {
		return Invoice{}, ErrNotFound
	}
	return inv, nil
}
```

Prefer a real implementation against a throwaway database/container for
adapter code; reserve fakes for domain logic. Mocking everything tests
your mocks.

## Golden files for bulky output

For rendered reports, generated code, or serialized structures, compare
against a checked-in golden file with an `-update` flag to regenerate.
Review golden diffs like code — blindly updating goldens converts a
regression detector into a rubber stamp.

## HTTP handlers

`httptest.NewRecorder` plus `httptest.NewRequest` covers handler logic
without sockets; `httptest.NewServer` when middleware, client behavior,
or streaming matters. Assert status, headers that matter, and decoded
body — not raw JSON string equality, which breaks on field ordering.

## Benchmarks and fuzzing

```go
func BenchmarkEncode(b *testing.B) {
	payload := samplePayload()
	b.ReportAllocs()
	for b.Loop() { // Go 1.24+; older: for i := 0; i < b.N; i++
		_ = Encode(payload)
	}
}
```

Benchmark the sizes production actually sees, keep setup outside the
loop, and compare with `benchstat` over multiple runs — a single run's
delta is noise. Fuzz anything that parses untrusted input:

```go
func FuzzParsePort(f *testing.F) {
	f.Add("8080")
	f.Add("")
	f.Fuzz(func(t *testing.T, s string) {
		port, err := ParsePort(s)
		if err == nil && (port < 0 || port > 65535) {
			t.Errorf("ParsePort(%q) = %d, out of range", s, port)
		}
	})
}
```

Commit seed corpora and any crashers the fuzzer finds as regression cases.

## Coverage without superstition

```bash
go test ./... -coverprofile=cover.out -race
go tool cover -func=cover.out | tail -1
go tool cover -html=cover.out
```

Coverage finds untested branches; it does not measure assertion quality.
Chase coverage on domain logic and error paths, ignore generated code,
and treat a coverage *drop* on changed lines as a review prompt, not a
hard gate to game with assertion-free tests.

## Workflow

Write the failing test first when the behavior is clear (red), make it
pass with the simplest code (green), then refactor under the suite's
protection. For bug fixes, the regression test comes first and must fail
for the reported reason before the fix lands.

## Verification gate

- [ ] `go test ./... -race -count=1` passes; `-count=10` on anything
      timing- or concurrency-adjacent shows no flakes
- [ ] Error paths tested, not just happy paths
- [ ] Failure messages include inputs and got/want
- [ ] No sleeps, no shared mutable fixtures, no network in unit tests
- [ ] New parsers have a fuzz target; hot paths have benchmarks

## Pitfalls

- Tests that pass because they assert nothing after an early `return`.
- Table cases sharing a map/slice that one subtest mutates.
- Comparing floats with `==`; use a tolerance helper.
- `TestMain` doing heavy global setup that makes every package slow.
- Chasing 100% coverage on `main.go` wiring while domain branches go bare.

## Deep reference

Read [`references/deep-patterns.md`](references/deep-patterns.md) for the full detail: decision tables, worked examples, edge cases, pitfalls, and verification steps beyond this summary.
