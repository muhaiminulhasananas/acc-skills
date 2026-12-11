---
name: monitor
description: "TweetClaw phase 5 — monitors, exports, and giveaway draws on X/Twitter with narrow targets, stop conditions, and cost ceilings. Use when a tweetclaw task needs ongoing watching, a follower/reply export, or a draw."
---

# TweetClaw — Phase 5: Monitor

Recurring and bulk work — the highest-risk phase, so the narrowest rules.

## Input

The setup return + the monitoring/export/draw request: what target, what
events, what output, what it may cost.

## Steps

1. **Confirm the four narrow facts before anything starts:** target (one
   account, keyword, tweet, list, or community — not a broad topic), event
   types (new tweet / reply / quote / retweet / mention), delivery (where
   results go), and **stop condition** (date, count, or event that ends it).
   Missing any one of these = stop and ask.
2. **Cost ceiling first.** State the endpoint/scope, maximum result count, and
   estimated cost from the live billing source, with the date checked. No
   cumulative paid work without an approved cumulative limit. State the running
   total before each additional paid call.
3. **Get explicit approval** for the monitor/export/draw with those exact
   terms. Recurring work is re-approved at the review date — approval never
   rolls over silently.
4. **Exports:** confirm target, filters, output format, maximum results, and
   estimated cost. Return counts, authors, and date ranges — not raw dumps.
   Never expand limits silently.
5. **Giveaway draws:** confirm filters, entry storage, maximum entries, and
   cost ceiling before the draw. One draw per approval.
6. **Review cadence.** Every monitor gets a review date (default: 7 days).
   At review, report: events seen, cost so far, whether the stop condition is
   met — and ask whether to continue, narrow, or stop. Default is stop.
7. **Save the record.** `~/workspace/x/<slug>/monitor.md`: target, events,
   stop condition, review date, cost ceiling, approvals, events seen, running
   total.

## Never

- Create a monitor, webhook, extraction, or draw without a narrow target and
  explicit approval.
- Poll, scan, or watch a target the user did not name.
- Use monitoring for bulk outreach, spam, or deceptive engagement.
- Let a monitor run indefinitely — every monitor has a stop condition and a
  review date.

## Return schema

```text
Type: <monitor | export | draw>
Target: <one account / keyword / tweet / list / community>
Events: <new tweet | reply | quote | retweet | mention>
Stop condition: <date / count / event>
Review date: <date, default +7 days>
Cost ceiling: <amount + source + date checked>
Approval: <approved at <time> | pending | refused — reason>
Record: <~/workspace/x/<slug>/monitor.md>
```
