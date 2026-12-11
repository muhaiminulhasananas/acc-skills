---
name: startup-pitch-deck
description: Phase 5 of startup — turn the business plan into a 10-slide pitch deck in the order investors expect: title, problem, solution, market, competition, business model, go-to-market, team, financials, the ask. One self-contained 16:9 deck in brand colours, with real charts drawn from the numbers. Lints it: 35 words or fewer a slide, one idea a slide, a use of funds that adds up to the raise, and every number traced to the plan, model, market or competitor files.
---

# Pitch Deck (Startup, Phase 5)

Turn the plan into the ten slides an investor flips through in three minutes. Each slide carries one idea in a line or two, and the numbers come from the files, not from memory: the competitors' weak points from their own reviews, the market from sourced inputs, the unit economics and the three years of revenue from the model, the use of funds from the raise. A good deck earns a meeting; it does not guarantee a check. Investors decide.

## Inputs

- `plan.json` (after the business-plan phase built it, with every check passing) plus `model.json`, `market.json`, `competitors.json`, `config.json` for the lint.
- The data folder path (`<task-folder>/startup/`).

## The ten slides

| # | slide | what is on it |
| --- | --- | --- |
| 1 | Title | the name, the tagline, the raise and the instrument, the founder |
| 2 | The problem | the problem line and the competitors' review evidence ("106 of 341") |
| 3 | The solution | the solution line and up to 3 points |
| 4 | The market | the market line and TAM, SAM, SOM (circles not to scale), with sources |
| 5 | Competition | one card per competitor (rating, ratings, weak point) and yours |
| 6 | Business model | price, what you keep, contribution, LTV:CAC, CAC payback |
| 7 | Go to market | the line and up to 3 numbered steps |
| 8 | Team | the people in `plan.json`, with initials |
| 9 | Financials | revenue for years 1 to 3 as bars, breakeven month, peak burn |
| 10 | The ask | the ask line, the instrument, the use of funds as bars with shares |

## Steps

1. Make sure the business-plan phase has built `plan.json` with every check passing. The deck refuses a plan without numbers.
2. Draft the ten slides from each section's `pitch` and `points` and read them back to the founder. Tight lines win: if a slide runs long, shorten the section's `pitch` or `points` in `plan.json` and rebuild the plan.
3. Ask for the brand colours (or keep the ones in `plan.json`), then build the deck with the artifact tools: one 10-slide 16:9 deck, inline styling, arrow-key navigation, a print stylesheet that saves to PDF one slide a page. Real charts drawn from the numbers (bars for revenue and use of funds) — never a stock chart. If the founder also wants a Google Slides version, build it from the same slides with the google_slides connector.
4. Run the lint and fix everything it lists. Numbers are fixed at their source (the model, the market file), never by editing the deck.

## The lint

- **35 words or fewer** in a slide's body. The title, the footnote and the page number do not count.
- **One idea a slide**: a lead of at most 2 sentences and at most 3 points.
- **The ask adds up**: the use of funds equals the raise.
- **Every number traces**: each number shown (rounded is fine) is in `plan.json`'s numbers, `model.json`, `market.json`, `competitors.json` or `config.json`. Years and counts of 10 or less are not checked.
- **Nothing missing**: no empty slide, no market, competition, business model, financials or ask slide without its data, no team, no stale plan (the plan must not be older than the model).

## Rules

- No slide promises funding, returns or a valuation. The financials slide says the projections are the founder's own assumptions, not a forecast. Not investment advice.
- Every number on a slide comes from a file. Change numbers at their source.
- Real people on the team slide, with their real roles.
- The deck loads nothing from the internet: it works offline and in any inbox preview.

## Return contract

Return to the coordinator: the ten slides with word counts, the lint result (clean, or what was fixed), and the deck's artifact link.
