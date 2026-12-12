---
name: prediction-market-risk-review
description: Risk-review a prediction-market, oracle-signal, basket, or trading-agent workflow before it touches venue authentication, portfolio data, API keys, or any execution-capable tool — covering advice boundaries, venue/regulatory limits, data quality, security, and privacy. Use as a gate before building or enabling such workflows. Informational; never financial advice.
---

# Prediction Market Risk Review

A gate, not a rubber stamp. Run this before a prediction-market workflow
gains credentials, private data, automation, or the ability to place
orders. The default outcome for execution capability is "not yet": it needs
its own plan and explicit human approval.

## Review gates

### 1. Advice boundary
- Output must stay informational: describe markets, risks, and mechanics.
- Strip anything resembling buy/sell/hold/size guidance or personalized
  financial advice. Keep the human decision point explicit and manual.
- No assistance with manipulating prices, evading venue controls, or
  exploiting resolution loopholes.

### 2. Venue and regulatory boundary
- Identify each venue's terms: geography restrictions, account limits, API
  rules, rate limits, automated-trading policy. Never bypass them
  (no VPN-around-geo-blocks, no multi-accounting, no limit evasion).
- Flag classification ambiguity — betting, derivatives, securities,
  commodities rules differ by jurisdiction — for qualified legal review
  instead of guessing. Note where the user's location matters.

### 3. Data quality
- Check liquidity, spread, staleness, and resolution-rule clarity for every
  market the workflow consumes; a workflow is only as sound as its thinnest
  input.
- Label public vs gated/private sources; never blend them silently.
  Timestamp every price; reject stale snapshots rather than acting on them.

### 4. Security
- Never request, store, or log private keys, seed phrases, or passwords.
  API keys live in a secret store, scoped read-only by default, never in
  code, docs, or logs.
- Least privilege per integration; separate read credentials from any
  write-capable ones; rotate on suspicion.
- If execution is ever approved: dry-run mode first, hard spend/loss
  limits, circuit breakers (price-move, error-rate, kill switch), human
  approval per action or per bounded batch, and full audit logging.
  Autonomous execution without those is a fail.

### 5. Privacy
- Minimize portfolio/financial/personal data: collect only fields the
  review or feature demonstrably needs.
- Redact private sources from public artifacts; check exports, screenshots,
  and logs for account identifiers and balances.

## Workflow

1. Inventory the workflow: data in, decisions made, tools touched, where a
   human approves, what happens on error.
2. Walk the five gates; mark each pass / warn / fail with evidence
   (file, config, doc section), not vibes.
3. List blocked actions explicitly — things that must not happen until a
   named mitigation lands.
4. End with the safest next step that keeps momentum (usually: read-only
   prototype, paper/dry-run mode, or legal review).

## Example finding

> WARN — Data quality: the dashboard consumes one market with a wide spread
> and no trades in 3 days; its price is displayed without a timestamp.
> Mitigation: show spread + last-trade time, grey out stale markets.
> Blocked: enabling order placement from the same screen until a separate
> execution plan with limits and approval is reviewed.

## Output

Scope reviewed → per-gate pass/warn/fail with evidence → blocked actions →
required mitigations (owner + what "done" looks like) → safe next step.

## Verification gate

- [ ] No advice, manipulation, or restriction-bypass content in the design.
- [ ] Credentials read-only, secret-stored, absent from logs/docs.
- [ ] Every consumed market checked for liquidity/staleness/resolution.
- [ ] Execution, if any, is dry-run-first with limits, breakers, approval,
      and audit — or explicitly blocked.
