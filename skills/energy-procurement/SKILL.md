---
name: energy-procurement
description: Procure electricity and natural gas for commercial and industrial facilities — tariff and rate-schedule optimisation, demand-charge mitigation, supplier RFPs, fixed/index/block-and-index hedging, renewable PPA and REC evaluation, energy budgets and sustainability reporting. Use when buying energy across sites, cutting demand charges, evaluating a PPA offer, or building a hedge strategy and budget forecast.
---

# Energy Procurement

Energy buying is a risk decision disguised as a price decision. The cheapest
$/MWh offer can still be the wrong buy if it concentrates volume in one
expiry, leaves peak demand unmanaged, or exposes the budget to a weather
spike. Optimise total cost of energy at an agreed risk level — not the
headline rate.

## Start with load, not offers

1. **Profile each site** from interval meter data (15-minute kWh/kW): load
   factor, peak timing, seasonality, growth or closure plans. A flat
   24/7 plant and a daytime office are different products; do not buy them
   the same way.
2. **Read the current bill anatomically**: energy, capacity, transmission,
   distribution, ancillaries, demand charges, taxes/riders. Identify which
   components a supplier contract can actually move and which are pass-through.
3. **Check the tariff before the market**: rate-schedule switching, demand
   response enrolment, power-factor penalties, and ratchet clauses often
   save money with zero market risk.

## Structuring supply

- **Fixed**: budget certainty, pays a risk premium. Fits sites where variance
  hurts more than overpaying slightly.
- **Index**: market exposure, lowest expected cost over time, real variance.
  Needs a finance owner who accepts monthly swings.
- **Block-and-index / shaped**: fix the predictable base load, float the
  variable remainder. Usually the right answer for mixed portfolios.
- **Layer and stagger**: split volume across start dates and tenors so no
  single market day prices the whole portfolio. Never let all sites expire
  into the same month by accident.

## Running an RFP

Specify product, volume shape, term options, credit terms, and who bears
capacity/ancillary changes — identically for every bidder, or bids are not
comparable. Evaluate on **total cost of energy** (all components plus risk
premium and contract flexibility: swing tolerance, termination, assignment),
not the energy line alone. Record why the winner won in terms finance can
audit later.

## Demand charges

Find the handful of intervals that set the peak; demand cost is decided by
minutes, not months. Compare, with payback maths: load shifting/curtailment,
battery storage sized to the peak shape (kW and duration both matter),
power-factor correction, and operational changes (staggered equipment
starts). Include ratchets: one bad peak can bill for 11 following months.

## Renewables: PPA and RECs

For a PPA, model against forward curves, then stress it: basis risk between
the project node and your settlement hub, curtailment, shape mismatch
(solar noon vs your evening peak), and counterparty/term risk over 10–20
years. Present risk-adjusted NPV with high/low gas-price scenarios, not a
single savings number. For RECs, verify vintage, registry, additionality
claims, and that certificates are retired in your name — an unretired REC is
a receipt, not a claim. Keep sustainability reporting consistent with what
was actually bought; do not let marketing outrun the registry.

## Budgeting and monitoring

Forecast by site and component, track hedge position (% fixed by period),
and report variance monthly with causes split into price, volume, and
weather. Define trigger events in advance (market move %, new site, load
change) that reopen the hedge decision, so rebalancing is a policy, not a
panic.

## Worked example

A plant paying $28/kW on a 2 MW peak: interval data shows the peak is set
by a 40-minute morning start-up overlap, 9 days a year. Options priced:
stagger starts (near-zero capex, removes ~300 kW), 500 kW/2 MWh battery
(covers the window, payback from demand savings plus arbitrage), power
factor already 0.97 (no gain). Recommendation leads with the operational
fix, battery second — cheapest reliable kW first.

## Pitfalls

- Comparing bids with different pass-through treatment as if equal.
- Locking 100% fixed at a market peak to "be safe", or 100% index with no
  variance owner.
- Sizing storage on energy (MWh) while the bill is set by power (kW).
- Signing a long PPA on a single-point savings estimate.

## Verification gate

Every recommendation shows: load basis, total-cost comparison, risk exposure
before/after, contract flexibility, and the assumption that would flip the
decision. If one of those is missing, it is an opinion, not procurement.

## Detailed reference index

The reference files below expand every topic of this skill with procedures,
worked examples, decision tables, edge cases and verification checklists.
Read the entry for the exact topic you are touching before improvising.

- [references/deep-01.md](references/deep-01.md)
- [references/deep-02.md](references/deep-02.md)

- [references/core-depth.md](references/core-depth.md) — hand-written core depth: decision tables, worked examples, verification

### Topic coverage

- Energy Procurement
- Role and Context
- When to Use
- How It Works
- Examples
- Core Knowledge
- Pricing Structures and Utility Bill Anatomy
- Procurement Strategies
- Demand Charge Management
- Renewable Energy Procurement
- Load Profiling
- Market Structures
- Sustainability Reporting
- Risk Management
- Decision Frameworks
- Procurement Strategy Selection
- PPA Evaluation
- Demand Charge Mitigation ROI
- Market Timing
- Key Edge Cases
- Communication Patterns
- Supplier Negotiations
- Internal Stakeholders
- Escalation Protocols
- Escalation Chain
- Performance Indicators
- Additional Resources
