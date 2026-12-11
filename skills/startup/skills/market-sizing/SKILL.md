---
name: startup-market-sizing
description: Phase 2 of startup — size the market the way investors check it: TAM top-down (population x share x spend a year), SAM bottom-up (customers you can reach x purchases a year x price) and SOM (the share of SAM you can win in N years, with a stated reason). Every input carries a source; SOM <= SAM <= TAM is enforced. Writes market.json for the plan and the deck.
---

# Market Sizing (Startup, Phase 2)

Turn "a huge market" into three numbers an investor can check. The total market (TAM) is everyone who could buy, top-down from public data. The market you can serve (SAM) is built bottom-up from the customers you can actually reach, how often they buy and your price. The share you can win (SOM) is a slice of SAM over a few years, with the reason written next to it. Every input says where it came from, and the guesses are labelled as guesses so nobody mistakes them for facts.

## Inputs

- The startup idea, the launch geography, the price and the unit (from `config.json`).
- The data folder path (`<task-folder>/startup/`).

## The method

- **TAM, top-down:** population x share x spend a year.
- **SAM, bottom-up:** customers x purchases a year x price.
- **SOM:** a share of SAM within N years (1 to 10), with a real-sentence reason: who switches, why, how you reach them.
- All yearly, exact decimal math, rounded half up to the currency unit.
- **SOM <= SAM <= TAM.** A result that breaks it is refused — fix the inputs, never the order. When SAM changes, SOM is recomputed from its share.
- **A source on every input.** A URL, a named publication, or "assumption: <why>". "google", "TBD", "ChatGPT", a single word, or an assumption without its reason are refused.
- **A reason on every SOM.** A SOM over 10% of SAM gets a note: be ready to defend it.
- **Facts are not math.** Keep cited facts (an industry total, a population share) with their sources, so the plan and deck can quote them.

## Steps

1. Find the real numbers first with `browser.search`: a trade association report, census or government data, a public filing. Open the page and keep its name or URL. **Never use a number you could not open.**
2. Compute the TAM top-down from those numbers. Where there is no public number, write an assumption with its reason, and tell the founder.
3. Compute the SAM bottom-up from the customers you can reach at launch, how often they buy (match the model's orders per customer) and your price.
4. Set the SOM: a share of SAM in N years, with the reason. Keep it in line with the model's customers in year N.
5. Record the headline facts the deck will quote, with their sources.
6. Check the chain (SOM <= SAM <= TAM, every input sourced, every SOM reasoned), write `market.json` (tam, sam, som, currency, method, formulas, inputs with name/value/unit/source/kind/level, SOM share, years and reason, cited facts), then read the three numbers and every assumption back to the founder.

## Rules

- Never make up a statistic, never pass off an assumption as a fact, never inflate a share to make the slide bigger.
- Estimates from the founder's inputs, not a forecast. Not investment advice.
- The market will not turn into revenue on its own — say so when the numbers are quoted.

## Return contract

Return to the coordinator: TAM, SAM, SOM (with currency and years), every assumption labelled, the cited facts, and the `market.json` path.
