---
name: e2e-testing
description: Build stable Playwright end-to-end suites — page objects, resilient locators, test isolation, configuration, CI integration, artifacts (traces/screenshots/video), and flaky-test triage. Use when writing Playwright tests, structuring page objects, or fixing flaky E2E runs.
---

# E2E Testing with Playwright

End-to-end tests prove user journeys work; they are also the slowest, flakiest layer. Keep them few, journey-shaped, and ruthlessly deterministic — push detail down to unit/integration tests.

## What belongs here

Critical journeys only: sign-up/login, core transaction (checkout, submit, publish), permission boundaries, and regressions that escaped lower layers. If a case can be proven at API/component level, it doesn't earn an E2E slot. Organise by journey (`tests/e2e/auth/`, `tests/e2e/checkout/`), with shared fixtures for auth state and seeded data.

## Locators & page objects

- Prefer user-facing locators: role + accessible name, label, placeholder, text. Test IDs where semantics genuinely don't exist. CSS/XPath structural selectors break on redesigns that didn't break behaviour.
- Page objects encapsulate *how* to interact (locators + actions like `loginAs(user)`), tests express *what* is verified. No assertions buried in page objects except state waits.
- Web-first assertions (`expect(locator).toBeVisible()`) auto-wait; fixed sleeps are flakiness with a delay. Wait for conditions, never for durations.

## Isolation & data

Each test owns its data: unique users/records created via API/fixtures, no dependence on execution order or shared mutable state. Authenticate once via storage state, reuse across tests, but test the real login journey separately. Seed through APIs/backdoors, not by clicking through setup UI — setup via UI couples every test to the setup journey.

## Configuration

Projects per browser/viewport that actually matter (not every combination), retries in CI only (a retry that passes is a flake to log, not a success to celebrate), traces/screenshots/video retained on failure, base URL and credentials from environment. Parallel workers sized to CI capacity; sharding for large suites.

## Flaky-test discipline

1. Reproduce: run the single test repeatedly/parallel to confirm.
2. Classify: timing (missing wait), data collision, environment (network/animation), or genuine intermittent bug — the last is a product finding, not a test problem.
3. Fix the cause; quarantine only with an owner and expiry, tracked visibly. A quarantined test nobody revisits is a deleted test with extra steps.
4. Track flake rate per test in CI; budget it like error budget.

Common causes: animations/transitions not settled, third-party widgets, clock/timezone assumptions, shared accounts, asserting before async UI updates, network mocks that drift from real APIs.

## CI integration

Run on PRs (smoke subset) and full suite on merge/nightly; upload artifacts on failure (trace first — it usually answers "what happened" alone); fail the build on new failures, report flakes separately. Keep runtime budgeted: a 45-minute suite will be bypassed, then deleted.

## Critical-flow extras

For payments/financial or wallet flows: test in sandbox/testnet modes, assert amounts and state transitions exactly, cover failure and abandonment paths, and never run against production money. Idempotency (double-submit, refresh mid-flow) gets explicit tests.

## Report & verification gate

Suite green in CI from clean state · failure artifacts attached and readable · flake rate within budget with quarantines owned/dated · critical journeys covered, detail pushed down · runtime within budget.

## Pitfalls

Sleep-based waiting · structural selectors · shared test data · retry-until-green hiding flakes · E2E tests for unit-testable logic · screenshots nobody opens.

## Reference

Detailed patterns, worked examples, and edge cases: [references/playwright-patterns.md](references/playwright-patterns.md).
