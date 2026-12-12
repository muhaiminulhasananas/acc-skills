---
name: cost-tracking
description: Report agent/LLM usage and spending from local metrics logs — totals, breakdowns by model, session, or date, and budget status — without double-counting cumulative snapshots. Use when asked about costs, tokens, usage, or budgets.
---

# Cost Tracking

Answer "what have I spent?" from the metrics the harness actually recorded, with arithmetic that respects how the log is written. The classic trap: many trackers append a **cumulative snapshot per session** on every stop event, so summing all rows counts the same session many times over.

## Find the data

Common shape: a JSONL metrics file (one JSON object per line) in the harness config directory, e.g. `~/.claude/metrics/costs.jsonl`, with fields like `session_id`, timestamp, model, token counts, and cost. Confirm the real location and schema by inspecting the file — don't assume. If no log exists, say tracking isn't set up and offer to enable it rather than inventing figures.

Also distinguish sources: a local log is an estimate from the harness's side; the provider's billing console is authoritative for money owed. Say which one you're reporting.

## The deduplication rule

If rows are cumulative snapshots per session:

1. Group rows by `session_id`.
2. Take the **latest** row per session (by timestamp).
3. Sum across sessions.

If rows are per-call/per-event increments instead, sum directly. Determine which by inspecting a session with multiple rows: if cost only grows across its rows, it's cumulative. State which interpretation you used — it changes totals by multiples.

Handle malformed lines by skipping and counting them; report the skip count if nonzero. Timestamps may be UTC while the user thinks in local time — convert for date bucketing and say so.

## Reporting

Match the report to the question:

- **"How much this week?"** → total, daily breakdown, comparison to prior week if data exists.
- **"Which model costs most?"** → by-model table: sessions, tokens in/out, cost, share %.
- **"Am I within budget?"** → spend vs. budget for the period, burn rate, projected end-of-period at current pace.
- **"What was expensive?"** → top sessions by cost with dates/models, so the user can connect spend to work done.

Always include: period covered, number of sessions, total, and data caveats (log start date, skipped lines, estimate vs. billed). Round money sensibly ($12.40, not $12.403917) but keep token counts exact.

### Example

```
Last 7 days (local time): $18.62 across 23 sessions
By model:  Model A  $14.10 (76%) · Model B  $4.52 (24%)
Daily:     Mon $3.20 · Tue $5.85 · Wed $1.10 · Thu $4.02 · Fri $4.45 · Sat $0 · Sun $0
Note: latest-snapshot-per-session deduplication applied; local log estimate.
```

## Analysis beyond totals

When asked to reduce spend, connect the numbers to levers: dominant model share (routing opportunity), long sessions (context growth), cache token ratio if recorded (prefix stability), and cost per session trend. Point to `cost-aware-llm-pipeline` for application-level optimization; this skill measures, that one redesigns.

## Pitfalls

- **Summing cumulative snapshots** — the number-one error; totals inflate with every stop event.
- **Timezone bucketing** silently in UTC, shifting "today" for most of the world.
- **Presenting estimates as invoices.** Local logs miss other machines, other tools, and pricing changes.
- **Ignoring gaps**: if logging was enabled mid-period, the total understates; disclose coverage.
- **Averaging without distribution**: one $40 session among fifty $0.10 ones is the story; report top sessions, not just the mean.

## Verification gate

- [ ] Schema inspected; cumulative vs. incremental confirmed from real rows.
- [ ] Deduplication applied and stated.
- [ ] Period, timezone, session count, and source (estimate vs. billed) in the report.
- [ ] Malformed/skipped lines counted and disclosed if any.

Deep dive: [references/deep-dive.md](references/deep-dive.md) — detail checklist, worked examples, decision tables, verification.
