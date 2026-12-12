# Edge cases, communication, escalation, KPIs, worked examples

## Key edge cases

- **New SKU launch**: no history → analog SKU mapping (category, price
  point, brand), conservative safety stock (~2 weeks of projected sales),
  defined review cadence (weekly until own-data WMAPE stabilises),
  explicit assumption log for post-mortem. Example assumption statement:
  "Analogs [list] project 200/week weeks 1–4 declining to 120 by week 8."
- **Stockout-censored history**: sales during stockouts understate
  demand; fitting to them perpetuates understock. Flag and adjust
  (demand reconstruction) or exclude.
- **Supplier MOQ / pack constraints** forcing coverage far beyond need on
  slow items: negotiate, split across locations, or delist.
- **Lead-time variability** dominating demand variability: buffer formula
  must include σLT; supplier development beats stock.
- **Perishables/short shelf life**: service level capped by waste cost;
  smaller, more frequent orders; markdown-to-clear near expiry.
- **One-off bulk/B2B orders** in retail history: exclude from baseline,
  plan separately.
- **Assortment churn**: delisted SKUs keep forecasting unless lifecycle
  status stops replenishment; exit stock plan required.
- **Data breaks**: barcode/pack-size changes split history; map old→new
  or the "new" SKU forecasts from zero.

## Communication patterns

- **Vendor routine reorder**: transactional, PO-reference-driven
  ("PO #XXXX for delivery week of MM/DD per agreed schedule").
- **Vendor lead-time escalation**: firm, fact-based, quantified impact
  ("Lead time 14 → 22 days over 8 weeks; X stockout events; corrective
  plan needed by [date]").
- **Internal stockout alert**: urgent, customer impact first ("SKU X
  stocks out at 12 locations by Thursday; ~$XX,000 lost sales;
  recommended expedite…"), not metric-first.
- **Markdown recommendation**: data-driven with margin impact; frame as
  "sell-through pace requires price action to meet margin targets",
  never "we bought too much".
- **Promotional forecast submission**: baseline, lift, dip separated,
  assumptions + confidence range stated ("Baseline 500/week; lift 180%
  = 900 incremental; dip −30% for 2 weeks").
- **New-product assumptions**: every assumption explicit and auditable.

## Escalation protocols

| Trigger | Action | Timeline |
|---|---|---|
| Projected A-item stockout within 7 days | Alert planning manager + category merchant | Within 4 hours |
| Vendor lead-time increase >25% confirmed | Notify supply-chain director; recalculate open POs | Within 1 business day |
| Promo forecast miss >40% | Post-promo debrief with merchandising + vendor | Within 1 week |
| Excess >26 weeks supply on A/B item | Markdown recommendation to merchandising VP | Within 1 week |
| Forecast bias beyond ±10%, 4 consecutive weeks | Model review + re-parameterisation | Within 2 weeks |
| New-product sell-through <40% of plan at 4 weeks | Assortment review with merchandising | Within 1 week |
| Category service level <90% | Root-cause analysis + corrective plan | Within 48 hours |

Chain: planner → demand planning manager → supply chain director →
merchandising VP, with vendor escalation in parallel where supply-side.

## Performance indicators

| Metric | Target | Red flag |
|---|---|---|
| WMAPE | <25% | >35% |
| Forecast bias | ±5% | Beyond ±10% for 4+ weeks |
| In-stock rate, A items | >97% | <94% |
| In-stock rate, all items | >95% | <92% |
| Weeks of supply (aggregate) | 4–8 | >12 or <3 |
| Excess inventory (>26 weeks) | <5% of SKUs | >10% |
| Dead stock (zero sales 13+ weeks) | <2% of SKUs | >5% |
| Vendor PO fill rate | >95% | <90% |
| Promo forecast WMAPE | <35% | >50% |

Pair this skill with the SKU segmentation model, service-level policy,
planner override audit log, and post-mortems (promo misses, vendor
delays, overrides) stored beside the planning workflow.

## Worked example: safety stock with lead-time variability

SKU: mean demand 100/week, σd = 30/week, lead time mean 2 weeks,
σLT = 0.5 week, AY segment → 95% service, Z = 1.65.
SS = 1.65 × sqrt(2×30² + 100²×0.5²) = 1.65 × sqrt(1800 + 2500)
= 1.65 × 65.6 ≈ 108 units. ROP = 100×2 + 108 = 308.
Ignoring lead-time variability gives SS ≈ 70 — the missing 38 units are
exactly the stockouts blamed on "unreliable suppliers". If the vendor
then extends lead time to 3 weeks, ROP rises to ~408 before any demand
change; orders in flight were sized for 308, hence the escalation
playbook.

## Verification gate

Segmentation current; method matches demand pattern per table; history
cleaned (stockouts, one-offs); WMAPE/bias/tracking signal within bounds
or review triggered; SS formula includes lead-time variability; promo
forecast layered (baseline/lift/dip); overrides documented with expiry;
escalation triggers checked this cycle.
