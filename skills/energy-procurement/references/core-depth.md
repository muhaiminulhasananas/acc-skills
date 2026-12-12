# Core depth: buying energy on total cost and risk

## Read the bill before the market

A utility bill decomposes into energy (kWh), demand (peak kW, often
with ratchets that bill a percentage of a prior peak for months),
transmission/distribution, capacity/ICAP charges, taxes and fees.
Sites with low load factor (average ÷ peak) pay demand charges on
capacity they rarely use — for them, peak shaving beats a cheaper
energy rate. Build the load profile from interval data; monthly
totals hide the peaks that set the bill.

Worked example: average 2 MW, peak 4.8 MW → load factor 0.42, annual
energy ≈17,520 MWh. Cutting peak by 500 kW at $15/kW-month saves
$90,000/year before ratchet effects — often more than a 5% energy-rate
improvement on the same site. Run the numbers with the calculator
script before negotiating anything.

## Strategy selection

| Situation | Lean toward |
|---|---|
| Stable load, risk-averse, budget certainty prized | fixed price, longer term |
| Volatile load or growth/closure uncertainty | indexed with caps/collars, swing tolerance |
| Large flexible load, market expertise in-house | block-and-index, demand response |
| Sustainability mandate with additionality | PPA/VPPA with credible RECs |
| Spiky load, high demand charges | peak shaving, storage, load shifting first |

Compare on total delivered cost under base, high-price and low-volume
scenarios. Price the flexibility: swing bands, ratchet relief,
termination and assignment clauses are worth money.

## PPA evaluation

Model degradation, escalation on both sides, discount rate, basis
between hub and delivery point, curtailment, and who bears shape risk
when generation does not match load. The break-even grid escalation —
the rate at which grid and PPA NPVs cross — is the single most honest
number in the deck; if it requires heroic grid inflation, say so.
VPPAs add settlement and accounting complexity (derivative treatment)
that finance must bless early. RE100-style claims need contractual
instruments retired in the right registry and vintage.

## Markets and timing

Regulated vs deregulated structures decide what is even negotiable.
In ISO markets (ERCOT, CAISO, MISO, NYISO) capacity, congestion and
ancillary charges move independently of energy. Market timing is
mostly risk management: ladder purchases, set trigger levels in
advance, and never let a contract expiry force a spot purchase in a
spike. Document assumptions so the decision survives audit and staff
turnover.

## Negotiation and escalation

Negotiate total cost and terms, not headline rate: demand ratchets,
true-ups, change-in-law pass-throughs, credit terms, renewable
attributes. Internal stakeholders get scenario tables and the
assumption log, not a single-point forecast. Escalate when exposure
exceeds mandate, counterparty credit weakens, or load changes
materially (new line, closure, EV fleet) — the contract should have
reopeners for exactly those events.

## Verification

- [ ] Model reconciles to recent invoices within a few percent.
- [ ] Sensitivity table names the assumption that flips the decision.
- [ ] Contract terms match modelled terms clause by clause.
- [ ] Demand-charge exposure and ratchets are explicitly priced.
- [ ] Sustainability claims trace to retired instruments.
