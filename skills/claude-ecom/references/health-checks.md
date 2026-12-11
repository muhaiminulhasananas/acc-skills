# Health Checks — Claude-Ecom

The original engine (takechanman1228/claude-ecom v0.2.0, `review_engine.py`)
evaluates 23 checks in three categories. Each returns **pass / watch / fail**
(or `na` when its data is missing) — never a numeric score. The checks power
the 🟢/🟡/🔴 markers on the KPI tree and feed the diagnostics phase. Every
value below is computed by `scripts/compute_kpis.py` and stored in
`kpis.json`; a check is never judged from a feeling.

## Revenue checks (12)

| Check | Pass | Watch | Fail |
| --- | --- | --- | --- |
| MoM revenue trend | MoM growth > 0% | MoM −5% to 0% | MoM decline > 5% |
| AOV trend | AOV decline < 5%/month | 5–10% | > 10% |
| Order count trend | MoM orders > −5% | −10% to −5% | < −10% |
| Repeat customer revenue share | ≥ 30% | 20–30% | < 20% |
| Revenue concentration (top 10% customers) | < 60% of revenue | 60–80% | > 80% |
| Average discount rate | < 15% | 15–25% | > 25% |
| Daily revenue volatility (CV) | < 0.5 | 0.5–0.8 | > 0.8 |
| Large order dependency | largest order < 5% of revenue | 5–10% | > 10% |
| Discounted order ratio | < 40% of orders discounted | 40–60% | > 60% |
| Discount depth trend | stable or decreasing | rising slowly | rising > 2pt/month |
| Category margin variance | no negative-margin category | 1 category at break-even | any negative-margin category |
| Free-shipping threshold effectiveness | potential AOV lift ≥ 10% | 5–10% | < 5% |

Notes the original is explicit about:

- **Partial last month:** when the latest month has data for fewer than half
  its days, MoM comparisons use the prior complete months — a partial month
  is never presented as a real performance signal. `kpis.json` flags it in
  `data_quality` (`partial_period`).
- **Repeat share vs repeat rate:** a repeat revenue share of 0% together
  with a repeat purchase rate above 30% is a data-quality problem (the
  customer link is broken), not a business finding — report it as one.
- **Discount rate** is the average realised discount across all orders in
  the period, not the peak markdown depth of one sale event.

## Customer checks (5)

| Check | Pass | Watch | Fail |
| --- | --- | --- | --- |
| Repeat purchase rate | ≥ 25% | 15–25% | < 15% |
| Champions + Loyal share (RFM) | ≥ 20% of customers | 10–20% | < 10% |
| At-Risk segment share | < 25% | 25–35% | > 35% |
| Lost segment share | < 30% | 30–45% | > 45% |
| Days to second purchase | < 60 days | 60–90 days | > 90 days |

## Product checks (6)

| Check | Pass | Watch | Fail |
| --- | --- | --- | --- |
| Top-20% SKU revenue concentration | 50–80% | 80–90% or < 50% | > 90% or < 40% |
| Converting SKU rate | ≥ 70% of SKUs sold | 50–70% | < 50% |
| Multi-item order rate | ≥ 25% of orders with 2+ items | 15–25% | < 15% |
| Cross-sell pair lift | 3+ pairs with lift > 2.0 | 1–2 pairs | no pair above 1.5 |
| Lifecycle: decline-stage share | < 30% of products | 30–50% | > 50% |
| Price tier distribution | 3+ distinct price tiers | 2 tiers | single tier |

## RFM segment definitions

Recency, frequency, monetary scores are quintiles (1 worst – 5 best;
recency inverted so recent = high). Segments:

| Segment | R score | F score | Meaning |
| --- | --- | --- | --- |
| Champions | 4–5 | 4–5 | Recent, frequent, high-spend |
| Loyal | 3–4 | 3–4 | Regular purchasers |
| New Customers | 4–5 | 1–2 | Recent first-time buyers |
| Potential | 3 | 2–3 | Could become loyal with engagement |
| At Risk | 1–2 | 3–5 | Were frequent, now inactive |
| Lost | 1–2 | 1–2 | Long inactive, low frequency |

## Check → KPI-tree mapping

A KPI-tree node's marker is the worst result among its mapped checks:
🟢 all pass, 🟡 any watch and none fail, 🔴 any fail.

- **Revenue (root):** MoM revenue trend, AOV trend, order count trend,
  daily revenue volatility, large order dependency, category margin variance.
- **New customer revenue (branch):** repeat customer revenue share
  (inverse — low repeat = high new dependency), revenue concentration top 10%.
- **Existing customer revenue (branch):** repeat purchase rate,
  Champions+Loyal share, At-Risk share, Lost share, days to second purchase,
  repeat customer revenue share.
- **Discount / pricing (cross-cutting, affects root):** average discount
  rate, discounted order ratio, discount depth trend, free-shipping
  threshold effectiveness.
- **Product mix (cross-cutting, affects AOV branches):** top-20%
  concentration, converting SKU rate, multi-item order rate, cross-sell
  pair lift, lifecycle distribution, price tier distribution.

## How to use these thresholds for the user

These thresholds come from D2C ecommerce benchmarks (see
`references/benchmarks.md`). For ShopExample they are **signals, not verdicts**:
a fashion-first delivery startup in Dhaka is not a US D2C brand, and the
file's own numbers plus the user's comparison points (Tk 49 contribution per
order on Tk 71 income) decide what counts as a problem. A check that fails
is a finding to investigate with row evidence; a check that passes is
reported as passed. Never re-grade a threshold to make the story neater.
