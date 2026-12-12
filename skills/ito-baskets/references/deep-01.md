# ito-baskets — detailed reference 1

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Itô Baskets

_Source area: `SKILL.md`._

Start **Itô Baskets** from the contract, not from habit. Read-only market work lives or dies on provenance: every number needs a source, a retrieval time and a freshness label, and no workflow may drift into advice or execution. Deterministic normalisation makes comparisons reproducible. Concretely, `ito-basket-compare`, `ito-market-intelligence`, `ito-data-atlas-agent`, `ito-trade-planner`, `match`, `conflict`, `missing`, `stale` must keep their documented meaning.

## Non-negotiable boundaries

_Source area: `SKILL.md`._

Read-only market work lives or dies on provenance: every number needs a source, a retrieval time and a freshness label, and no workflow may drift into advice or execution. For **Non-negotiable boundaries**, write the expected behaviour down first in terms of `ecc ito find`, `ecc ito status`, `UNSUPPORTED_OPERATION`, then implement to that note. Deterministic normalisation makes comparisons reproducible.

## Access surfaces

_Source area: `SKILL.md`._

Read-only market work lives or dies on provenance: every number needs a source, a retrieval time and a freshness label, and no workflow may drift into advice or execution. Deterministic normalisation makes comparisons reproducible. Applied to **Access surfaces**, the concrete surface is `https://itomarkets.com`, `GET /api/baskets/bootstrap?stream=1`, `GET /api/baskets/{basket_id}/bootstrap?stream=1`, `GET /api/markets/hot`, `contractVersion: ito.public_basket_read.v1`, `generated_at`, `baskets`, `basket`.

## Bundled read-only client

_Source area: `SKILL.md`._

Treat the API contract as versioned and observable: stable field names, explicit error shapes, timeouts, and provenance (source, retrieval time, freshness) on every response you consume or produce. Applied to **Bundled read-only client**, the concrete surface is `scripts/ito-baskets.js`, `ITO_API_KEY`, `ITO_MARKET_API_URL`, `ITO_PUBLIC_API_URL`, `access_mode`, `retrieved_at`, `--json`, `--basket-id`.

## Mode workflows

_Source area: `SKILL.md`._

Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Applied to **Mode workflows**, that means naming the exact inputs, outputs and failure modes before touching anything.

## Index

_Source area: `SKILL.md`._

Start **Index** from the contract, not from habit. Read-only market work lives or dies on provenance: every number needs a source, a retrieval time and a freshness label, and no workflow may drift into advice or execution. Deterministic normalisation makes comparisons reproducible. Concretely, `basket-index`, `list-baskets`, `search-markets`, `basket_id`, `as_of`, `freshness_status`, `null` must keep their documented meaning.

## Compare

_Source area: `SKILL.md`._

Read-only market work lives or dies on provenance: every number needs a source, a retrieval time and a freshness label, and no workflow may drift into advice or execution. Deterministic normalisation makes comparisons reproducible. Applied to **Compare**, the concrete surface is `basket_id`, `underlier_id`, `[0,1]`, `as_of`, `unknown`, `match`, `conflict`, `missing`.

## Brief

_Source area: `SKILL.md`._

Read-only market work lives or dies on provenance: every number needs a source, a retrieval time and a freshness label, and no workflow may drift into advice or execution. For **Brief**, write the expected behaviour down first in terms of `GitHub`, then implement to that note. Deterministic normalisation makes comparisons reproducible.

## Worksheet

_Source area: `SKILL.md`._

Read-only market work lives or dies on provenance: every number needs a source, a retrieval time and a freshness label, and no workflow may drift into advice or execution. Deterministic normalisation makes comparisons reproducible. Applied to **Worksheet**, the concrete surface is `unknown`, `prediction-market-risk-review`.

## Provenance contract

_Source area: `SKILL.md`._

Start **Provenance contract** from the contract, not from habit. Separate gathering evidence from judging it. Record observations with provenance first, then apply explicit criteria, so a reviewer can re-derive the conclusion and spot where judgement entered. Concretely, `source_type`, `user_provided`, `public`, `ito_authenticated`, `source_uri`, `null`, `retrieved_at`, `as_of` must keep their documented meaning.

## Recovery and safe failure

_Source area: `SKILL.md`._

**Recovery and safe failure** is where this skill earns its keep: read-only market work lives or dies on provenance: every number needs a source, a retrieval time and a freshness label, and no workflow may drift into advice or execution. The identifiers that pin it down are `INVALID_INPUT`, `AUTH_MISSING`, `baskets:read`, `markets:read`, `AUTH_REJECTED`, `AUTH_FORBIDDEN`, `RATE_LIMITED`, `Retry-After`. Deterministic normalisation makes comparisons reproducible.

## Output contracts

_Source area: `SKILL.md`._

A component is a contract: inputs in, events out, projected content where composition beats configuration. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation. Applied to **Output contracts**, the concrete surface is `retrieved_at`, `schema_version: "1.0"`, `status`, `sources`, `error.code`, `error.message`, `error.retryable`, `resume`.

## Useful skill chains

_Source area: `SKILL.md`._

Read-only market work lives or dies on provenance: every number needs a source, a retrieval time and a freshness label, and no workflow may drift into advice or execution. For **Useful skill chains**, write the expected behaviour down first in terms of `deep-research`, `exa-search`, `x-api`, `market-research`, `prediction-market-risk-review`, `ito-compute`, then implement to that note. Deterministic normalisation makes comparisons reproducible.

## Implementation unit: fail

_Source area: `scripts/ito-baskets.js`._

Read-only market work lives or dies on provenance: every number needs a source, a retrieval time and a freshness label, and no workflow may drift into advice or execution. For **Implementation unit: fail**, write the expected behaviour down first in terms of `Unknown global option: ${flag}`, `Invalid option: ${flag || '(missing)'}`, `DEFAULT_TIMEOUT_MS`, `USAGE`, `--json`, `--timeout-ms`, then implement to that note. Deterministic normalisation makes comparisons reproducible.
