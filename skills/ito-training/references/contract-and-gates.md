# Itô training: availability boundary and future contract

## Status today: fail closed

Managed training on Itô bookings is **not available**. The bridge exposes
only `login`, `logout`, `auth`, `find`, `status`, and explicitly gated
`evals`. There is no `train` verb; the canonical CLI's `run` verb and the
desk `training-run` backend are scaffolds. The locally enforceable guarantee:
`train` is rejected before the credential-bearing canonical client is even
resolved or spawned.

Consequences for behaviour:

- Stop before authentication or any command invocation. Report the missing
  capability and hand back to the originating agent/user.
- Never substitute a local trainer, an SSH helper, a browser workflow, or a
  purchase endpoint and present it as managed training. (If the user
  separately asks to run their own framework on their own nodes, that is a
  different, explicitly-labelled task — not this skill fulfilling a booking.)
- This skill never runs a trainer, scheduler, or data pipeline of its own,
  and never books, reserves, or spends. It chains off a *completed* booking
  made by the compute skill.

## Entitlement: what counts as proof

When training ships, gate one is a server-verified completed booking.
Not proof: harness/agent memory, an RFQ, a quote, node IPs, SSH access, a
login, or an API key. The backend must return fresh eligibility bound to
account + booking + GPU topology + region + fabric + term. Expired, revoked,
mismatched, incomplete, or already-released bookings fail closed *before*
confirmation is even requested.

Decision table:

| Evidence presented | Eligible? | Action |
|---|---|---|
| Fresh backend eligibility for this booking/account | yes | proceed to manifest review |
| Booking confirmation email / quote / RFQ | no | ask backend; do not proceed on paper |
| SSH works on the nodes | no | access ≠ entitlement |
| Booking expired yesterday, checkpoints exist | no | fail closed; checkpoint retrieval is a separate authorised action |
| Eligibility for a different region/topology | no | mismatch fails closed |

## Future CLI shape (contract, not a live command)

```sh
ecc ito train \
  --booking <server-verified-booking-id> \
  --manifest <absolute-reviewed-json-file> \
  --confirmation-ref <opaque-non-authorizing-reference> \
  --idempotency-key <stable-retry-key> \
  --json
```

Manifest contents (reviewed, immutable): model size and revision; data
references with decontamination provenance; training target; post-training
recipe; budget ceiling in USD; checkpoint policy; maximum incremental cost.
Forbidden in arguments, manifest, logs, MCP results, and chat: raw API keys,
SSH keys, node passwords, bearer tokens, dataset credentials.

Manifest file handling, all fail-closed: canonicalise the path; reject
symlinks; open a regular file without following links; require appropriate
ownership and restrictive permissions; enforce a bounded size; hash the bytes
from the opened descriptor; the digest must exactly equal the digest bound
into the confirmation before any workload mutation. Path swap, digest
mismatch, oversized or unsafely-mutable file → stop.

Worked edge case: user edits the manifest after confirming (raises the budget
ceiling). Digest no longer matches the confirmation → the run must not start;
a fresh confirmation bound to the new digest and cost is required. "Same
file, small change" is exactly the attack/accident this gate exists for.

## API response contract

The canonical API — not the skill — owns workload creation and returns
structured JSON: `ok`, `live_api_contacted`, `notice`, and either `data` or
`error`. Training `data` carries stable booking, run, manifest, and
idempotency IDs plus a state enum. Errors carry a stable code and a safe
message with no secrets. `live_api_contacted: false` must be reported as
such — never narrate a scaffold response as a live run.

## Five gates before workload creation

1. Fresh entitlement/eligibility from the canonical backend.
2. Reviewable immutable manifest + deterministic digest.
3. Separate single-use confirmation bound to account, action, manifest, and
   cost, short expiry, replay protection. CLI carries only an opaque
   non-authorising reference; the server resolves and consumes the bearer
   credential out of band.
4. Caller-supplied idempotency key reserved atomically with the run.
5. Server-side validation: fabric, capacity, data policy, checkpoint
   storage, and cost including the manifest budget ceiling.

Authentication is identity, not workload authority: login/API key/quote/
booking never substitutes for the training confirmation. Inspection and plan
generation must not create a workload. Cancel and cleanup are separate
mutations with their own scoped confirmation and idempotency boundaries.

## Lifecycle and recovery requirements

Production surface is incomplete until the same canonical client exposes
tenant-scoped status, logs, metrics, checkpoint listing, cancel, and cleanup
— each with bounded connect and overall timeouts, revocation-aware errors,
structured output. After an ambiguous transport failure, query status by
idempotency key before retrying; never create a second run because the first
response was lost. A revoked credential stops polling and returns control
without auto-starting login. Report stage gates honestly; never override a
failed eval gate. Cleanup is observable and must not release or modify the
underlying booking unless that separate economic action was explicitly
authorised.

## Proposed backend stages (future, Layer 0.3 — not existing code)

1. **Data prep** — manifest, dedup, decontamination against the eval suite;
   a 150M-parameter ladder decision job as the cheap pre-check for custom data.
2. **Parallelism and precision** — chosen from model size, node count,
   fabric; wasteful combinations refused rather than run slowly.
3. **Checkpointing/fault tolerance** — async DCP, torchft; detect failure
   < 10 min, resume < 15 min. Loss-spike restart is proposed and human-gated.
4. **Curriculum and eval gates** — staged pretrain / mid-train /
   long-context / post-training, each with a fixed eval battery; a failed
   gate stops the run.
5. **Post-training** — SFT → DPO → RLVR (GRPO with DAPO stability fixes),
   trainer/rollout separation with bounded staleness.

Desk telemetry (goodput, interruption rate, checkpoint bandwidth) exists so
training blocks are priced honestly. Until every gate and lifecycle operation
above exists in the canonical runtime, this skill remains a fail-closed
availability check and documentation handoff — verify by checking the
bridge's verb list, not by attempting a run.
