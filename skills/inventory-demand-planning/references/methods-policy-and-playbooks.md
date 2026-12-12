# Methods, policy numbers, and playbooks

## Operating context and cycle

The planner sits between merchandising (what to sell, at what price),
supply chain (warehouse capacity, transport), and finance (inventory
investment, GMROI targets), typically across 40–200 stores, regional DCs,
and 300–800 active SKUs (grocery, general merchandise, seasonal,
promotional). Systems of record: a planning suite (Blue Yonder, Oracle
Demantra, Kinaxis class), ERP (SAP/Oracle class), WMS for DC inventory,
store POS feeds, vendor portals for POs. The job: translate commercial
intent into executable POs minimising stockouts and excess together.

Cycle: (1) collect demand signals (POS sell-through, orders, shipments),
cleanse outliers; (2) pick method per SKU from ABC/XYZ + pattern; (3) layer
promo lift, cannibalisation offsets, causal factors; (4) safety stock from
demand/lead-time variability and target fill rate; (5) suggested POs with
MOQ/EOQ rounding, routed for planner review; (6) monitor MAPE/bias, adjust
next cycle. Canonical jobs: a 3-week BOGO on a top-20 SKU (elasticity-based
lift, forward buy, vendor advance PO + logistics capacity, post-promo dip);
new-SKU launch (analog forecast, ~2 weeks conservative safety stock, review
cadence for 8 weeks); vendor lead time 14→21 days from port congestion
(recalculate all affected buffers, flag stockouts before POs land, bridge
orders or substitute sourcing).

## Method detail beyond the selection table

- **Moving averages** (simple/weighted/trailing): stable low-variability
  items; 4-week simple for commodity staples, weighted (recent-heavy) under
  slight drift. Never on seasonal items — they lag trend changes by half
  the window.
- **Exponential smoothing**: SES alpha 0.1–0.3 for stationary noisy demand;
  Holt (double) adds trend; Holt-Winters (triple) adds seasonal indices
  for 52-week/12-month cycles. Alpha >0.3 chases noise; <0.1 reacts too
  slowly to regime change. Tune alpha/beta/gamma on holdout data, never on
  fitting data.
- **Decomposition** (STL, classical, X-13ARIMA-SEATS): isolate trend /
  seasonal / residual; STL is outlier-robust. Use when seasonality shifts
  year to year, to de-seasonalise before another model, or to build promo
  lift on a clean baseline.
- **Causal/regression**: price elasticity, promo flags, weather, competitor
  actions, local events. Encode promo flags richly — depth (% off), display
  type, circular feature, cross-category promo presence. Sparse promo
  history overfits: regularise (Lasso/Ridge), validate out-of-time, not
  merely out-of-sample.
- **ML** (gradient boosting, neural nets): justified at 1,000+ SKUs × 2+
  years weekly history with external regressors and ML engineering support.
  LightGBM/XGBoost-class models beat simpler methods by ~10–20% WAPE on
  promotional/intermittent items, but drift is real — quarterly retraining
  is the minimum, with continuous monitoring.

## Safety stock specifics

Textbook form `SS = Z × σd × √(LT + RP)` (RP = review period) assumes
normal, stationary demand. Service anchors: 95% (Z=1.65) standard A-items,
99% (Z=2.33) critical/A+ where stockout cost dwarfs holding, 90% (Z=1.28)
acceptable C-items; 95→99% nearly doubles SS — always price the increment.
Lead-time variability form: `SS = Z × √(LTavg·σd² + davg²·σLT²)`; vendors
with lead-time CV >0.3 can need 40–60% more than demand-only formulas.
Intermittent demand breaks normal formulas: Croston (interval and size
forecast separately) plus bootstrapped demand distribution for SS. New
products have no σd: borrow variability from the 3–5 most similar items at
the same lifecycle stage, add 20–30% buffer for 8 weeks, taper as own
history accrues.

## Reorder mechanics, worked

Inventory position `IP = on-hand + on-order − backorders − committed`
(allocated to open orders); ordering off on-hand alone double-orders POs in
transit. Min/max: Min = lead-time demand + SS, Max = Min + EOQ, order to
Max at Min — simple, but blind to pattern change without manual resets.
`ROP = davg×LT + SS`; `EOQ = √(2DS/H)` (D annual demand, S order cost, H
holding/unit/year), then round to case packs/layers/pallets — a "perfect"
847 means nothing in cases of 24 (→ 840 or 864, state which and why).
Periodic review (R,S): review every R, order to S = demand over (R+LT) +
SS for that span; R follows vendor schedule (Tuesday order, Thursday
pickup). Vendor tiers set review cadence: A-vendors (top 10 by spend)
weekly, B (next 20) bi-weekly, C monthly — effort follows financial
impact and consolidates discounts.

## Promotions: magnitudes

Strip promo volume from history before fitting baselines; lift is a
separate multiplicative layer. Estimation order: own-item history
(recency-weighted, last 3 promos 50/30/20), analogous item adjusted for
price/brand, category average discounted 20% with wider buffer. Typical
lift: TPR-only 15–40%; TPR+display+circular 80–200%; doorbuster/loss
leader 300–500%+. Cannibalisation of close substitutes: 10–30% of lifted
volume; ignore cross-category unless the promo is a traffic driver (then
model driver and beneficiary separately; default cross-halo coefficient
0.15). Forward-buy dip scales with shelf life and depth: 30% off a pantry
item (12-month life) → 2–4 week dip; 15% off perishable → almost none.
Default dip: 40% of incremental lift (range 30–50%), concentrated 60/30/10
across three post-promo weeks, 1–3 weeks below baseline. Unmodelled dips
become excess and markdowns.

## ABC/XYZ numbers and policy

ABC on margin contribution (not revenue — avoids overinvesting in
high-revenue low-margin lines): A top 20% SKUs ≈80% value, B next 30%
≈15%, C bottom 50% ≈5%. XYZ on de-seasonalised, de-promoted demand: X
CV<0.5, Y 0.5–1.0, Z >1.0. Policy: AX automated, tight SS; AZ human review
every cycle; CX automated, generous review periods; CZ discontinuation or
make-to-order candidates.

## Seasonal and slow-mover numbers

Seasonal buys commit 12–20 weeks ahead: 60–70% of expected demand in the
initial buy, 30–40% open-to-buy reserve against early sell-through.
Markdown trigger: pace <60% of plan at midpoint; early shallow (20–30%)
beats late deep (50–70%); each week of delay costs ~3–5 margin points on
remaining stock. Hard liquidation cutoff 2–3 weeks before next season
arrives — outlet, liquidator, donation; holding style goods a year rarely
pays after warehousing. Slow-mover kill (all true): >26 weeks supply,
last-13-week velocity <50% of first 13, no promo in next 8 weeks, no
planogram/vendor obligation, replacement exists. Exit: 30% off 4 weeks →
50%/liquidation, hard exit 8 weeks from first markdown.

## Edge-case playbooks

- **Zero-history launch**: analogs matched on price/category/brand tier/
  demographic, initial buy ~60% of analog forecast, weekly auto-replenish
  triggers.
- **Viral spike** (+500–2,000%): do not chase — 4–8 week lead times land
  after it ends. Sell from stock, allocate against hoarding, revise
  baseline only if demand persists 4+ weeks post-spike.
- **Lead time doubles overnight**: recalculate SS immediately; emergency
  order for the delta, partial shipments, secondary suppliers, warn
  merchandising service will dip.
- **Unplanned promo cannibalisation** (competitor/other department):
  daily POS pattern-break detection, manual downward override, defer
  inbound orders.
- **Regime change** (reformulation, packaging, competitor entry): tracking
  signal beyond ±4 for two periods triggers model re-selection; old model
  fails silently otherwise.
- **Phantom inventory** (system 200, shelf 40): suspect when service drops
  despite "adequate" stock; cycle-count items stocking out against system.
- **MOQ conflict** (EOQ 150 vs MOQ 500): consolidate vendor orders to
  dollar minimums, negotiate MOQ, or accept overage only if holding cost
  beats alternative sourcing — quantified, not silent.
- **Holiday shift** (Easter March↔April): align to weeks-relative-to-
  holiday, not calendar weeks (Week 13 vs 16 breaks both years).

Escalation chain with clocks: planner → planning manager (24h) → director
supply-chain planning (48h) → VP supply chain (72h+, or any A-item
stockout at an enterprise customer). Verify each cycle: segmentation
current, cleansed history, WMAPE/bias by segment, SS includes lead-time
variability, promo layers separated, MOQ impact stated, triggers checked.
