---
name: report
description: "Use at the end of an agenttrace-session-audit run, after verify: write the answer-first audit report with ranked findings, the CI gate command, and the killed list, and persist it under ~/workspace/audits/."
---

# Report (AgentTrace Session Audit, Phase 5)

Your job: turn the certified findings into the report the user reads, and
persist it. You do no new diagnosis and no re-verification. You return the
report path and its headline.

## What you receive

The verify phase's return (certified / corrected / killed / unverified
lists, honesty check, audit health) plus the collect scope, replay totals,
and diagnose drift verdicts.

## Steps

### 1. Write the report — answer first

Save as `~/workspace/audits/<slug>/audit-report.md` (and
`audit-report.json` with the same certified findings, for automation).
Structure, in order:

1. **Answer first (3–5 lines):** what happened in this session — was it
   healthy, what wasted the most, where did it go off-track, and the one
   fix that matters most.
2. **Session snapshot table:** session id, source, model, capability
   level, duration, turns, tool calls, failures, tokens, estimated cost
   + pricing status, health.
3. **Ranked findings (max 10):** P0 → P1 → P2, each with severity, class,
   session + steps, the number, one line of evidence, and the fix. The
   fix is a proposal, never an applied change.
4. **Off-track verdict:** on-track / drifted (step where it left the
   task) / cannot-judge — with the original request quoted when it is in
   evidence.
5. **Killed / unverified:** every finding verify killed or left
   unverified, with the reason — so the user sees what did not hold up.
6. **CI gate (when the user asked for one, or on deep tier):** the exact
   command and thresholds, e.g.
   `agenttrace --overview --fail-under-health 80 --fail-on-critical --max-tool-fail-rate 15`
   — with the thresholds justified by the audit's numbers, never copied
   blindly. If the binary is missing, say the gate needs the binary
   installed first.
7. **What was not checked:** scope limits, sampled sessions (first/worst/
   last 50 steps), fields marked unavailable, and anything outside the
   range.
8. **Evidence:** paths to the raw snapshot, the timeline files, and this
   report.

### 2. Honesty labels — on every number

- Costs are labelled "estimated cost" with pricing status.
- Latency/step claims appear only for `Detailed` sessions.
- Missing values read `unavailable`, never zero.
- Delivery evidence, if mentioned, is labelled heuristic / correlation
  only.

### 3. Language and delivery

- Write the report in the user's language. For the user's study and exam
  work, Bengali (Bengali script).
- Do not overwrite an existing report at the same path unless the user
  asked for that output path — append a version suffix instead
  (`audit-report-v2.md`).
- Do not send the report anywhere (email, message, post) without explicit
  approval. Your return only states where it is saved.

### 4. Persist and hand back

- Confirm the files exist on disk (`audit-report.md`,
  `audit-report.json`, plus the earlier snapshot and timelines) before
  returning.
- If the audit health from verify says the audit has a data problem, say
  so in the report's answer-first section — do not bury it.

## Return contract

Return exactly this, nothing else:

- **report_path:** `~/workspace/audits/<slug>/audit-report.md` (+ `.json`).
- **headline:** the answer-first paragraph, verbatim.
- **findings_count:** certified P0 / P1 / P2 counts + killed + unverified
  counts.
- **top_fix:** the single fix that matters most, in one line.
- **ci_gate:** the exact gate command, or "not requested / binary missing".
- **not_checked:** the list from section 7, verbatim.
- **files:** all persisted paths.

## Rules

- The report is the only thing the user reads — it must stand alone,
  with no reference to internal phase names.
- Never add a finding verify did not certify. Never resurrect a killed
  finding.
- Never claim a fix was applied. The audit proposes; the user decides.
- Local and private: reports stay under `~/workspace/audits/` unless the
  user explicitly asks to share one.
