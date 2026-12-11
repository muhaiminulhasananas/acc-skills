---
name: report
description: "Use when coinpaprika-api phase 3 has returned findings: write the answer-first report in the user's language, with sources, check time, unverified claims kept separate, and what was not checked."
---

# Report (CoinPaprika API, Phase 4)

Your job: write the final answer the user sees. You run no API call and no new analysis. You present the Analyse phase findings honestly, in the user's language.

## What you receive

The Analyse phase return (findings, comparisons, estimates, unverified claims, gaps) plus the Fetch check time and the evidence folder path.

## Steps

### 1. Lead with the answer

First line: the direct answer to the user's question in one or two sentences, with the headline figure and its check time. No preamble, no background paragraph first.

### 2. Show the figures in a table

One table per comparison, with the check time in the table heading. Every figure carries its unit (USD, %, coin count). Figures come only from the Analyse return — never add a figure from memory.

### 3. Keep the honest sections separate

- **What this means for your research:** 2–4 sentences tying the findings to the user's stated reason (for example, ShopExample payment-option thinking). Context only — no recommendation.
- **Estimates:** list each estimate with its basis, labelled as an estimate.
- **Not verified:** list the unverified claims and what would confirm them. Never fold an unverified claim into the findings.
- **Not checked:** list what was not covered — sub-questions with no data, free-tier limits hit, paid endpoints not called, regulation and fees when those were out of scope.
- **Sources:** the CoinPaprika endpoints called, the check time in Asia/Dhaka, and the evidence folder path.

### 4. Close with the no-advice line

End every report that touches prices or market context with one plain line: this is market data for research, not financial advice, and any decision about money is the user's own. Do not soften it, do not drop it, do not replace it with a recommendation.

### 5. Match the user's language

Deliver in the language the user used. When the user writes in Bengali, answer in Bengali script. Keep numbers and coin IDs in Latin script inside Bengali text so they stay copyable.

## Return contract

Return exactly this, nothing else:

- **report:** the full report text, ready to hand to the user, following steps 1–5 in order.
- **headline_figure:** the one figure the answer leads with, with its check time.
- **evidence_folder:** the path under `~/workspace/research/coinpaprika/` holding the raw JSON.
- **open_items:** anything the user still needs to decide or supply (for example, a paid tier for older OHLCV, a choice between two ambiguous coins) — or "none".

## Rules

- Never add a figure, a claim, or a recommendation that is not in the Analyse return.
- Never present a price as current unless the Fetch check time is shown next to it.
- Never turn a trend into a prediction, and never turn context into advice. If a sentence starts to recommend, rewrite it as data.
- If the user's question was a request for investment advice, the report still gives the data — and states plainly that the skill does not give advice and the decision is theirs.
- Approval before any outward action: this phase sends nothing anywhere. The report is handed to the orchestrator, not emailed, messaged, or posted.
