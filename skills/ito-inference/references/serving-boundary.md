# Itô Inference — Serving Boundary and Future Contract

Depth reference: why this skill currently stops, what entitlement will mean,
the future CLI/API contract, confirmation gates, lifecycle requirements, and
the proposed backend stages. This is the sole canonical skill for inference
serving on Itô compute: requests naming `ito-serve` route here, and no second
`ito-serve` skill should be created or installed. Aliases: `ito-serve`,
`hosted-open-weights`. Status: scaffold. The agent never SSHes to nodes,
downloads weights, launches an engine, exposes an endpoint, books, reserves,
or spends.

## 1. Current production boundary: unavailable, fail closed

Managed serving is **unavailable today**. The bridge exposes only `login`,
`auth`, `find`, `status`, and explicitly gated `evals`; there is no `serve`
verb. The canonical runtime documents `inference` only as an unsupported
compatibility probe, which this skill neither invokes nor depends on. The MCP
surface exposes only auth, find, and status (note: narrower than the compute
skill's MCP, which also has accept). The locally enforceable guarantee:
`serve` is rejected **before** resolving or spawning the credential-bearing
canonical client — so even attempting it touches no credentials.

Therefore: stop before authentication or any command invocation, report the
missing capability, and return to the originating agent/user. Never substitute
a local runner, SSH helper, browser workflow, purchase endpoint, or an
untracked local `ito-serve` draft. A helpful-sounding workaround here would
misrepresent an unsupported, unentitled workload as a product feature.

Typical requests and the correct response:
- "Give me an OpenAI-compatible endpoint on my booking" → serving unavailable;
  offer `status` on the booking via ito-compute instead.
- "Host Kimi / serve these open weights on Itô" → same boundary; explain the
  future manifest contract (§3) so the user can prepare, without promising dates.
- "Just SSH in and start vLLM" → out of scope for this skill entirely; that
  is the user's own operation on their own infrastructure, not something to
  perform or script under this skill's authority.

## 2. Required entitlement (when serving exists)

First gate: a **server-verified completed booking**. Harness memory, an RFQ,
a quote, node IPs, or SSH access are not proof of entitlement. The backend
must return fresh serving eligibility bound to the authenticated account,
booking, GPU topology, region, fabric, term, and model policy. Expired,
revoked, mismatched, incomplete, or already-released bookings fail closed
before confirmation — eligibility is checked fresh at handoff time, not
remembered from an earlier session.

## 3. Future CLI and API contract

Intended command name: `serve`. `inference` may remain only as an explicitly
deprecated compatibility alias after the production contract lands. The
handoff must be equivalent to:

```sh
ecc ito serve \
  --booking <server-verified-booking-id> \
  --manifest <absolute-reviewed-json-file> \
  --confirmation-ref <opaque-non-authorizing-reference> \
  --idempotency-key <stable-retry-key> \
  --json
```

**Manifest contents** (reviewable, immutable): model revision, engine and
version, quantization, tensor/pipeline topology, endpoint exposure policy,
artifact checksums, storage ceiling, runtime limits, optional TTFT/TPOT
objectives, maximum incremental cost. No raw API key, SSH key, node password,
or bearer token in arguments, manifests, logs, MCP results, or chat — ever.

**Manifest file handling**: canonicalize the path, reject symlinks, open a
regular file without following links, require appropriate ownership and
restrictive permissions, enforce a bounded size, and hash bytes from the
opened descriptor. That digest must exactly equal the digest bound into the
confirmation before any workload mutation. Path swap, digest mismatch,
oversized file, or mutable/unsafe file → fail closed. (This defeats the
review-one-file, execute-another swap.)

**API ownership and shape**: the canonical API — not the agent bridge — owns
workload creation and returns structured JSON with `ok`, `live_api_contacted`,
`notice`, and either `data` or `error`. Serving data includes stable booking,
workload, manifest, and idempotency IDs plus a state enum; it must not claim
an endpoint is live until health and model checks pass. Errors carry a stable
code and a safe message without secrets.

## 4. Confirmation and execution gates (all five, before creation)

1. Fresh entitlement and serving eligibility from the canonical backend.
2. Reviewable immutable manifest with deterministic digest.
3. Separate **single-use confirmation** bound to account, action, manifest,
   and cost, with short expiry and replay protection. CLI arguments carry
   only an opaque, non-authorizing confirmation reference; the server
   resolves and consumes the bearer capability out of band — so a leaked
   command line is not a leaked authorization.
4. Caller-supplied idempotency key reserved atomically with the workload.
5. Server-side validation of fabric, capacity, model policy, storage, cost.

Authentication is identity, not workload authority: a login, API key, quote,
or completed booking never substitutes for the serving confirmation.
Inspection and plan generation must not create a workload. Cancel and cleanup
are separate mutations with their own scoped confirmation and idempotency
boundaries — authority to start is not authority to destroy, or vice versa.

## 5. Lifecycle and recovery requirements

Production is incomplete until the same canonical client exposes
tenant-scoped status, logs, metrics, cancel, and cleanup. Every operation:
bounded connect and overall timeouts, revocation-aware errors, structured
output. After an ambiguous transport failure, query status by idempotency key
before retrying — never create a second workload because the first response
was lost. A revoked credential stops polling and returns control to the
originating agent without auto-starting login. Report `ready` only after
endpoint health, model identity, and a canary inference all pass; report
intermediate and terminal failure states honestly. Cleanup must be observable
and must not release or modify the underlying booking unless that separate
economic action was explicitly authorized.

## 6. Proposed backend stages (future, not existing code)

1. Verify entitlement, topology, fabric, and cost gates.
2. Fetch checksum-pinned weights into backend-managed storage.
3. Emit and validate a reviewable topology/engine plan.
4. Launch through the provider control plane — never direct root SSH from
   the agent bridge.
5. Warm up, verify health and model identity, run an SLO canary, then
   register the endpoint and its redacted configuration.

Until every gate and lifecycle operation exists in the canonical runtime,
this skill remains a fail-closed availability check and documentation
handoff. When evaluating claims that serving has launched, verify against
the canonical client's actual verb surface and a server-verified eligibility
response — not marketing pages, drafts, or memory.

## 7. Verification checklist (today)

Request recognised as serving (incl. `ito-serve` alias) · stopped before auth
or command invocation · unavailability reported plainly with the supported
nearest action (booking status via ito-compute) · no substitute runner/SSH/
browser path offered as the product · future contract described only as
future, with manifest/gates summarised if the user wants to prepare.
