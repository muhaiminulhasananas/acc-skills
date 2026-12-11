---
name: marketingskills-measurement
description: Area 6 of marketingskills — set up tracking that answers decisions, compute every number from row-level data (never by eye), and say honestly what attribution can and cannot prove.
---

# Measurement (Marketing Skills, Area 6)

Track for decisions, not data. Every event should inform a decision; every number reported must survive a second look.

## Inputs

- The positioning doc (goals + the one conversion action) — read it first. Tracking starts from the decisions the data must inform, not from the tools available.
- What exists: current tools, current tracking, the tech stack, privacy/compliance constraints.
- The data itself: exports the user supplies (CSV, spreadsheet) — never a screenshot of a dashboard. Work from the rows.

## Steps

1. **Start with the questions.** What do you need to know? What action will you take based on the answer? Work backwards to what to track. Vanity metrics (raw pageviews with no decision attached) are not tracked.
2. **Write the tracking plan.** Table: event name | category | properties | trigger | notes. Event types: pageviews, user actions (button clicks, form submissions, feature use), system events (signup completed, purchase, subscription changed), custom conversions (goal completions, funnel stages). Standard properties: page, user (no PII in properties), campaign (source/medium/campaign/content/term), product.
3. **Name things consistently, once.** Format: object-action, lowercase with underscores (`signup_completed`, `cta_hero_clicked`, `checkout_payment_completed`). Specific over generic (`cta_hero_clicked`, not `button_clicked`). Context goes in properties, not in the event name. Document the decisions — a naming choice nobody wrote down will be re-decided three times.
4. **Compute, never eyeball.** Derive every total, rate, and delta from row-level data with `muse.exec` + Python or a spreadsheet — never by scanning rows and summing mentally. One silently dropped row corrupts every figure downstream of it. Cross-check each headline figure a second, independent way (a reconciliation total, a recomputation from a different grouping) before reporting it, and chase any mismatch to the exact row.
5. **Match observation windows.** A rate divides a numerator and denominator covering the same closed window. Never divide a full period's spend by a partial period's conversions — restate both over the weeks that actually have data, and say which weeks those are. Cohort rates use only cohorts whose window has ended; a trial still inside its window is pending, not failed — exclude it from the denominator and label it pending.
6. **Report per segment, recommend against the stated goal.** When a claim is about one campaign, channel, or week, report that segment's own numbers — never let a group's total speak for a segment. End every analysis in a recommendation argued from the goal the brief states (launch target, audience, revenue, positioning), naming which goal each option serves and what it trades away — not only what is operationally easiest.
7. **Say what attribution cannot prove.** Models (first-touch, last-touch, multi-touch) describe, they do not prove causation; platforms over-claim (double counting, lag, offline gaps); self-reported attribution ("how did you hear about us?") is biased toward what people remember. Reconcile conflicting sources by naming each source's blind spot instead of averaging them into a false precision. If the honest answer is "we cannot tell which channel drove this", say that.

## Return contract

Return to the coordinator:

- `plan:` the tracking-plan table, or the audit of what exists vs what is missing.
- `numbers:` each headline figure with its computation (source rows, window, segment) and its cross-check.
- `recommendation:` the recommended action, argued from the stated goal, with what it trades away.
- `cannot-tell:` what the data cannot prove, stated plainly.

## Rules

- No PII in event properties. No tracking decision made for the user — the plan is proposed; implementation (adding code, connecting a tool) happens only with their approval.
- Never report a blended rate as if it described a segment.
- Never present an attribution model's output as causation.
- If the data is too thin to support a claim, the claim is "unknown", not "probably".
