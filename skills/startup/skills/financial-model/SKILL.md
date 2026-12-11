---
name: startup-financial-model
description: Phase 3 of startup — build the 36-month financial model behind a raise: customers, orders, GMV, revenue, contribution, payroll, CAC, opex, net and cash, month by month, then runway, the breakeven month, peak burn and the unit economics (contribution per order, CAC payback, LTV:CAC). Checks the use of funds adds up to the raise and exports a CSV. Writes model.json and model.csv for the plan and the deck.
---

# Financial Model (Startup, Phase 3)

Turn a handful of assumptions into the 36 months an investor will ask about. The founder says what one order costs, how much of it is kept, how many customers are won and lost, who is hired and when, and how much is being raised. The arithmetic runs every month, to the cent, and says when the money runs out, when the business pays for itself and what each customer is worth. Every number traces back to an assumption the founder can change and defend. It is a plan, not a forecast: the model is only as honest as its inputs.

## Inputs

- `assumptions.json` in the data folder (create it with the founder if it does not exist): company, currency, unit, start month, cash at start, raise, raise month, price, take rate, per-order costs, customers (starting, new in month 1, monthly growth rate per year, monthly churn, orders per customer a month), CAC, payroll (role, monthly pay, start month) + overhead %, monthly opex, one-off costs, use of funds.
- The data folder path (`<task-folder>/startup/`).

## The method (per month)

Customers = last month's minus churn plus the new ones. Orders = customers x orders a month. GMV = orders x price. Revenue = GMV x take rate. Contribution = revenue minus the per-order costs. Opex = payroll with overhead + marketing (new customers x CAC) + monthly opex + any one-off cost that month. Net = contribution minus opex. Cash = last month's cash + net (+ the raise when it lands). Customers and orders round half up to whole numbers; money is exact to the cent. The currency comes from `config.json` — never assume dollars.

- **Breakeven month**: the first month with net at or above 0 that every later month keeps. A single good month does not count.
- **Peak burn**: the biggest monthly loss, and the month it happens.
- **Runway**: the months the cash covers before it first goes below 0. If it never does in 36 months, say the cash lasts all 36.
- **Unit economics**: revenue per order = price x take rate. Contribution per order = that minus the costs of one order. CAC payback = CAC / (contribution per order x orders a month). LTV = monthly contribution per customer / monthly churn. LTV:CAC = LTV / CAC (most seed investors look for 3x or more).
- **Use of funds**: must add up to the raise to the cent, or say by how much it is short or over.

## Steps

1. If `assumptions.json` does not exist, create it and walk the founder through every field in plain words. Replace any example numbers; never keep a number the founder did not confirm.
2. Ask where each number comes from (a pilot, a quote, a competitor's public price). Note the source next to it. Guesses are fine if they are called guesses.
3. Compute with `muse.exec` + Python: write the calculation as a small script in the data folder (so it can be re-run and audited) and run it — never hand-compute 36 months in chat. Read back the yearly table, the unit economics, breakeven, peak burn and runway.
4. If the cash runs out before breakeven, say so plainly and show the two levers: raise more, or cut the plan (slower hiring, lower CAC). Never tweak an assumption on your own to make the picture prettier.
5. Check the use of funds against the raise until it adds up. Write `model.json` (assumptions, 36 monthly rows, summary, unit economics) and `model.csv` (one column per line item). If the founder wants a spreadsheet, build it from the same CSV with the google_sheets connector.
6. Hand off to the business-plan phase, which pulls these numbers into the plan.

## Rules

- Every number comes from `assumptions.json`. Nothing is looked up or invented by the computation.
- Projections from the founder's own assumptions, not a forecast and not a promise of funding. Not investment advice.
- Show the bad months as clearly as the good ones: burn, the low point, a runway that ends.
- Never change an assumption to hit a target without saying so and getting the founder's yes.

## Return contract

Return to the coordinator: the year 1–3 table, the unit economics, breakeven month, peak burn, runway, whether the use of funds adds up, and the `model.json` / `model.csv` paths.
