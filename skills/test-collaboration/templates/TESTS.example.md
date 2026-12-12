# TESTS.md — Test Registry

Index of what is protected, by what, and where the evidence lives.
Test code is the truth; this file points at it. IDs are stable forever —
retire entries, never renumber.

## Entry points

| Suite | Command | Level | Runs in CI | Typical duration |
|---|---|---|---|---|
| Unit | `npm run test:unit` | unit | yes | ~40s |
| Integration | `npm run test:int` | integration | yes | ~3m |
| E2E | `npm run test:e2e` | E2E | nightly | ~12m |

## Protected behavior

| ID | Protects | Level | Evidence | Status |
|---|---|---|---|---|
| TEST-001 | Refund cannot exceed captured amount | unit+int | `src/payments/refund.test.ts` | passing |
| TEST-002 | Checkout survives payment timeout | integration | — | **gap** (owner: payments) |
| TEST-003 | Login rate-limit locks after 5 failures | integration | `src/auth/login.test.ts` | passing |

## Bug regressions

| Bug | Regression test | ID |
|---|---|---|
| #482 discount applied twice on double-click | `src/cart/discount.test.ts` | TEST-014 |

## Contracts

| Boundary | Contract source | Verified by |
|---|---|---|
| Web ↔ API | `openapi.yaml` | schema validation in both CIs |

## Quarantined / skipped

| Test | Reason | Owner | Restore by |
|---|---|---|---|
| `checkout.e2e > 3ds redirect` | flaky in CI (network) | web team | 2026-12-31 |

## Retired

| ID | Was | Retired because |
|---|---|---|
| TEST-007 | Legacy XML export | feature removed 2026-10 |
