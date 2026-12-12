---
name: operator-approval-loop
description: Human-approval contract for agent-drafted outbound messages — drafts filed as obligations with content hashes, decisions bound to the exact draft epoch and text, internal-only filing notices, a pre-draft baseline gate, and single-claim delivery with receipts and no auto-retry on unknown outcomes. Use when an agent drafts messages to external counterparties that a human must approve, reject, or steer before sending.
---

# Operator approval loop for outbound drafts

An agent that messages customers, suppliers, or partners on its own judgment
will eventually send the wrong text to the wrong party. This contract makes
three things provable: a human approved *this exact text*, it was sent *at
most once per approval*, and the internal team can audit both. The price is
discipline about epochs, snapshots, and unknown outcomes.

## Core objects

- **Obligation** — one thing owed to a counterparty; status flows
  `drafted → approved|rejected → sent`. Carries counterparty, channel,
  direction, and an `updated_at` epoch that advances on every re-file.
- **Draft** — the exact text plus its SHA-256, origin coordinates (platform,
  channel, thread), priority, and optional auto-send deadline. One per
  obligation; replaced on re-file.
- **Decision** — an operator's approve/reject, recorded with operator id and
  the draft epoch it was made against.
- **Approval snapshot** — immutable copy of text, hash, epoch, and
  destination written in the same transaction as an authorized approval.
  Dispatch trusts the snapshot, never the mutable draft row.
- **Claim** — a durable, token-bearing reservation; at most one active claim
  per obligation, which is what stops two workers sending twice.
- **Delivery receipt** — ledger row tying one (obligation, decision) pair to
  the coordinate where the message landed (message id, email id, thread ts).

## Filing a draft

1. Validate inputs: strip control characters, cap field lengths, refuse
   empty/oversized values rather than truncating silently.
2. Run the **baseline gate** (below); it may refuse the filing.
3. Hash the text; show a hash prefix in the approval panel so the operator
   can see which text they are approving.
4. Upsert: if an open drafted obligation exists for the same
   (counterparty, channel), replace the draft and advance the epoch — this
   rotation is what invalidates approvals clicked against the old text.
   Otherwise create a new obligation.
5. Notify only a configured, verified **internal** ops destination. The
   counterparty-visible channel gets no filing notice, and workflow metadata
   (hashes, operator identity, approval state) never appears there. An
   unknown origin stays quiet; a DM is not automatically internal. If no
   verified internal destination exists, the receipt lives on the internal
   operator surface — never fall back to an external channel.

Filing is not permission to say anything externally, not even a neutral
acknowledgment; that is a separate outbound decision under the same rules.

## Baseline gate: don't ask what the ledger already knows

Before filing, check the current baseline for the counterparty (contract
store, CRM, temporal ledger):

- A signed/delivered contract on record → refuse, with the evidence and a
  recommendation. Drafting "could you confirm specs?" after signing is the
  exact embarrassment this prevents.
- An explicit operator override may force the filing, and the override is
  stamped into the draft context where the panel can see it.
- If the gate service is unreachable, filing may proceed but the context is
  stamped `BASELINE_CHECK_UNAVAILABLE` — a disabled guard must be visible,
  never silent.
- When facts exist, attach a short digest of the freshest ones so the draft
  is written against current truth.

## Deciding

The panel lists drafted, we-owe-them obligations. Approve/reject writes the
decision (with epoch) and flips status in one transaction; approval also
writes the immutable snapshot in that transaction. A decision whose epoch
does not match the current draft is stale and releases nothing. Only an
already-authorized decision writer creates snapshots — the delivery machinery
never authenticates operators or manufactures approvals, and legacy decisions
without snapshots need explicit reconciliation or fresh approval, never a
backfill from today's mutable draft.

Optional time-boxed auto-approval: a draft may carry a deadline after which a
sweep approves it as `auto-ttl`. Operator action always wins the race (the
sweep re-checks status and epoch inside its write transaction), re-filing
moves/clears the deadline, and drafts without a deadline stay hard-gated
forever. Enable this only where the risk of an unreviewed send is genuinely
lower than the risk of silence.

## Delivering: one attempt, provable outcome

1. **Claim.** A worker atomically validates the snapshot (epoch, exact text,
   recomputed hash, full destination) and inserts a unique claim. Losers of
   the race stop before any transport. Discovery of approved drafts is not
   permission; the claim is.
2. **Begin dispatch.** The claim transitions `claimed → dispatching` by token;
   only the winning caller receives the exact snapshot text and destination,
   after commit. Never regenerate text, never re-read the mutable draft for
   transport, never hold a DB transaction open across the send.
3. **Complete.** A confirmed success records the delivery coordinate, marks
   the claim delivered, and flips the obligation to `sent`, atomically.
   Repeating the identical completion is a no-op; a conflicting coordinate
   is an error.
4. **Unknown.** Timeout, crash after dispatch began, or failed receipt
   persistence leaves the claim `unknown`: it never expires, never
   auto-retries, and blocks bypass via a new decision. Only trusted
   reconciliation with confirmed evidence (e.g. the message id found in the
   channel) resolves it. An absent receipt is not proof of non-delivery.

Be honest about the guarantee: **one automatic dispatch attempt per approved
decision**, not exactly-once delivery. A crash between dispatch-begin and
transport can mean zero sends and a held claim — that is the safe side to
err on, because the alternative is double-sending to a counterparty.

While a claim is active, freeze edits to obligation/draft/decision; cancel a
not-yet-dispatched claim by token to release the hold. After dispatch begins,
edits and revocation wait for reconciliation — you cannot recall an in-flight
message by editing a row.

## Audit and testing invariants

- Same (counterparty, channel) filed twice → one obligation, two epochs;
  stale-epoch decisions never produce a delivery.
- Two concurrent claimants → one dispatch; the loser never touches transport.
- Altered text/hash/epoch/destination cannot claim or begin dispatch.
- Unknown outcomes never enable automatic retry.
- Filing notices reach verified internal destinations only.
- Baseline gate: signed → refused without override; unavailable → stamped.
- Auto-ttl never fires on text re-filed after the deadline was set.

Test with temporary databases, separate connections racing claims, and a
simulated transport counter — never against a real counterparty.

## Pitfalls

- Approving "the draft" instead of an epoch-bound snapshot of exact text.
- Retrying after a timeout because "it probably didn't send".
- Leaking approval metadata into the counterparty channel.
- Treating a unique receipt row as proof the external send happened once —
  it deduplicates records, not side effects.
- Letting the delivery worker also create approvals (separation of duties is
  the point).

## Reference files

Load the reference that matches the sub-task; the main skill above is the map, these carry the depth.

- `references/approval_claims.py`
- `references/ledger-schema.sql`
- `references/workflow-and-invariants.md`

Deep dive: [references/ledger-depth.md](references/ledger-depth.md) — objects, gates, delivery claims, invariants.
