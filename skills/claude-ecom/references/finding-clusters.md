# Finding Clusters — Claude-Ecom

Adapted from the original's `finding-clusters.md` and `report.py`. A cluster
is a layer above individual checks: several related non-pass results
(watch/fail) firing together usually mean a **systemic** problem, not
metric noise. Activate a cluster only when its rule is met; a single
flagged check is a finding, not a cluster.

## The four clusters

### B — Promo-Led Growth and Margin Compression

Member checks: average discount rate, discounted order ratio, discount
depth trend, free-shipping threshold effectiveness, MoM revenue trend.

**Activate** when ≥ 2 checks are non-pass, including at least one discount
intensity check (discounted order ratio / discount depth trend) AND at
least one revenue or margin signal (MoM revenue trend / average discount
rate / free-shipping threshold).

**Hypothesis:** "{n} pricing and margin checks flagged, indicating growth
is being purchased through discount depth/frequency and is compressing unit
economics. {worst check} is most critical; validate whether discounting is
incremental or cannibalising full-price demand."

**Approach:** rebuild pricing/promo governance — segment promos by goal
(acquisition vs reactivation vs clearance), tighten code eligibility,
replace blanket discounts with tiered thresholds or value-added incentives.

### C — Assortment and Merchandising Misfit

Member checks: top-20% revenue concentration, converting SKU rate,
multi-item order rate, cross-sell pair lift, lifecycle distribution, price
tier distribution, category margin variance.

**Activate** when ≥ 3 checks are non-pass, including at least two Product
checks and at least one of category margin variance (so it is
cross-functional — assortment *and* commercial architecture).

**Hypothesis:** "{n} assortment/merchandising checks flagged, suggesting
the catalog is misaligned to demand and value positioning (too much tail,
weak launches, or unclear tiers). {worst check} is most critical; validate
whether the issue is breadth (too many SKUs) or depth (missing winners)."

**Approach:** SKU and category rationalisation with clear roles
(hero/core/seasonal), better merchandising (sorting, bundling, cross-sell
adjacency), aligned price ladders ("good-better-best" tiers).

### F — Customer and LTV Engine Weakness

Member checks: repeat purchase rate, Champions+Loyal share, At-Risk share,
Lost share, days to second purchase, repeat customer revenue share, large
order dependency.

**Activate** when ≥ 3 checks are non-pass, including at least one RFM
segment check (Champions+Loyal / At-Risk / Lost) AND at least one value
check (repeat purchase rate / days to second purchase / repeat revenue
share).

**Hypothesis:** "{n} customer and value checks flagged, indicating the
store is failing to convert first-time buyers into repeat buyers at
profitable frequency. {worst check} is most critical; diagnose whether the
break is early repeat (time-to-second-purchase) or long-run churn."

**Approach:** build a retention engine — post-purchase onboarding,
replenishment triggers, lifecycle marketing, loyalty economics — tied to
margin and product strategy.

### G — Revenue Concentration and Growth Sustainability Risk

Member checks: order count trend, revenue concentration top 10%,
top-20% revenue concentration.

**Activate** when ≥ 2 checks are non-pass, including at least one
concentration check (top-10% customers / top-20% SKUs).

**Hypothesis:** "{n} concentration-related checks show risk — revenue
depends on a narrow set of customers or SKUs. {worst check} is the primary
concern; quantify the downside if the top dependency is disrupted."

**Approach:** quantify the concentration (top-N share) and diversify
deliberately — bench products behind hero SKUs, broaden the customer base.

## Standalone checks (never cluster activators)

- **Category margin variance** — category-specific; cluster activation
  would be noise.
- **Daily revenue volatility** — can reflect one-off events rather than a
  structural problem.

## Rules

- **One primary owner:** a check can support several clusters but counts
  toward activation in exactly one — the one closest to its actionable root
  cause (discount intensity belongs to B; segment drift belongs to F).
- **Worst check:** the non-pass check with the highest severity (fail = 2,
  watch = 1; tie-break by estimated Tk impact).
- **Priority when several clusters activate:** B (discount treadmill) →
  C (catalog structure) → F (retention engine) → G (concentration risk).
- **Structural vs incident:** a cluster counts as structural only when it
  activates in both a short window (trailing ~28 days) and a long window
  (trailing 90 days), or repeatedly across weeks. Otherwise say so.
- **Deduplication:** a finding that belongs to a cluster is stated once,
  at the most structural level, with the cluster named — never repeated as
  separate findings in two period sections.
