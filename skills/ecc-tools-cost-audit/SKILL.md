---
name: ecc-tools-cost-audit
description: "Audit an automated tool or GitHub App that is spending too much — runaway pull requests, quota bypass, free users reaching premium models, duplicate jobs, retry burn. Evidence-first: trace ingress to worker to side effects before theorising, then fix in burn order. Use when automation cost spikes, an app creates too many PRs or branches, usage limits are exceeded, or a customer reports being billed for work that produced nothing usable."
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


## Companion skills and when to pull them in

Bounded multi-step audits crossing webhooks, queues, billing, and retries
suit `autonomous-loops`; tracing a request path into provable units suits
`agentic-engineering`; separating repo behaviour from customer-impact math
is `customer-billing-ops`; check for existing repo-local helpers with
`search-first` before writing new ones; auth/entitlement/secret surfaces
need `security-review`; rerun-safety proof is `verification-loop`; and a fix
in worker/router/billing paths earns regression tests via `tdd-workflow`.
This audit is a focused operator workflow for the sibling ECC-Tools repo and
its GitHub App — not a generic billing review and not a repo-wide code pass.
Work in that sibling repo, not the main one, and don't mutate unrelated
billing, checkout, or UI flows while tracing analysis burn.

## Ingress inventory (fill this in before theorising)

| Event | Handler | Queue type | Can it fire on app output? |
|---|---|---|---|
| push | | | |
| pull_request opened/synchronize | | | |
| comment command | | | |
| manual re-run | | | |

Start at `src/index.*` (or the real entrypoint), map *every* enqueue path,
and mark which events share a queue type. Convergence is the smell: if push,
synchronize, comment, and manual re-run all land on one expensive job, one
human action can buy several analyses.

Worker side-effect checklist for a single job — does it always end in PR
creation, branch creation, file updates, premium model calls, and a usage
increment, or can it spend and then fail before persisting output? The
second shape is burn-with-broken-output and outranks quality work.

## The five failure shapes, as decision rules

1. **One queue type for all triggers** + worker always opens a PR ⇒ analysis
   equals PR spam. Fix by splitting job kinds or making PR creation
   conditional/deduped, reusing an existing PR for the same head.
2. **Post-enqueue reservation** — quota checked at the door, charged in the
   worker ⇒ concurrent requests all pass. Reserve atomically at admission
   (or check-and-increment in one transaction), refund on early rejection.
3. **Free tier on the premium path** — routing by "key present" instead of
   entitlement ⇒ real spend even if the user never sees the premium result.
   Branch on tier first; absence of a premium key must not be the only gate.
4. **App branches re-enter the webhook** — synchronize/push/comment runs on
   app-owned branches ⇒ recursive self-analysis (priority-0). Ignore events
   whose actor/branch namespace is the app's own, and test that.
5. **Spend before persistence safety** — tokens burned, then PR creation or
   branch naming collides ⇒ cost with no shipped value. Preflight names and
   permissions before the expensive call; make retries idempotent.

Retry audit detail: deterministic failures (bad input, missing permission)
must not retry like transient ones; duplicate deliveries need an idempotency
key derived from event + head SHA. Fix order stays: multiplication → quota →
premium leakage → duplicate/retry fanout → rerun/update safety, bounded to
one to three direct fixes unless one root cause clearly spans more files.
Never claim burn is fixed until the narrow proving step reran; don't push or
deploy unasked; leave unrelated in-progress changes untouched.
