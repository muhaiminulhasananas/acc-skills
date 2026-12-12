# energy-procurement — detailed reference 1

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Energy Procurement

_Source area: `SKILL.md`._

Energy decisions are portfolio decisions: price, volume shape, term, flexibility and counterparty risk trade against each other. Compare options on total delivered cost under several load and price scenarios, not on headline rate alone. Applied to **Energy Procurement**, that means naming the exact inputs, outputs and failure modes before touching anything.

## Role and Context

_Source area: `SKILL.md`._

**Role and Context** is where this skill earns its keep: energy decisions are portfolio decisions: price, volume shape, term, flexibility and counterparty risk trade against each other. Compare options on total delivered cost under several load and price scenarios, not on headline rate alone.

**Procedure**

1. Price flexibility (swing, ratchets, termination) explicitly.
2. Document assumptions so the decision can be audited later.
3. Build the load profile from interval data, not monthly totals.
4. Separate energy, demand, transmission, taxes and fees.
5. Model at least base, high-price and low-volume scenarios.
6. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.

## When to Use

_Source area: `SKILL.md`._

Energy decisions are portfolio decisions: price, volume shape, term, flexibility and counterparty risk trade against each other. For **When to Use**, write the expected behaviour down first, then implement to that note. Compare options on total delivered cost under several load and price scenarios, not on headline rate alone.

## How It Works

_Source area: `SKILL.md`._

Start **How It Works** from the contract, not from habit. Energy decisions are portfolio decisions: price, volume shape, term, flexibility and counterparty risk trade against each other. Compare options on total delivered cost under several load and price scenarios, not on headline rate alone.

## Examples

_Source area: `SKILL.md`._

Start **Examples** from the contract, not from habit. Energy decisions are portfolio decisions: price, volume shape, term, flexibility and counterparty risk trade against each other. Compare options on total delivered cost under several load and price scenarios, not on headline rate alone. Concretely, `ERCOT`, `2MW`, `500kW`, `2MWh` must keep their documented meaning.

## Core Knowledge

_Source area: `SKILL.md`._

**Core Knowledge** is where this skill earns its keep: energy decisions are portfolio decisions: price, volume shape, term, flexibility and counterparty risk trade against each other. Compare options on total delivered cost under several load and price scenarios, not on headline rate alone.

**Procedure**

1. Separate energy, demand, transmission, taxes and fees.
2. Model at least base, high-price and low-volume scenarios.
3. Price flexibility (swing, ratchets, termination) explicitly.
4. Document assumptions so the decision can be audited later.
5. Build the load profile from interval data, not monthly totals.
6. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.

## Pricing Structures and Utility Bill Anatomy

_Source area: `SKILL.md`._

Start **Pricing Structures and Utility Bill Anatomy** from the contract, not from habit. Energy decisions are portfolio decisions: price, volume shape, term, flexibility and counterparty risk trade against each other. Compare options on total delivered cost under several load and price scenarios, not on headline rate alone. Concretely, `HVAC`, `NYISO`, `5 hours` must keep their documented meaning.

**Key specifics to preserve**

- `HVAC` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `NYISO` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `5 hours` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Procurement Strategies

_Source area: `SKILL.md`._

Energy decisions are portfolio decisions: price, volume shape, term, flexibility and counterparty risk trade against each other. Compare options on total delivered cost under several load and price scenarios, not on headline rate alone. Applied to **Procurement Strategies**, the concrete surface is `ERCOT`, `5 MW`, `3 MW`, `2 MW`.

## Demand Charge Management

_Source area: `SKILL.md`._

Energy decisions are portfolio decisions: price, volume shape, term, flexibility and counterparty risk trade against each other. For **Demand Charge Management**, write the expected behaviour down first in terms of `ERCOT`, `500 kW`, `2 MWh`, `1 MW`, `6 MW`, `4 MW`, `4.8 MW`, then implement to that note. Compare options on total delivered cost under several load and price scenarios, not on headline rate alone.

## Renewable Energy Procurement

_Source area: `SKILL.md`._

**Renewable Energy Procurement** is where this skill earns its keep: energy decisions are portfolio decisions: price, volume shape, term, flexibility and counterparty risk trade against each other. The identifiers that pin it down are `VPPA`, `ISDA`, `1 MWh`, `node and`. Compare options on total delivered cost under several load and price scenarios, not on headline rate alone.

**Key specifics to preserve**

- `VPPA` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ISDA` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `1 MWh` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `node and` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Load Profiling

_Source area: `SKILL.md`._

Start **Load Profiling** from the contract, not from habit. Energy decisions are portfolio decisions: price, volume shape, term, flexibility and counterparty risk trade against each other. Compare options on total delivered cost under several load and price scenarios, not on headline rate alone. Concretely, `HVAC` must keep their documented meaning.

## Market Structures

_Source area: `SKILL.md`._

Energy decisions are portfolio decisions: price, volume shape, term, flexibility and counterparty risk trade against each other. Compare options on total delivered cost under several load and price scenarios, not on headline rate alone. Applied to **Market Structures**, the concrete surface is `ERCOT`, `CAISO`, `NYISO`, `MISO`, `VPPA`, `node pays`, `node and`.

## Sustainability Reporting

_Source area: `SKILL.md`._

Energy decisions are portfolio decisions: price, volume shape, term, flexibility and counterparty risk trade against each other. For **Sustainability Reporting**, write the expected behaviour down first in terms of `RE100`, then implement to that note. Compare options on total delivered cost under several load and price scenarios, not on headline rate alone.

## Risk Management

_Source area: `SKILL.md`._

Start **Risk Management** from the contract, not from habit. Energy decisions are portfolio decisions: price, volume shape, term, flexibility and counterparty risk trade against each other. Compare options on total delivered cost under several load and price scenarios, not on headline rate alone.
