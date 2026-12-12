# Operator approval loop: workflow, gates, delivery, invariants

Use when an agent drafts outbound messages (customers, suppliers,
investors, partners) that a human must approve, reject, or steer before
sending, and you need an audit trail linking each sent message to the
exact approved draft. Failure modes this prevents: a stale approval
releasing a rewritten draft, two workers sending the same message, drafts
re-asking counterparties for facts the ledger already holds.

## Objects

| Object | Meaning |
|---|---|
| Obligation | One thing owed to a counterparty. Status: `drafted` → `approved`/`rejected` → `sent`. Carries direction, counterparty, channel, `updated_at` epoch |
| Draft | Sidecar row: exact draft text, sha256 of text, origin coordinates (platform, channel, thread, user), priority P0–P3. One per obligation, replaced on re-file |
| Decision | Operator approve/reject with operator id, nonce, and the draft epoch it was made against |
| Approval snapshot | Immutable text/hash/epoch/destination recorded by the authorised decision writer. No snapshot → no dispatch |
| Claim | Durable reservation with random token and state; at most one active claim per obligation |
| Delivery | Ledger row proving one send/notice for one (obligation, decision) pair |

Epoch discipline is the core idea: every re-file bumps the obligation's
epoch, and a decision is valid only for the epoch it saw. Approving draft
v3 can never release draft v4, even if v4 differs by one comma.

## Filing a draft

1. Upsert the obligation on (counterparty, channel, direction) among open
   obligations — filing twice for the same pair yields one obligation,
   two epochs, not two obligations racing.
2. Run the baseline gate (below) before bothering the operator.
3. Store draft text + sha256 + origin coordinates + priority; bump epoch;
   status `drafted`.
4. Send the filing notice only to configured, verified internal ops
   destinations. The origin (where the request came from) is not
   automatically a safe notice target; an unknown/unverified origin stays
   quiet, and an unavailable internal destination falls back to a
   configured secondary, never to the counterparty.

## Baseline gate: don't ask what the ledger already knows

Before filing, check existing records for facts that make the draft
unnecessary or wrong:

- Signed/delivered contract on record for this counterparty/purpose:
  refuse the filing, citing the evidence (record id/date), so the agent
  does not re-ask for a signature already obtained.
- Operator override `force_despite_signed_contract` lets a filing through
  deliberately; the override is recorded on the draft context.
- Gate service unreachable: filing proceeds (availability over strictness
  for *drafting* — nothing sends without approval anyway) and the context
  is stamped `baseline_unchecked` so the operator sees the gap.
- When facts are available, attach the freshest few to the draft context
  (last contact, open amounts, prior commitments) so the operator decides
  with the ledger's knowledge in view.

## Deciding

- Approve/reject records operator id, nonce (idempotency: a double-tapped
  approve button records one decision), epoch decided against, timestamp.
- Approval writes the immutable snapshot (exact text, hash, epoch,
  destination) in the same transaction; dispatch later reads only the
  snapshot, never the mutable draft row.
- Reject/steer: obligation returns for re-drafting; steering notes attach
  to context; re-file bumps epoch, invalidating prior decisions.
- Optional time-boxed auto-approval: low-priority drafts auto-approve
  after a TTL only if the epoch/text are unchanged since filing — the
  timer binds to (epoch, hash), so auto-ttl never fires against text the
  operator has since re-filed. Restrict to pre-approved categories;
  anything contractual/financial stays manual.

## Delivering: one attempt, provable outcome

Claim states:

| Claim state | Allowed next states |
|---|---|
| claimed | dispatching, or cancelled before dispatch |
| dispatching | delivered, or unknown |
| unknown | delivered via trusted reconciliation only |
| delivered, cancelled | terminal; decision key cannot be reused |

Protocol: worker claims (unique active claim per obligation — losers
never attempt transport), verifies snapshot hash/epoch/destination match
the decision, marks dispatching, sends via transport, then completes:
receipt + `sent` status in one transaction. If the send outcome is
unknown (timeout after dispatch, crash mid-send), mark `unknown` and
stop: no automatic retry, ever — a duplicate customer message is worse
than a delayed one. Reconciliation uses trusted evidence (provider
message id lookup, delivery webhook) to move unknown → delivered, or a
human decides to re-draft as a new obligation. Failed receipt persistence
after a successful send also blocks retry; reconcile, don't resend.

Signal linkage: delivery receipts, replies, and bounces link back to
(obligation, decision, claim token) so the audit chain reads:
draft epoch → decision → snapshot → claim → receipt → counterparty reply.

Delivery footer (internal channels): when the "send" target is an
internal channel, append a footer identifying obligation id, epoch, and
approver, so internal readers can trace provenance without ledger access.
External counterparty messages carry no internal metadata.

## Invariants to test

- Same (counterparty, channel) filed twice → one obligation, two epochs.
- Decision with stale epoch → never produces a delivery row.
- Two concurrent claimants → one dispatch permission; losers never call
  transport.
- Unknown outcome / failed receipt persistence → no automatic retry path.
- Successful completion records receipt + sent status atomically.
- Altered epoch/text/hash/destination cannot acquire or begin a claim.
- Active claim blocks re-file; only pre-dispatch cancellation releases it.
- Gate unavailable stamps the marker; gate signed-contract refuses
  without force flag.
- Auto-ttl never fires against re-filed text.
- Filing notices go only to verified internal destinations.

## Worked examples

**File a draft**: agent drafts a payment reminder; gate finds no signed
contract issue, attaches last-payment fact; notice to ops channel with
epoch 1 hash; operator approves; snapshot written; worker claims,
dispatches, receipt stored; obligation `sent`.

**Re-file after a steer**: operator rejects with "softer tone, mention
the March call"; agent re-files epoch 2; the epoch-1 approval (if a race
produced one) cannot dispatch epoch-2 text; operator approves epoch 2.

**Gate refusal**: agent drafts "please sign the MSA"; gate finds signed
MSA on record; filing refused with evidence reference; agent reports to
operator instead of emailing the counterparty a redundant request.
