# REGRESSION.md — Module Regression Ledger (example)

> After each relevant change: find the changed module, run its acceptance
> command plus every required downstream command, and deliver only when all
> exit codes are green. Refresh downstream relationships from reproducible
> repository evidence, never from memory. Prefer reconciliation against
> external facts (golden samples, upstream totals, accounting identities)
> over weak mocks or loose assertions. A module with no acceptance command
> is marked `MISSING` — never manufacture a green result.
>
> Downstream evidence last refreshed: `<YYYY-MM-DD>` using
> `<verified repository scan command>`

## Module 01 — Data Ingestion

- Downstream consumers: `02-cleaning`, `03-shop-mapping`
- Dependency evidence: `MISSING` — replace after verification
- Regression acceptance command: `MISSING` — replace after verification
- Propagation rule: output column/format changes require 02 and 03;
  internal logging-only changes may exempt downstream when this module is
  green
- Last green commit: `<commit>`

## Module 02 — Cleaning

- Downstream consumers: `05-aggregation`
- Dependency evidence: `MISSING` — replace after verification
- Regression acceptance command: `MISSING` — replace after verification
- Propagation rule: external behaviour changes require 05
- Related test points: `TEST-ORDER-001`, `TEST-AMOUNT-002`
- Last green commit: `<commit>`

## Module 03 — Shop Data Cleaning

- Downstream consumers: `05-aggregation`, `07-final-export`
- Dependency evidence: `<repository dependency graph or reproducible scan command>`
- Regression acceptance command: `pytest tests/test_03.py && python scripts/reconcile.py --module 03`
- Propagation rule: external behaviour change → run 05 and 07; internal-only
  change with a green module check → downstream may be exempted, with the
  exemption and reason recorded in the audit report
- Related test points: `TEST-ORDER-001`, `TEST-REFUND-003`
- Last green commit: `<commit>`

## Module 04 — Temporary Utility

- Downstream consumers: none
- Dependency evidence: `MISSING` — replace after verification
- Regression acceptance command: `MISSING` — add the minimum executable check
- Propagation rule: none
- Related test points: `MISSING` — inventory in the test registry
- Last green commit: `<commit>`
