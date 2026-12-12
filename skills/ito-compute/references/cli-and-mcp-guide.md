# Itô Compute — CLI/MCP Guide and Authority Boundaries

Depth reference: installation of the canonical client, credential handling,
the RFQ workflow with every required constraint, quote semantics, gated node
qualification, the MCP surface, and what the supported surface deliberately
cannot do. Principle: use the canonical Itô CLI/MCP only. Do not implement a
parallel client, local simulation, reservation flow, workload runner, or
inference server, and do not substitute browser automation or fixtures when
the CLI is missing or a live operation fails — report the missing capability
and stop.

## 1. Install the canonical package (build from source)

`ito-compute-cli` is currently unpublished, so `npx`/`npm exec`/registry
lookalikes are unverified and forbidden for a credential-bearing client.
Build from the canonical repository:

```sh
git clone https://github.com/Ito-Markets/ito-cloud-runtime.git
cd ito-cloud-runtime/cli/ito-compute-cli
npm ci
npm run check
```

Point the bridge at the explicit absolute built entry via
`ECC_ITO_CLI_EXECUTABLE`, e.g.
`/absolute/path/to/ito-cloud-runtime/cli/ito-compute-cli/dist/bin/ito.js`.
The client is **never discovered through `PATH`** — PATH lookup would let any
earlier binary impersonate a credential-bearing tool. Verify the path exists
and is the file you built before first use.

## 2. Credentials: what flows where

- `ecc ito login` performs device authorization via the canonical CLI: opens
  the Itô verification page by default, persists a device token in macOS
  Keychain. `--no-browser` suppresses the page handoff. The agent does no
  browser automation itself; if it cannot complete the signed-in browser
  step, hand the exact command to the user, wait for approval, then continue
  with `ecc ito auth`.
- File-token fallback is explicit opt-in; its directory must be `0700` and
  the token file `0600` (owner-only). Anything looser: stop and fix
  permissions before proceeding.
- `ecc ito auth` validates existing credentials only. It never starts login
  and rejects `--no-browser`.
- `login` never inherits `ITO_API_KEY`. The validation-only `auth`, plus
  `find` and `status`, forward `ITO_API_KEY` directly when configured;
  `ITO_AUTH_MODE=legacy` is not required.
- Never put a key or token in arguments, tracked files, MCP results, logs, or
  chat. If a secret appears in output, treat it as exposed: do not repeat it,
  advise rotation.

## 3. RFQ workflow (`find`) — authority before invocation

Before `ecc ito find`, obtain **explicit buyer authority** to submit an RFQ,
and collect every hard constraint — do not infer or default the economic ones:

`gpu`, `count`, whole `days`, `max-rate`, `nodes`, `gpus-per-node`,
`storage-tb`, `start-window`, `form-factor`, `contract-type`, `fabric`,
`region`, and the split-fill decision.

Invariants:
- `count == nodes * gpus-per-node`, exactly. Never derive topology from count
  alone — 16 GPUs as 2×8 vs 16×1 are different products.
- `any` for fabric/region only when the buyer explicitly accepts any.
- Omitted `--allow-split` means split-fill is **false**.

```sh
ecc ito find \
  --gpu h200 --count 8 --nodes 1 --gpus-per-node 8 \
  --days 30 --storage-tb 1 --start-window 2099-08-15 \
  --max-rate 3.00 --form-factor bare_metal \
  --contract-type reservation --fabric infiniband --region us-east-1
```

(Example values are illustrative — the start window especially must be the
buyer's real date, and `max-rate` their real ceiling, since it bounds the
quote you may later accept.)

## 4. Status, accept, logout — semantics that prevent expensive mistakes

- `ecc ito status` inspects RFQs and procurement orders. After an ambiguous
  transport failure (timeout, dropped connection) during `find`, check
  status **before** repeating it — a blind retry can duplicate the RFQ.
  Status is read-oriented, though the provider endpoint may reconcile an
  existing procurement order.
- Inventory prices are **indicative**. An RFQ is not reserved capacity. A
  rate is fixed only when the canonical result contains a non-null firm
  quote; desk quotes are usually indicative and nonbinding until the desk
  confirms (the result carries `quote_class` — read it, quote it).
- `ecc ito accept rfq_<ticket-id>` only with explicit buyer approval of that
  quote. Accept routes the ticket to the desk for human review; it does not
  move funds or reserve capacity. Say exactly that when reporting.
- `ecc ito logout` only when the user explicitly asks to revoke this device.
  If remote revocation fails, the canonical CLI keeps the local credential so
  the operator can retry — never delete the token manually as a substitute;
  a deleted local token with live remote credential is worse than either.

## 5. Live node qualification (`evals`) — narrow and gated

`ecc ito evals` is a narrow live adapter to a separately installed
`sixtytwo-cli==0.3.33` (pinned). No local fixture execution is exposed.
Require **all** of: operator authorization to contact the named nodes;
`ITO_ENABLE_SIXTYTWO_LIVE=1`; `--live-sixtwo`; an explicit node list; an
existing absolute config directory containing `sixtytwo.yaml`.

```sh
ecc ito evals \
  --cluster clu_prod_example --live-sixtwo \
  --nodes gpu-01,gpu-02 \
  --config-dir /absolute/path/to/qualification-config
```

The adapter can run only the pinned version check and `sixtytwo test --full`
against the explicit nodes. It cannot rent, launch, recover, repair, reset,
purchase, or order. `ITO_API_KEY` and model/cloud credentials are **not**
forwarded into qualification. Any missing gate → do not invoke; name the
missing gate.

## 6. MCP workflow

Build the canonical package, then configure the stdio server by absolute path:

```json
{ "mcpServers": { "ito-compute": {
  "command": "node",
  "args": ["/absolute/path/to/ito-cloud-runtime/cli/ito-compute-cli/dist/bin/ito-mcp.js"]
} } }
```

Exposed tools, exhaustively: `ito_auth`, `ito_find`, `ito_status`,
`ito_accept`. `ito_auth` validates; it does not start device login (login
stays a CLI/user step). Sequence: `ito_auth` → gather buyer authority and
every hard constraint → `ito_find` → poll `ito_status` → `ito_accept` with
the ticket id only on explicit approval. Qualification is not on the MCP
surface; use the gated CLI command.

## 7. Rent/purchase semantics and unsupported operations

`find` submits an RFQ and may return a firm quote; it does not rent, purchase,
reserve, provision, or move funds. `accept` is a desk handoff, not a purchase.
The passive dashboard link in help text is a separate user-operated web route
— do not open or operate it as a substitute for a missing CLI capability.
Unsupported, full stop: locking quotes, reserving capacity, executing
workloads, serving inference. Do not invent tools or a purchase path.

## 8. Failure playbook

CLI missing/unbuilt → give build steps, stop. Auth invalid → `ecc ito auth`
result reported; login is a user-completed step, never credential pasting.
Ambiguous `find` failure → status before retry. Quote indicative only →
report `quote_class`, do not call it fixed. Revocation failure → keep local
credential, retry path explained. Any request beyond the surface → name the
boundary, offer the supported nearest action (status/accept/logout).

## 9. Verification checklist

Canonical build + absolute executable path · auth validated, secrets nowhere
in args/logs/chat · buyer authority + all 13 constraints explicit, topology
arithmetic checked · status checked before any retry · firm vs indicative
quote distinguished via result/`quote_class` · accept only on explicit
approval, described as desk handoff · evals only with all five gates ·
logout only on request, no manual token deletion.

Interface metadata for agent surfaces: display name "Itô Compute", short
description "GPU inventory, RFQs, status, quote acceptance, and revocation",
default prompt along the lines of "Use $ito-compute to request a live GPU
RFQ, inspect status, accept a quote, or revoke this device safely."
