---
name: inventory-demand-planning
description: Demand planning for multi-location retail — forecast method selection by demand pattern, ABC/XYZ segmentation, safety stock and reorder points, promotional lift and post-promo dip, seasonal transitions and markdown timing. Use when forecasting, setting buffers, or planning replenishment and buys.
---

# Inventory Demand Planning

Planning is the discipline of being wrong by a known amount, in the
cheaper direction, with buffers sized to the uncertainty. Every number
below should carry its assumptions; a forecast without them cannot be
audited when it misses.

## Segment before forecasting

Classify SKUs on two axes and let the class drive method and attention:

- **ABC** by revenue/margin contribution: A items (top ~80% of value)
  get planner attention and richer models; C items get simple rules and
  automation.
- **XYZ** by demand variability: X steady, Y seasonal/trending, Z erratic
  or intermittent. AZ items (valuable, erratic) are where money is lost —
  they need explicit buffers and review, not averages.

## Choose the forecast method by pattern

| Pattern | Method |
|---|---|
| Steady (X) | moving average / simple exponential smoothing |
| Trend | Holt / damped trend; question whether the trend persists |
| Seasonal (Y) | seasonal decomposition or Holt-Winters; align holiday calendars year to year |
| Intermittent (Z, many zero weeks) | Croston-type methods; averages mislead |
| New SKU, no history | analog SKUs matched on category, price point, brand tier, audience — documented, with wide uncertainty |
| Promotion-driven | baseline forecast + explicit lift model (below), never baked into baseline |

Cleanse history first: stockout periods (demand was censored, not low),
one-off bulk orders, and past promotions must be flagged or removed, or
the model learns your mistakes as demand.

## Measure forecast quality honestly

- **WMAPE** (sum |error| / sum actuals) as the headline — MAPE explodes
  on low-volume items and lets them dominate.
- **Bias** (signed error): persistent positive bias = overstock money;
  negative = stockouts. Beyond roughly ±5% sustained, fix the model, not
  the buffer.
- **Tracking signal** (cumulative error / MAD): beyond ±4, the model has
  drifted — re-parameterize or change method.
Review accuracy by segment; a good company average can hide terrible
A-item forecasts.

## Safety stock and reorder points

Safety stock covers variability during lead time, not average demand:

```
SS ≈ z × sqrt( LT × σd² + d² × σLT² )
reorder point = average daily demand × lead time + SS
```

where `z` follows the target service level, `σd` demand variability,
`σLT` lead-time variability, `d` average demand, `LT` lead time. Choose
service levels by segment and margin: A items and high-margin lines
justify 95–98%; C items often 85–90%. Raising service level from 95% to
99% roughly doubles the buffer — make that cost explicit to whoever asks
for it. Recalculate immediately when lead times change; a vendor going
from 14 to 21 days invalidates every buffer downstream. Apply MOQ/EOQ
rounding after the math, and surface the excess weeks-of-supply it creates
rather than hiding it.

## Promotions: lift and dip

Estimate lift from evidence in this order: same SKU + promo type history
(recent promos weighted more), analogous items adjusted for price/brand,
or a discounted category average with wider buffers for genuinely new
mechanics. Model cannibalization of sibling SKUs and halo on complements
separately. Always model the **post-promo dip** — demand borrowed from
future weeks (a common default: ~40% of incremental lift, spread over the
following three weeks) — or replenishment will chase a cliff. Present
baseline, lift, and dip as separate lines with a confidence range.

## Seasonal transitions and markdowns

Plan entry and exit: forward-buy quantities for season start, stop-buy
dates so stock clears by season end, and markdown timing triggered by
sell-through pace vs plan — earlier, smaller markdowns usually recover
more margin than late, deep ones. Frame markdowns to merchandising with
margin impact, not blame. Slow-mover review: weeks of supply beyond ~26,
velocity halved vs launch, no promo planned, no contractual obligation →
exit candidate.

## Edge cases that break naive plans

- **Viral spike:** do not chase demand your lead time cannot catch;
  capture what existing stock allows, protect service on core lines.
- **Phantom inventory:** system stock that does not exist corrupts every
  decision; suspect it when availability and sales disagree, verify by count.
- **Regime change:** reformulation, packaging, or competitor entry shifts
  the pattern; old history becomes a liability — shorten the window.
- **Holiday shift:** align event weeks, not calendar weeks, year over year.
- **MOQ conflict:** quantify overstock cost vs negotiation/consolidation
  options; never silently absorb a 3× order.

## Communication

Lead with customer/revenue impact, then the metric. Stockout alerts name
locations and dates at risk; vendor escalations quantify lead-time drift
and its cost; forecast submissions show assumptions so post-mortems can
audit them. Escalate automatically on: projected A-item stockout,
supplier lead-time jump, bias beyond threshold, or weeks-of-supply
breaching policy.

## Verification gate

- [ ] SKUs segmented (ABC/XYZ); method matches demand pattern
- [ ] History cleansed for stockouts, promos, one-offs
- [ ] WMAPE and bias reported by segment; assumptions documented
- [ ] Safety stock reflects demand *and* lead-time variability, service
      level chosen deliberately per segment
- [ ] Promo plan shows baseline, lift, cannibalization, and dip separately
- [ ] MOQ/rounding impact on weeks-of-supply stated, not hidden

## Pitfalls

- Forecasting from shipments instead of sell-through (you forecast your
  own replenishment noise).
- One method and one service level for every SKU.
- Treating planner overrides as free: log them and measure whether they
  beat the model; unmeasured overrides are superstition.
- Averaging away intermittency, then wondering why Z items stock out.

## Reference files

Load the reference that matches the sub-task; the main skill above is the map, these carry the depth.

- `references/edge-cases-escalation-kpis.md`
- `references/forecasting-and-accuracy.md`
- `references/safety-stock-reorder-promo.md`
- `references/methods-policy-and-playbooks.md`
