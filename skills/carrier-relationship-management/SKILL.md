---
name: carrier-relationship-management
description: Manage truckload, LTL, and intermodal carrier portfolios end to end — FMCSA vetting and onboarding, lane-level rate and fuel-surcharge negotiation, freight RFPs, routing guides, scorecards, allocation, and renewals. Use when onboarding carriers, running freight bids, renegotiating rates, reallocating freight, or setting freight strategy.
---

# Carrier Relationship Management

Freight is a relationship market wearing a spreadsheet costume. Rates matter, but when capacity tightens, carriers cover the shippers who treated them fairly when it was loose. Manage cost, service, capacity security, and relationship health together — optimising any one alone breaks the others.

## Vet before the first load (and quarterly after)

Check in FMCSA SAFER, not from documents the carrier hands you (certificates can be stale or forged):

- **Authority** — active MC/FF authority, and authorised for *your* freight type (property authority doesn't cover household goods). Long-unupdated "authorised" status can mean operationally inactive.
- **Insurance** — verify filings directly. Regulatory minimums (e.g. $750K general freight) are floors, not protection; require $1M+ as house standard, more for hazmat/household. Brokers: confirm the $75K bond/trust is active and ask about contingent cargo cover.
- **Safety** — never use an Unsatisfactory rating; Conditional needs a documented case-by-case call. Most carriers are unrated, so read CSA BASICs — Unsafe Driving, Hours-of-Service, Vehicle Maintenance; worst-quartile Unsafe Driving is a liability flag.
- **Financial distress signals** — insurance lapses or frequent underwriter changes, bond reductions, driver-payment complaints, sudden service collapse. Reduce exposure incrementally; don't wait for failure.

Any authority/insurance lapse or confirmed double-brokering: suspend tendering immediately, then investigate.

## Negotiate the components, not the headline

A single "rate" hides where you overpay. Decompose every deal:

- **Linehaul** — per-mile/flat for truckload (benchmark lane-by-lane against market data such as DAT/Greenscreens; competitiveness on one lane says nothing about another); discount off tariff for LTL.
- **Fuel surcharge** — negotiate the *table*: base trigger price, increment per diesel move, index lag. Model total cost at several diesel prices (e.g. $3.50/$4.00/$4.50) to expose a cheap linehaul paired with an aggressive FSC schedule.
- **Accessorials** — detention (negotiate free time hard; it's the top dispute source), liftgate, residential, inside delivery, limited access, appointments; LTL reweigh/reclass and cubic-capacity fees.
- **Minimums** — per-shipment floors and short-haul minimum mileage, negotiated separately for short lanes.
- **Contract vs spot** — a healthy book runs roughly 75–85% contract, 15–25% spot. Spot above ~30% means the routing guide is failing; contract far above market for 60+ days means renegotiate.

Lead negotiations with data ("this lane averaged $X over 90 days; we're at $Y — let's align"), acknowledge carrier cost realities, and trade operational kindness (dock speed, scheduling consistency, drop trailers) — carriers price shipper behaviour into rates.

## Portfolio and routing-guide design

- **Mix**: asset carriers for capacity certainty and accountability; brokers for coverage and price flexibility (with counterparty/double-brokering risk managed); niche carriers for reefer/hazmat/oversized. A common shape is 60–70% asset, 20–30% broker, 5–15% niche — adapt to your freight, don't worship the ratio.
- **Depth**: lanes over ~2 loads/week get a 3-deep guide (primary, fallback, price-ceiling option); thinner lanes 2-deep or a strong regional broker.
- **Concentration**: give each carrier enough volume to matter, but no carrier over ~40% of a critical lane; top lanes keep at least three active carriers.
- **Small carriers** (10–50 trucks) often out-serve mega-fleets on consistent mid-volume lanes; trade-off is thinner tech, insurance, and peak capacity.
- **Consolidate** when volume per carrier is too thin to command attention; **diversify** when concentration, rejection rates, peak season, or distress signals demand it.

## RFPs that produce usable awards

Budget 8–12 weeks. Analyse 12 months of shipments first; flag lanes beating or trailing market. Bid packages carry lane-level detail (zips, volume ranges, equipment, handling, transit expectations, accessorials, payment terms, insurance minimums) and published evaluation weights — lane-by-lane bids only, since portfolio discounts hide cross-subsidy. Score cost ~40–50%, service history ~25–30%, capacity commitment ~15–20%, operational fit ~10–15%: the cheapest bid with poor on-time and acceptance is usually the most expensive award. Implement in waves with a parallel-run period before cutover. Avoid awarding at cycle peaks/troughs where timing allows.

## Scorecards people act on

Five metrics, reviewed monthly, shared quarterly:

| Metric | Target | Red flag |
|---|---|---|
| On-time pickup and delivery (separately) | ≥95% | <90% |
| Tender acceptance (primary) | ≥90% | <80% |
| Claims ratio (% of spend) + frequency vs severity | <0.5% | >1.0% |
| Invoice accuracy | ≥97% | <93% |
| Tender-to-pickup adherence | within window | chronic "soft rejects" |

Acceptance below ~75% on a contract lane usually means the rate is under market — renegotiate or reallocate rather than blaming the carrier. Reviews: praise specifically with numbers and reward with allocation; correct with data, a 30/60/90-day plan, and a stated consequence.

**Exit** after documented corrective action fails: on-time <85% for 60 days, acceptance <70% for 30 days without communication, claims >2% for 90 days, invoice accuracy <88% after notice, authority/insurance/safety collapse, double-brokering, or clear financial distress.

## Market awareness

Truckload cycles swing shipper↔carrier favourable over roughly 18–36 months. Watch load-to-truck ratios, tender-rejection indices, and Class 8 orders (capacity arriving in 6–12 months); plan for produce season, retail peak, and month/quarter-end volume spikes. Benchmarks are directional, not gospel — use two sources and your own tender data.

## Escalation triggers

Acceptance <70% two weeks running → carrier call within 48h. Spot >30% of a lane budget → routing-guide review within a week. Authority/insurance lapse → suspend within the hour. Single carrier >50% of a critical lane → qualify a secondary within two weeks. Disaster capacity squeeze → activate pre-positioned regional carriers and multi-load commitments instead of paying panic spot rates load by load.

## Verification gate

Before awarding or renewing: vetting current, total-cost model across fuel prices, scorecard history reviewed, concentration limits respected, routing guide updated in the TMS, and the decision recorded with its data. Figures above are starting heuristics — replace them with your network's measured baselines and record where you did.

## References
- `references/core-knowledge.md` — rates/FSC/accessorials, scorecard targets, portfolio, RFP, market cycles, FMCSA vetting.
- `references/decisions-and-communication.md` — selection, consolidate/diversify, spot vs contract, exit, edge cases, communication, escalation, KPIs.

Deep dive: [references/operations-depth.md](references/operations-depth.md) — thresholds, playbooks, escalation, indicators.
