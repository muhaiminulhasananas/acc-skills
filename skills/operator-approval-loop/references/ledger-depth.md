# Operator approval loop depth: objects, gates, claims, invariants

## Detail checklist (all must be handled)

1. Use when: agent drafts to customers/suppliers/investors/partners and a
   human approves/rejects/steers before send; audit must link sent message
   to exact draft, approving operator, decision time; stale approvals or
   double delivery have bitten; drafts re-ask facts the ledger holds.
2. Objects: Obligation (drafted→approved/rejected→sent; direction,
   counterparty, channel, `updated_at` epoch), Draft sidecar (exact text,
   sha256, origin platform/channel/thread/user, priority P0–P3, one per
   obligation, replaced on re-file), Decision (operator id, nonce, draft
   epoch), Approval snapshot (immutable text/hash/epoch/destination from
   the already-authorized decision writer; missing snapshot = no dispatch),
   Claim (random token, state, ≤1 active per obligation), Delivery (one
   send/notice per obligation+decision pair).
3. Filing: input cleaning, baseline gate, hashing, epoch-rotating upsert,
   internal-only receipt routing (below).
4. Baseline gate outcomes: signed-contract refusal, stamped override,
   stamped unavailable, baseline-facts digest.
5. Deciding: panel lists `drafted` + `we_owe_them`; decision + status flip
   + snapshot in one transaction; stale epoch releases nothing.
6. Delivering: claim → begin-dispatch → complete/mark-unknown/reconcile;
   one automatic attempt per decision, never exactly-once promises.
7. Optional time-boxed auto-approval; signal linkage for latency/SLA.
8. Invariants tested with temp DBs, separate connections, simulated
   attempt counter — no provider, no real message.

## Filing in detail

Clean inputs first: strip control characters, collapse whitespace in
single-line fields, enforce length caps (draft, summary, context,
counterparty); empty/oversized refused, never silently truncated. Hash the
draft (sha256); hash prefix goes in the summary so the panel shows which
text it approves. Upsert on (counterparty, channel): an open drafted
obligation there gets its sidecar replaced and `updated_at` advanced — that
advance is epoch rotation, orphaning decisions keyed to the old epoch;
otherwise insert new `drafted`. Receipts route only to a configured,
verified internal ops destination (acknowledge at origin only if origin is
that destination). Never-silent means internal reporting, not an automatic
external reply: hashes, approval status, operator identity, workflow
metadata stay out of counterparty-visible channels; unknown/unclassified
origins stay quiet; a DM is not automatically internal. No verified
internal destination → receipt stays in internal tool result/operator
surface, never external fallback; an outsider-exposed tool result is not an
internal surface. Filing authorizes no external response; any permitted
clarifying/neutral reply is a separate outbound decision under existing
mention/channel/draft-only/frozen/never constraints and discloses no
approval metadata.

Baseline gate queries the counterparty's current truth (temporal ledger,
contract store, CRM) before filing: signed/delivered contract → refuse with
evidence + recommendation (asking specs after signing is the failure this
prevents); `force_despite_signed_contract` override stamps
`[BASELINE_OVERRIDE_SIGNED_CONTRACT]` into context; gate unreachable →
proceed stamped `[BASELINE_CHECK_UNAVAILABLE]` so the panel sees the guard
was off — failures never silently disable it; available facts attach as a
`[BASELINE FACTS: …]` digest of the freshest few.

## Deciding and snapshots

Approve/reject writes the decision carrying `draft_updated_ts` epoch and
flips status atomically. For an already-authorized approve, the same
transaction inserts the immutable snapshot: decision + obligation ids,
epoch, exact text + SHA-256, platform/channel/thread, kind `draft_sent`.
The reference never authenticates an operator or manufactures a decision;
automatic-approval policy is neither enabled nor expanded by it. Legacy
decisions without snapshots need explicit reconciliation or fresh approval
— never backfill permission from the mutable current draft. Rejected and
legacy sidecar-less rows never enter the send path; report internally for
manual handling. Internal footer shape: `approved by <operator> · receipt
<decision_id> · draft sha256 <prefix>` — internal only; never append
workflow metadata to approved external text.

## Delivery claims in detail

Discovery of bound approved drafts is not permission. `claim()` opens its
own `BEGIN IMMEDIATE`, validates approved epoch, exact text, computed
SHA-256, full destination against the snapshot, inserts the unique claim,
returns token; conflict stops the worker pre-transport; completed receipts
cannot re-claim. `begin_dispatch()` revalidates and CASes claimed→
dispatching by token; only the winner receives exact `draft_text` +
destination after commit — never regenerate text, reread mutable sidecars
for transport, or reuse payload for another attempt. Nested caller
transactions refused; no DB transaction stays open across transport.
`complete()` atomically records delivery coordinate, marks delivered, flips
obligation to `sent`; identical completion is a no-op, conflicting
coordinates fail; receipt UNIQUE deduplicates records, not external
effects. Exceptions/timeouts/worker death after begin-dispatch/failed
receipt persistence → blocked attempt, `mark_unknown()`; unknown claims
never expire, reopen, auto-retry, or let another decision bypass; trusted
`reconcile()` needs confirmed coordinate + evidence (module does not verify
evidence); absent receipt ≠ proof of non-delivery. Guarantee: one automatic
dispatch attempt per approved decision. Crash after begin-dispatch before
transport can mean zero sends + held claim; releasing unknown for retry
would need executor fencing + provider semantics — deliberately absent.

| Claim state | Next |
|---|---|
| claimed | dispatching, or cancelled pre-dispatch |
| dispatching | delivered or unknown |
| unknown | delivered via trusted reconciliation only |
| delivered/cancelled | terminal; decision key unreusable |

Active claims freeze obligation/draft/decision writes via DB guards
(including replacements and `INSERT OR REPLACE` paths); snapshots/claims
cannot be erased; cancel claimed with token before re-filing (stale token
then grants nothing); after dispatch begins, edits/revocation wait for
reconciliation. All writers enable foreign keys + recursive triggers and
honor schema guards; admin tampering is outside the model. The module
grants dispatch permission, never calls transport, applies no schema/
migrations — use a DB initialized from the SQL fixture; Python 3.11+,
stdlib only.

Schema guards worth replicating: unique drafted obligation per
(counterparty, channel) independent of claim uniqueness (pre-existing
duplicates fail schema application — stop and reconcile explicitly, never
auto-delete/merge/restatus on upgrade); unique active claim per obligation;
snapshot/claim/receipt immutability triggers; freeze triggers on
obligations/drafts/decisions during active claims; claimed receipts
immutable while legacy unclaimed receipts stay readable/importable and
cannot be claimed.

## Auto-approval, signal linkage, examples

`auto_send_after` (epoch seconds): sweep approves expired undecided drafts
as operator `auto-ttl`, delivery via normal path. Operator always wins
(status flips first); re-file rotates epoch and moves/clears deadline;
sweep re-checks status+epoch inside the write transaction (race = no-op).
No deadline = hard-gated forever. `signal_obligation_id` links a draft to
the inbound obligation it answers — the only truthful latency link, and the
SLA scan treats that inbound item as answered; reject filings referencing
nonexistent rows.

Examples: file → `{obligation_id, draft_sha256, refiled: false}`, internal
notice "Draft filed for approval (P1, sha …). Waiting on operator.",
counterparty channel sees nothing. Steer + re-file → `refiled: true`, new
hash/epoch, old-panel approve ignored. Gate refusal names the signed
contract evidence, date, recommendation, and the force flag for genuinely
new threads.

## Invariants to test (all)

Receipts internal-only; unknown origin quiet; no external fallback; same
(counterparty, channel) twice = one obligation, two epochs; stale-epoch
decision yields no delivery; concurrent claimants → one dispatch, losers
never transport; unknown/failed-persistence never auto-retries; completion
records receipt + sent atomically; altered epoch/text/hash/destination
cannot claim or begin; active claim blocks re-file, only pre-dispatch
cancel releases; gate unavailable stamps, gate signed refuses without
force; auto-ttl never fires on re-filed text.
