---
name: prediction-market-oracle-research
description: Research prediction markets as an informational signal for products, dashboards, agents, or decision support — judging liquidity, spread, resolution rules, and manipulation risk before trusting a market-implied probability. Use when evaluating prediction-market data as an oracle-like input. Informational only, never investment or trading advice.
---

# Prediction Market Oracle Research

A prediction-market price is a crowd's money-weighted opinion under a
specific contract's rules — useful as one signal, dangerous as "the
probability". This skill evaluates whether a market deserves a place in a
product or decision, and how much weight it can bear.

## Hard boundaries

- Informational research only. No buy/sell/hold/sizing recommendations, no
  personalized financial advice, no "this market is mispriced, trade it".
- Never help manipulate a market, wash-trade, spoof, or exploit resolution
  ambiguity. If the request is about moving a price rather than reading
  one, decline that part.
- A price is not ground truth: thin, stale, or incentivized markets can be
  confidently wrong.

## Workflow

1. **Name the decision.** What will this signal change — a dashboard tile,
   an alert, a scenario weight, an agent's context? A signal with no
   decision attached is decoration; say so.
2. **Find candidate markets** across venues; record for each: exact
   question wording, resolution source and criteria, close/resolution
   dates, venue, and a timestamped price snapshot with source link.
   Wording differences ("announces" vs "ships") make markets non-comparable.
3. **Grade signal quality** per market:
   - Liquidity/depth and bid–ask spread: can the price move on pocket
     change? Wide spread = weak signal.
   - Age and recent volume: a price nobody has traded against lately is
     stale, however precise it looks.
   - Concentration/incentives: few large holders, subsidized liquidity, or
     rewards programs distort the implied probability.
   - Resolution authority and ambiguity: who decides, from what source,
     and what happens on edge cases or disputes.
   - Access restrictions: geography/account rules affecting who can trade
     (and therefore whose opinion the price represents).
4. **Triangulate** against non-market evidence: official filings, primary
   reporting, polls with stated methodology, internal metrics. Agreement
   raises confidence; divergence is a finding, not a tie to break by
   trusting the market.
5. **Recommend a usage tier**: usable as a labelled input / weak (show with
   caveats, never alone) / unsuitable for this decision. State what would
   change the tier (more liquidity, clearer resolution, fresher trading).

## Integration patterns (read-only)

- Dashboard tile: implied probability + spread + last-trade time + venue,
  always labelled as market-implied, never as a forecast of record.
- Alerting: notify on threshold crossings of price *and* liquidity, so a
  thin-market wiggle doesn't page anyone.
- Agent context: timestamped snapshot with source; expire it — an old
  snapshot silently reused is misinformation.
- Scenario planning: use several related markets to weight scenarios,
  without automating any trade.

Any step that would add authentication, portfolio data, or execution
capability leaves this skill: run a risk review first and require explicit
human approval. Default to public, read-only data.

## Pitfalls

- Quoting a mid-price from a market with a 20-point spread.
- Comparing prices across venues with different resolution rules.
- Treating subsidized/incentivized volume as organic conviction.
- Presenting implied probability without timestamp, venue, or caveats.

## Output

Decision context → markets found (wording, venue, snapshot, link) →
signal-quality grade with evidence → comparison sources → usage tier and
integration shape → caveats. Close with: "Prediction-market signals are
informational inputs, not investment advice."

## Verification gate

- [ ] Every probability carries venue, timestamp, spread/liquidity context.
- [ ] Resolution rules quoted or linked, ambiguities named.
- [ ] At least one non-market source compared.
- [ ] No trading recommendation anywhere in the output.
