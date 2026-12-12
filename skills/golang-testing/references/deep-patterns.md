# Go testing — deep reference

Companion to SKILL.md: TDD loop, table tests, subtests/parallelism, helpers,
golden files, fakes, benchmarks, fuzzing, coverage, HTTP tests, command
reference, CI, and failure-mode catalogue.

## 1. The loop

Red → green → refactor. Write a failing test that names the behaviour, run
it and confirm it fails *for the expected reason* (assertion, not compile
error or panic in setup), write the smallest code that passes, then refactor
under the suite. For bug fixes the regression test comes first and must
reproduce the report before the fix. A placeholder `panic("not implemented")`
is an acceptable red for a brand-new signature; a test that passes before
the implementation exists proves nothing — check it.

Tests are documentation: names read as scenarios
(`TestParsePort/rejects_out_of_range`), failure messages carry inputs plus
got/want. Test behaviour through the public API (`package foo_test` where
practical); tests welded to private internals break on every refactor.

## 2. Table-driven tests

One table per behaviour family; cases share setup/assertion shape. Include
happy, boundary (0, max, empty, one-past), and error cases. Error cases
assert identity with `errors.Is`/`errors.As`, not message substrings, unless
the message is the contract.

```go
func TestParseConfig(t *testing.T) {
    tests := []struct{ name, input string; want *Config; wantErr error }{
        {name: "full", input: `{"host":"db","port":5432}`, want: &Config{Host: "db", Port: 5432}},
        {name: "empty object", input: `{}`, want: &Config{}},
        {name: "malformed", input: `{`, wantErr: ErrInvalidConfig},
        {name: "empty input", input: ``, wantErr: ErrInvalidConfig},
    }
    for _, tc := range tests {
        t.Run(tc.name, func(t *testing.T) {
            t.Parallel()
            got, err := ParseConfig(tc.input)
            if tc.wantErr != nil {
                if !errors.Is(err, tc.wantErr) { t.Fatalf("err = %v, want %v", err, tc.wantErr) }
                return
            }
            if err != nil { t.Fatalf("unexpected error: %v", err) }
            if !reflect.DeepEqual(got, tc.want) { t.Errorf("got %+v, want %+v", got, tc.want) }
        })
    }
}
```

Pitfalls: cases sharing a map/slice that one subtest mutates (build fixtures
inside the subtest or copy); positional struct literals that silently shift
when a field is added (use field names); asserting nothing after an early
`return`; comparing floats with `==` (tolerance helper); `DeepEqual` on
values with unexported/time fields (compare the fields that matter, or use
a diff helper such as `go-cmp` where already a dependency).

`t.Fatalf` when continuing is meaningless (setup failed, unexpected error,
nil where a value is required); `t.Errorf` when later assertions still add
information. Never call `t.Fatal*` from a goroutine other than the test's —
report via channel/`t.Error` (which is goroutine-safe).

## 3. Subtests, parallelism, helpers

Subtests group related flows (Create/Get/Update/Delete against a shared
fixture) and give `-run 'TestUser/Create'` targeting. `t.Parallel()` for
independent tests/subtests: they pause, resume after the parent returns —
so parent `defer`/cleanup must not free inputs parallel children still use,
and shared mutable fixtures are forbidden. (Go ≥1.22 loop variables are
per-iteration; older code needs `tc := tc` capture before `t.Parallel()`.)

Helpers call `t.Helper()` so failures point at the caller, register teardown
with `t.Cleanup` (runs even on failure, LIFO), and fail via `t.Fatalf` with
context. Generic assertion helpers are fine when they improve messages:

```go
func requireEqual[T comparable](t *testing.T, got, want T) {
    t.Helper()
    if got != want { t.Errorf("got %v, want %v", got, want) }
}
```

Filesystem: `t.TempDir()` (auto-removed, parallel-safe), write fixtures with
`os.WriteFile` 0o644. Environment: `t.Setenv` (incompatible with parallel —
it panics, by design). Time: inject a clock/`now func` rather than sleeping;
synchronize with channels or poll-with-deadline, never bare `time.Sleep`.
Randomness: seed explicitly in tests or inject the source.

`TestMain` only for genuinely global setup/teardown; heavy setup there makes
every test in the package slow and hides dependencies. Prefer per-test
fixtures; use build tags (`//go:build integration`) or `-short` checks
(`testing.Short()`) to separate slow suites.

## 4. Golden files

For bulky deterministic output (rendered reports, generated code): compare
against `testdata/<name>.golden`, regenerate behind an `-update` flag:

```go
var update = flag.Bool("update", false, "rewrite golden files")
// in test: if *update { os.WriteFile(path, got, 0o644) }
```

Review golden diffs like code — blindly updating converts a regression
detector into a rubber stamp. Normalize volatile content (timestamps, map
order, absolute paths) before comparing, or goldens flake across machines.
On mismatch, print a diff or the got/want paths, not two walls of text.

## 5. Fakes and integration boundaries

Define a small interface at the consumer, hand-roll a fake with programmable
fields/functions (e.g. `GetUserFunc`, or a map + injected error). It reads
as documentation, needs no codegen, and fails in ways you control. Generated
mocks (`mockgen`, `//go:generate …`) suit large interfaces you don't own.

Mocking everything tests your mocks: adapter code (SQL, HTTP client, queue)
gets integration tests against a throwaway real dependency (container,
`httptest.Server`, temp-dir SQLite) — schema/serialization bugs live there.
Domain logic gets fakes. Assert interactions only when the interaction *is*
the behaviour (e.g. exactly one charge call); otherwise assert outcomes.

## 6. Benchmarks

```go
func BenchmarkEncode(b *testing.B) {
    payload := samplePayload(1000)
    b.ReportAllocs()
    for b.Loop() { _ = Encode(payload) } // Go 1.24+; older: b.N loop + b.ResetTimer after setup
}
```

Rules: setup outside the timed region (`b.ResetTimer`/`b.StopTimer` for
per-iteration setup, e.g. copying a slice before sorting it — otherwise you
benchmark sorting already-sorted data); benchmark production sizes (sub-
benchmarks `size=100/1000/10000`); prevent dead-code elimination by assigning
to a package-level sink or using the result; compare with `benchstat` over
≥5 runs — a single run's delta is noise; watch `B/op` and `allocs/op`, not
only `ns/op`. String building (`+` vs `strings.Builder` vs `strings.Join`)
and slice preallocation are classic allocation benchmarks. Run:
`go test -bench=. -benchmem -run=^$ ./...`.

## 7. Fuzzing (Go 1.18+)

Fuzz anything parsing untrusted input. Seed corpus with valid, empty, and
edge inputs via `f.Add`; assert invariants, not exact outputs:

```go
func FuzzParse(f *testing.F) {
    f.Add(`{"count":1}`); f.Add(``); f.Add(`[]`)
    f.Fuzz(func(t *testing.T, s string) {
        v, err := Parse(s)
        if err != nil { return }              // invalid input may error
        out, err := Marshal(v)                // valid input must round-trip
        if err != nil { t.Fatalf("round-trip failed for %q: %v", s, err) }
        _ = out
    })
}
```

Multi-input targets assert relational properties (compare(a,a)==0,
sign(compare(a,b)) == -sign(compare(b,a))). Run
`go test -fuzz=FuzzParse -fuzztime=30s`; commit seed corpora under
`testdata/fuzz/` and every crasher the fuzzer finds as a regression case —
crashers replay automatically in normal `go test`.

## 8. Coverage without superstition

```bash
go test -cover ./...
go test -coverprofile=cover.out ./... && go tool cover -func=cover.out
go tool cover -html=cover.out
go test -race -coverprofile=cover.out ./...
```

Targets as guidance, not gates to game: critical business logic ~100% of
branches that matter, public APIs 90%+, general code 80%+, generated code
excluded (filter it from the profile rather than writing tests for it).
Coverage finds untested branches; it does not measure assertion quality —
a coverage *drop on changed lines* is the useful review signal. Chasing
100% on `main.go` wiring while domain error paths go bare is the classic
inversion.

## 9. HTTP handler tests

`httptest.NewRequest` + `httptest.NewRecorder` for handler logic;
`httptest.NewServer` when middleware, client behaviour, or streaming
matters. Table-drive method/path/body → status + decoded body; assert
headers that matter (Content-Type, Location, cache). Decode JSON and compare
structures — raw string equality breaks on field ordering/whitespace. Test
auth failures, malformed bodies, and oversized payloads, not only 200s.
Close `resp.Body` when using a real server.

## 10. Command reference

```bash
go test ./...                          # all
go test -v -run 'TestUser/Create' ./...  # one subtest
go test -race ./...                    # data races (CI default)
go test -count=1 ./...                 # bypass cache; -count=10 hunts flakes
go test -short ./...                   # skip long suites
go test -timeout 60s ./...             # hang guard (default 10m)
go test -bench=. -benchmem -run=^$ ./...
go test -fuzz=FuzzParse -fuzztime=30s ./pkg
go vet ./...                           # printf/lock-copy/etc. checks
```

Flaky test policy: fix or quarantine-with-owner-and-date immediately; a
suite people re-run until green trains everyone to ignore red.

## 11. CI shape

```yaml
steps:
  - uses: actions/checkout@v4
  - uses: actions/setup-go@v5
    with: { go-version: '1.22', cache: true }
  - run: go vet ./...
  - run: go test -race -coverprofile=cover.out ./...
  - name: Coverage floor (changed-code signal, not a game)
    run: go tool cover -func=cover.out | awk '/^total:/ {gsub("%","",$3); if ($3 < 80) exit 1}'
```

Pin the Go version to `go.mod`'s; cache modules; upload coverage as an
artifact. Benchmarks/fuzzing run on a schedule, not per-PR, with results
compared against a stored baseline.

## 12. Do / don't summary

Do: behaviour names, table cases, `t.Helper`, `t.Cleanup`, parallel where
independent, error-path coverage, fuzz parsers, benchmark hot paths.
Don't: sleep-sync, mock everything, test privates directly, share mutable
fixtures across parallel tests, ignore flakes, assert on log text or other
implementation echoes.
