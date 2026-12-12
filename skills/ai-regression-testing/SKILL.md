---
name: ai-regression-testing
description: Catch the regressions AI-assisted development systematically creates — especially when the same model writes and reviews the code — by testing API contracts in sandbox/mock mode, asserting response shapes, and turning every found bug into a permanent test. Use after agent-written changes to APIs or stateful UI, when a bug was just fixed, or when sandbox and production paths can drift apart.
---

# AI Regression Testing

When the same model writes code and reviews it, both steps share the same
assumptions — so self-review ratifies its own blind spots. The fix isn't
"review harder"; it's mechanical tests aimed exactly where AI-written code
regresses. A test has no blind spot in common with the author.

## The Signature Failure

A field is added to an API response but not to the database SELECT, so it's
always `undefined`. Review misses it. Fixed in production path, forgotten
in the sandbox/mock path. Review misses it again. A shape-asserting test
catches it on the first run, forever. That pattern — **parallel paths
drifting apart** (sandbox vs production, feature-flag on vs off, v1 vs v2)
— is the single most common AI-introduced regression, followed by:

- **SELECT/projection omission:** response promises a field the query
  never fetched.
- **Error-state leakage:** error set, but stale data from the previous
  view/tab still displayed.
- **Optimistic update without rollback:** UI removes the item, API fails,
  item is gone on screen but alive in the database.
- **Type casts masking nulls:** `as Type` silences the compiler while the
  runtime value is missing.

## Strategy: Test Where Bugs Were Found

Don't chase coverage percentages. Aim tests at demonstrated weakness:

- Bug found in `/api/user/profile` → permanent test for that endpoint's shape.
- Bug found in messages list → test for that contract.
- No bug ever in notifications → no test yet; spend effort where it pays.

Why this works: AI mistakes repeat by category, bugs cluster in complex
areas (auth, multi-path logic, state), and once a regression has a test it
cannot silently return. The suite grows organically with real failures —
every test in it has earned its place.

## Sandbox-Mode API Testing

Most AI-friendly codebases have a sandbox/mock mode. That's the key to
fast, database-free contract tests: force sandbox mode in test setup,
import the route handler directly, call it with a constructed request,
assert on status + response shape.

```ts
// setup: force sandbox, blank real credentials so tests can't hit prod
process.env.SANDBOX_MODE = "true";
process.env.DATABASE_URL = "";

const REQUIRED_FIELDS = ["id", "email", "full_name", "role",
                         "notification_settings"]; // ← added after the bug

it("profile returns every required field (regression: missing settings)", async () => {
  const res = await GET(makeRequest("/api/user/profile"));
  const body = await res.json();
  expect(res.status).toBe(200);
  for (const f of REQUIRED_FIELDS) expect(body.data).toHaveProperty(f);
  const ns = body.data.notification_settings;
  expect(ns === null || typeof ns === "object").toBe(true); // present, not undefined
});
```

Principles:

- **Assert the contract, not the implementation:** fields present, types
  sane, `undefined` never acceptable where `null` is the contract.
- **Parity tests:** sandbox responses must have the same shape as
  production. If a field exists in one path, the test demands it in both.
- **Name tests after the bug** they prevent ("BUG-R1 regression") so future
  readers know why they exist and don't delete them as redundant.
- **Keep the suite fast** (sandbox mode, no DB, no network) so it runs on
  every change, not just in CI. A slow suite gets skipped, and a skipped
  suite catches nothing.

Adapt the harness to your stack (Vitest/Jest + route handlers, pytest +
test client, etc.); the shape-assertion discipline is the portable part.

## The Bug-Check Workflow

Order matters — machines first, judgment second:

1. **Run tests.** Failure = highest-priority bug, reported before any
   review commentary.
2. **Run build/typecheck.** Type errors are bugs, not noise.
3. **Then AI/human review**, briefed on the known blind spots: parallel-
   path consistency, response shape vs frontend expectations, projection
   completeness, error cleanup, optimistic-update rollback.
4. **For every bug fixed, add its regression test** — ideally written
   first, watched failing, then fixed. A fix without a test is a loan
   against future debugging time.

Wire this as a team command/checklist so it happens the same way every
time, not when someone remembers.

## Writing the Test at Fix Time

- Reproduce first: the test must fail on the buggy code. A test written
  after the fix that never failed proves nothing.
- Assert the *observable* contract (response shape, UI state after error,
  rollback restoring the list), not internal call counts.
- Include the parallel path: if the bug was in production, test sandbox
  shape too, and vice versa.
- For rollback bugs, simulate API failure and assert prior state returns.

## Verification Gate

Done when: the new test fails without the fix and passes with it (both
demonstrated); the full suite + build run green; sandbox/production shape
parity is asserted for touched endpoints; and the test name or comment
records which bug it guards.

## Pitfalls

- Trusting AI self-review as a substitute for running tests.
- Skipping sandbox-path tests because "it's only mock data" — that's the
  path that drifts.
- Writing tests for code that has never failed while known-buggy areas
  stay bare.
- Integration tests where a fast contract test suffices.
- Deleting "redundant" regression tests whose bug nobody remembers —
  that's what the bug-named titles prevent.

## Deep-dive references

- `references/patterns-and-setup.md`
