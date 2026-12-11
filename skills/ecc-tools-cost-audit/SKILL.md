---
name: ecc-tools-cost-audit
description: Audit an automated tool or GitHub App that is spending too much — runaway pull requests, quota bypass, free users reaching premium models, duplicate jobs, retry burn. Evidence-first: trace ingress to worker to side effects before theorising, then fix in burn order. Use when automation cost spikes, an app creates too many PRs or branches, usage limits are exceeded, or a customer reports being billed for work that produced nothing usable.
---

# Tool Cost Audit

When automation burns money, the cause is almost always structural: a
trigger that re-fires on the app's own output, a quota checked in one place
and charged in another, or expensive work done before anyone confirms the
result can be saved. This audit finds which structure is leaking, with code
evidence, before changing anything.

## Scope discipline

- Start read-only unless a fix was explicitly requested.
- Keep three ledgers separate throughout: (1) the repo-side root cause,
  (2) customer-facing billing impact, (3) product/entitlement gaps for the
  backlog. Mixing them produces refunds without fixes, or fixes without
  refunds.
- Treat app-generated branches and PRs as suspected recursion until proven
  innocent.

## Workflow

### 1. Freeze the surface
Note branch and local diff first; do not disturb unrelated in-progress work.
Name the exact surfaces in scope: webhook router, queue producer, queue
consumer, PR/branch creation, usage reservation, model routing.

### 2. Trace ingress before theorising
Start at the entrypoint. Map every path that enqueues expensive work and
which events feed it (push, pull_request, synchronize, comment, manual
re-run). The key question: can several different events converge on the same
costly job for the same underlying change?

### 3. Follow the worker to its side effects
For one queued job, list everything it can spend or create: model calls,
branches, file writes, PRs, usage increments. Flag the pattern "spends
first, persists later" — if the job can pay for analysis and then fail on
PR creation or a branch collision, that is burn with no output.

### 4. Check the four classic leaks
- **Multiplication:** is there dedupe / existing-PR reuse? Do app-owned
  branches re-enter the webhook and trigger fresh analysis of themselves?
- **Quota race:** where is quota *checked* versus where usage is *reserved*?
  Check-at-door + charge-in-worker means concurrent requests all pass.
- **Tier leakage:** can a free or capped account reach a premium model when
  premium keys happen to be configured? Follow the routing branch, not the
  pricing page.
- **Retry burn:** do deterministic failures retry? Are duplicate jobs
  possible for one event (at-least-once delivery without idempotency keys)?

### 5. Fix in burn order
If changes were requested, stop the bleeding in this order: (1) automatic
PR/branch multiplication, (2) quota bypass, (3) premium leakage,
(4) duplicate fanout and pointless retries, (5) rerun/update safety gaps.
Keep the pass to one to three direct fixes unless one root cause clearly
spans more. Quality improvements wait until burn is contained.

### 6. Prove it narrowly
Run only the tests covering the changed path. Show the leak is now blocked,
deduped, downgraded to a cheaper path, or rejected early — ideally with a
regression test that reproduces the original trigger (e.g. an event on an
app-owned branch enqueues nothing).

## Reporting

State status exactly, without inflation: changed locally / verified locally
/ pushed / deployed / still blocked. Cite file paths for every root-cause
claim. Quantify impact when data allows ("each synchronize event spawned a
full analysis; a 12-push PR day = 12 premium runs, 11 discarded").

## Pitfalls

- Wandering the whole repo before settling webhook → queue → worker.
- Inferring billing impact from code alone, or code truth from invoices.
- Claiming "fixed" after editing, before the proving test ran.
- Pushing or deploying when only an audit was asked for.

## Verification gate

Every claimed leak has a code citation and a trigger scenario; every fix has
a test or a named manual check; the three ledgers (cause, customer impact,
product gap) each appear in the report, even if one is "none found".
