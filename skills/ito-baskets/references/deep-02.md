# ito-baskets — detailed reference 2

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Implementation unit: parseArgs

_Source area: `scripts/ito-baskets.js`._

Start **Implementation unit: parseArgs** from the contract, not from habit. Read-only market work lives or dies on provenance: every number needs a source, a retrieval time and a freshness label, and no workflow may drift into advice or execution. Deterministic normalisation makes comparisons reproducible. Concretely, `Unknown global option: ${flag}`, `Invalid option: ${flag || '(missing)'}`, `DEFAULT_TIMEOUT_MS`, `USAGE`, `--json`, `--timeout-ms` must keep their documented meaning.

## Implementation unit: commandRoute

_Source area: `scripts/ito-baskets.js`._

Routing decisions are product decisions: URL shape, loading cost, guard behaviour and error states should be chosen deliberately. For **Implementation unit: commandRoute**, write the expected behaviour down first in terms of `/api/baskets/${enc(params['basket-id'])}/bootstrap`, `/markets/${enc(params['market-id'])}`, then implement to that note. Keep guards cheap and side-effect free; heavy data belongs in resolvers or component-level loading with a visible pending state.

## Implementation unit: safeBaseUrl

_Source area: `scripts/ito-baskets.js`._

**Implementation unit: safeBaseUrl** is where this skill earns its keep: read-only market work lives or dies on provenance: every number needs a source, a retrieval time and a freshness label, and no workflow may drift into advice or execution. The identifiers that pin it down are `${envName} must be an absolute URL`, `CONFIG`, `ITO_PUBLIC_API_URL`, `DEFAULT_PUBLIC_BASE_URL`, `ITO_MARKET_API_URL`, `DEFAULT_KEYED_BASE_URL`. Deterministic normalisation makes comparisons reproducible.

## Implementation unit: buildRequest

_Source area: `scripts/ito-baskets.js`._

A release is a reproducible artifact plus evidence it was tested in an environment like the user's. For **Implementation unit: buildRequest**, write the expected behaviour down first in terms of `${base.origin}${basePath}${route.pathname}`, `ITO_PUBLIC_API_URL`, `DEFAULT_PUBLIC_BASE_URL`, `ITO_MARKET_API_URL`, `DEFAULT_KEYED_BASE_URL`, then implement to that note. Pin versions, record sizes and checksums, and test install, upgrade and removal — not just first run.

## Implementation unit: validatePublicContract

_Source area: `scripts/ito-baskets.js`._

Start **Implementation unit: validatePublicContract** from the contract, not from habit. Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Concretely, `Public basket detail is missing ${field}`, `PUBLIC_CONTRACT_VERSION`, `INVALID_RESPONSE`, `generated_at` must keep their documented meaning.

## Implementation unit: print

_Source area: `scripts/ito-baskets.js`._

**Implementation unit: print** is where this skill earns its keep: read-only market work lives or dies on provenance: every number needs a source, a retrieval time and a freshness label, and no workflow may drift into advice or execution. The identifiers that pin it down are `${JSON.stringify(result, null, 2)}\n`, `${options.json ? JSON.stringify(payload, null, 2) :`, `}\n`, `INTERNAL`, `--json`, `retrieved_at`, `access_mode`. Deterministic normalisation makes comparisons reproducible.

## Command and environment surface of ito-baskets.js

_Source area: `scripts/ito-baskets.js`._

Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. For **Command and environment surface of ito-baskets.js**, write the expected behaviour down first in terms of `--basket-id`, `--json`, `--market-id`, `--timeout-ms`, `ANONYMOUS_COMMANDS`, `AUTH_MISSING`, `AUTH_REJECTED`, `CONFIG`, then implement to that note. Keep secrets out of the repository and document every variable beside a safe placeholder.
