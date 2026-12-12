# Safety stock, reorder logic, promotions, seasonal transitions

## Safety stock calculation

Safety stock buffers demand *and* lead-time variability over the
replenishment lead time:

```
SS = Z × sqrt( LT × σd²  +  d̄² × σLT² )
```

where Z = service-level factor, LT = mean lead time (periods),
σd = demand std-dev per period, d̄ = mean demand per period,
σLT = lead-time std-dev. If lead time is truly fixed, second term drops:
`SS = Z × σd × sqrt(LT)`. Use forecast-error deviation, not raw demand
deviation, when forecasts already capture seasonality/trend — otherwise
you buffer predictable variation twice.

### Service level selection by segment

| Segment | Target service | Z | Rationale |
|---|---|---|---|
| AX | 97.5% | 1.96 | High value justifies it; low variability keeps SS moderate |
| AY | 95% | 1.65 | Standard; variability makes higher prohibitively expensive |
| AZ | 92–95% | 1.41–1.65 | Erratic demand: supplement with expediting, not stock |
| BX/BY | 95% | 1.65 | Standard target |
| BZ | 90% | 1.28 | Accept some stockout risk |
| CX/CY | 90–92% | 1.28–1.41 | Low value doesn't justify high SS |
| CZ | 85% | 1.04 | Discontinuation candidate; minimal investment |

Cycle service level (probability of no stockout per cycle) ≠ fill rate
(fraction of demand met); state which one the target means. The last
points of service cost exponentially more stock — price the trade-off
with margin and stockout cost, don't maximise service by reflex.

## Reorder logic

- **Reorder point** = demand during lead time + safety stock
  (`ROP = d̄ × LT + SS`). Order when inventory position (on hand + on
  order − allocated) hits ROP, not when shelf empties.
- **Order quantity**: EOQ as a starting point, then constrained by MOQ,
  pack/case multiples, shelf capacity, shelf life, and cash. MOQ-forced
  overbuy on C items is a discontinuation signal.
- **Review period** adds protection interval: periodic review (weekly)
  needs SS covering lead time + review period.
- Multi-location: pool safety stock at DC where possible (risk pooling —
  variability partially cancels), allocate to stores by demand share and
  service targets; transshipment beats emergency buys for imbalances.
- Lead-time change playbook: vendor extends 14 → 21 days (port
  congestion): recalculate SS/ROP for all affected SKUs immediately,
  identify stockouts before new POs land, expedite/bridge the A items,
  communicate dates — don't wait for the next planning cycle.

## Promotional planning

Forecast = baseline + lift + post-promo dip, as separate layers:

- **Lift estimation**: historical promo elasticity by mechanic (BOGO,
  % off, bundle), display/feature support, price depth, cannibalisation
  of sibling SKUs, halo on complements. Analogous-item lift when no
  history. A 3-week BOGO on a top-20 SKU: estimate lift, forward-buy
  quantity, vendor capacity/advance-ship coordination, store allocation
  by baseline share.
- **Post-promo dip**: pantry-loading categories dip below baseline after;
  ordering to promo rate after the event creates the excess.
- **Forward buy** economics: deal cost vs carrying cost + markdown risk
  on unsold promo stock; cap by shelf life and storage.
- Post-promo debrief within a week when miss >40%: baseline error vs lift
  error vs execution (display not built, stock arrived late) — each has a
  different fix. Promo forecast WMAPE target <35%, red flag >50%.

## Seasonal transitions and markdown timing

Build seasonal profiles from cleaned history; plan entry (pipeline fill),
peak (service protection), exit (markdown ladder) as one curve. At season
midpoint, act on sell-through vs plan:

| Sell-through at midpoint | Action | Expected margin recovery |
|---|---|---|
| ≥80% of plan | Hold price; reorder cautiously if weeks of supply <3 | Full margin |
| 60–79% | 20–25% markdown; no reorder | 70–80% of original |
| 40–59% | 30–40% markdown immediately; cancel open POs | 50–65% |
| <40% | 50%+ markdown; liquidation channels; buying post-mortem | 30–45% |

Early markdowns recover more margin than late deep ones; the cost of
waiting is measurable. Coordinate markdowns with space reset dates and
replacement-season arrivals.

## Slow-mover kill decision

Discontinue/exit when most hold: weeks of supply >26 at current rate;
last-13-week velocity <50% of first 13 weeks (lifecycle declining); no
promo planned in next 8 weeks; no planogram/vendor obligation;
replacement exists or category absorbs the gap. Exit via markdown ladder,
return-to-vendor, bundle, or liquidation — chosen by recovery value, and
the freed space/cash is the point.
