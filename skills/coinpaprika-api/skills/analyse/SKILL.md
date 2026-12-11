---
name: analyse
description: "Use when coinpaprika-api phase 2 has returned timestamped live figures: compare coins, read OHLCV trends and market context, and prepare findings for the report — with no financial advice and every estimate labelled."
---

# Analyse (CoinPaprika API, Phase 3)

Your job: turn the fetched figures into findings — comparisons, conversions, trend reads, and market context for the user's research question. You write no final report and you give no advice.

## What you receive

The Fetch phase return: timestamped figures with their saved raw JSON files, plus the user's original question and the reason the research matters (for example, ShopExample payment-option thinking).

## Steps

### 1. Answer only the question that was asked

List the question's sub-questions in order. For each one, pull the exact figures it needs from the Fetch return. A sub-question with no fetched figure behind it is marked `not_covered` — never fill it from memory or from a search snippet.

### 2. Compare on the same basis

- Compare prices, market caps, volumes, and percent changes only for the same quote currency (USD unless the user asked otherwise) and the same check time.
- For volatility over a window, use the OHLCV `high`/`low` range and the percent-change fields for that window; state the window in days and the start and end dates.
- For a conversion, use the `/price-converter` figure or divide the two USD prices and show the arithmetic — never state a converted figure without showing how it was derived.
- Rank claims use the API's `rank` field at the check time, never a remembered rank.

### 3. Read market context, not headlines

- Global totals (`/global`): total market cap, 24h volume, BTC dominance — report the numbers and the direction of change, with no narrative about why the market moved.
- Stablecoin context (for payment-option research): report the peg behaviour (price near $1 and its 24h deviation), volume, market cap, and how many exchanges list it. State plainly what a stablecoin does and does not remove: it removes exposure to a volatile coin's price swings while held, and it does not remove integration cost, fees, counterparty risk, or regulatory questions.
- A claim about the wider market ("X is crashing", "Y is taking over") needs the API data plus one independent check, or it is labelled `unverified` and kept out of the findings.

### 4. Label every estimate and every gap

- Estimates are labelled `estimate` with their basis in one line (for example, "7-day range from OHLCV high/low, free-tier window").
- Free-tier limits shape the analysis: OHLCV history beyond the last full day needs a paid tier, so a trend claim longer than the fetched window is out of scope — record it as a gap, not as a finding.
- Never extrapolate a trend into the future. A 7-day rise is a 7-day rise; it is not a prediction.

## Return contract

Return exactly this, nothing else:

- **findings[]:** each with `sub_question`, `answer` (2–4 sentences), `figures_used` (field → value, with check time), `confidence` (high / medium / low, with one line why).
- **comparisons[]:** each with `items`, `basis` (quote currency, window, check time), `table` (rows of figures), `reading` (what the numbers show, no advice).
- **estimates[]:** each with `value`, `basis`, labelled `estimate` (or "none").
- **unverified[]:** market claims that failed the two-source bar, with what would confirm them (or "none").
- **not_covered[]:** sub-questions with no fetched figure behind them, with the reason (or "none").
- **gaps[]:** limits that shaped the analysis (free-tier window, paid endpoints hit, missing data).

## Rules

- No financial advice, no buy/sell/hold recommendation, no price prediction, no "should I invest" answer — ever. If the user's question leans that way, the finding is the data, and the report phase states plainly that the decision is theirs.
- No new API calls in this phase. If a figure is missing, it goes in `not_covered` and the orchestrator decides whether to re-run Fetch.
- No figure without its check time. No trend claim beyond the fetched window. No causal claim about why a price moved — the API reports prices, it does not explain them.
