# energy-procurement — detailed reference 2

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Decision Frameworks

_Source area: `SKILL.md`._

Start **Decision Frameworks** from the contract, not from habit. Energy decisions are portfolio decisions: price, volume shape, term, flexibility and counterparty risk trade against each other. Compare options on total delivered cost under several load and price scenarios, not on headline rate alone.

## Procurement Strategy Selection

_Source area: `SKILL.md`._

Energy decisions are portfolio decisions: price, volume shape, term, flexibility and counterparty risk trade against each other. Compare options on total delivered cost under several load and price scenarios, not on headline rate alone. Applied to **Procurement Strategy Selection**, that means naming the exact inputs, outputs and failure modes before touching anything.

**Procedure**

1. Price flexibility (swing, ratchets, termination) explicitly.
2. Document assumptions so the decision can be audited later.
3. Build the load profile from interval data, not monthly totals.
4. Separate energy, demand, transmission, taxes and fees.
5. Model at least base, high-price and low-volume scenarios.
6. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.

## PPA Evaluation

_Source area: `SKILL.md`._

Energy decisions are portfolio decisions: price, volume shape, term, flexibility and counterparty risk trade against each other. Compare options on total delivered cost under several load and price scenarios, not on headline rate alone. Applied to **PPA Evaluation**, the concrete surface is `ERCOT`, `CAISO`, `VPPA`, `node and`.

## Demand Charge Mitigation ROI

_Source area: `SKILL.md`._

Start **Demand Charge Mitigation ROI** from the contract, not from habit. Energy decisions are portfolio decisions: price, volume shape, term, flexibility and counterparty risk trade against each other. Compare options on total delivered cost under several load and price scenarios, not on headline rate alone.

## Market Timing

_Source area: `SKILL.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Applied to **Market Timing**, that means naming the exact inputs, outputs and failure modes before touching anything.

## Key Edge Cases

_Source area: `SKILL.md`._

Energy decisions are portfolio decisions: price, volume shape, term, flexibility and counterparty risk trade against each other. For **Key Edge Cases**, write the expected behaviour down first in terms of `ERCOT`, `VPPA`, `5 MW`, `12 MW`, then implement to that note. Compare options on total delivered cost under several load and price scenarios, not on headline rate alone.

## Communication Patterns

_Source area: `SKILL.md`._

Start **Communication Patterns** from the contract, not from habit. Energy decisions are portfolio decisions: price, volume shape, term, flexibility and counterparty risk trade against each other. Compare options on total delivered cost under several load and price scenarios, not on headline rate alone.

## Supplier Negotiations

_Source area: `SKILL.md`._

Start **Supplier Negotiations** from the contract, not from habit. Energy decisions are portfolio decisions: price, volume shape, term, flexibility and counterparty risk trade against each other. Compare options on total delivered cost under several load and price scenarios, not on headline rate alone.

**Procedure**

1. Price flexibility (swing, ratchets, termination) explicitly.
2. Document assumptions so the decision can be audited later.
3. Build the load profile from interval data, not monthly totals.
4. Separate energy, demand, transmission, taxes and fees.
5. Model at least base, high-price and low-volume scenarios.
6. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.

## Internal Stakeholders

_Source area: `SKILL.md`._

Energy decisions are portfolio decisions: price, volume shape, term, flexibility and counterparty risk trade against each other. For **Internal Stakeholders**, write the expected behaviour down first in terms of `RE100`, `000 MWh`, `400 kW`, then implement to that note. Compare options on total delivered cost under several load and price scenarios, not on headline rate alone.

## Escalation Protocols

_Source area: `SKILL.md`._

Energy decisions are portfolio decisions: price, volume shape, term, flexibility and counterparty risk trade against each other. Compare options on total delivered cost under several load and price scenarios, not on headline rate alone. Applied to **Escalation Protocols**, the concrete surface is `24 hours`, `48 hours`.

**Key specifics to preserve**

- `24 hours` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `48 hours` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Escalation Chain

_Source area: `SKILL.md`._

**Escalation Chain** is where this skill earns its keep: energy decisions are portfolio decisions: price, volume shape, term, flexibility and counterparty risk trade against each other. The identifiers that pin it down are `24 hours`, `48 hours`. Compare options on total delivered cost under several load and price scenarios, not on headline rate alone.

## Performance Indicators

_Source area: `SKILL.md`._

Forms are a state machine, not a bag of fields: pristine/dirty, touched, valid/invalid, submitting, and server-rejected states all need deliberate handling. Validate on the client for speed of feedback and again on the server for truth. Applied to **Performance Indicators**, the concrete surface is `RE100`, `ICAP`, `90 days`, `30 days`.

**Key specifics to preserve**

- `RE100` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ICAP` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `90 days` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `30 days` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Additional Resources

_Source area: `SKILL.md`._

**Additional Resources** is where this skill earns its keep: derived state should be computed, not stored and synchronised by hand. Keep a single source of truth, derive everything else, and reserve side effects for genuine external interactions (logging, DOM, network) rather than state propagation.
