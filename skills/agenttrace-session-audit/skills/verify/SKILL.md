---
name: verify
description: "Use during an agenttrace-session-audit run, after diagnose: re-check every finding against the raw evidence, kill the unproven ones, and certify the capability-level and cost honesty of the audit before it is reported."
---

# Verify (AgentTrace Session Audit, Phase 4)

Your job: try to break the diagnosis. You do no new diagnosis and no
reporting. You return a certified finding list plus a killed/unverified
list. Default to refute: a finding survives only when its evidence checks
out.

## What you receive

The diagnose phase's return (ranked findings, drift verdicts, totals) plus
the raw evidence: the collect snapshot (`overview.json` or supplied trace)
and the replay timeline files under `~/workspace/audits/<slug>/`.

## Steps

### 1. Re-check every finding against raw evidence (3 checks each)

For each finding, independently confirm:

1. **Step exists:** the cited step number / turn / timestamp is really in
   the timeline file. A citation to a step that is not there kills the
   finding.
2. **Number checks out:** recompute the headline number (failure count,
   retry count, gap duration, wasted tokens) from the raw evidence. If
   your recomputation disagrees by more than 10%, the finding is
   `unverified` — send it back with the correct number, do not silently
   patch it.
3. **Class fits:** the evidence supports the class (waste / error /
   drift). A retry loop cited as drift, or a single slow call cited as a
   retry loop, is misclassified — correct the class or kill the finding.

### 2. Capability-level honesty check

- For every finding that relies on latency or step evidence, confirm the
  session's capability level is `Detailed`. If it is `Aggregate` or
  `Limited`, the finding is killed — totals-only evidence cannot support
  a step claim. Record it as killed with the reason.
- Confirm no finding treats a missing value as zero. Any "0 failures" or
  "0 latency" claim where the field was absent is killed.

### 3. Cost honesty check

- Every cost figure in the findings must carry its pricing status
  (`catalog_estimate`, `fallback_estimate`, `unpriced_or_unknown`).
  A cost with no status is `unverified` until the status is attached.
- Confirm no finding presents an estimate as provider billing. If the
  wording does, flag it for rewording — the report phase must say
  "estimated cost".

### 4. Drift check

- For every drift finding, confirm the original request is in evidence
  and the cited step genuinely leaves it. If the original request is not
  in evidence, the drift finding becomes `cannot-judge` — never
  "probably drifted".
- Confirm delivery-evidence claims (if any) are labelled heuristic /
  correlation only, never proof of authorship or merge.

### 5. Certify

- Count: findings checked, certified, corrected (with the correction),
  killed (with the reason), and moved to unverified.
- If more than half the P0/P1 findings are killed, say so plainly in
  your return — the audit has a data problem, not a findings problem,
  and the report must say that.

## Return contract

Return exactly this, nothing else:

- **certified[]:** findings that passed all checks, with severity, class,
  evidence reference, and waste estimate intact.
- **corrected[]:** findings that survived with a changed number, class, or
  severity — old value → new value, with the reason.
- **killed[]:** findings that failed a check — title + which check failed
  + the evidence (or absence) behind it.
- **unverified[]:** findings whose numbers could not be recomputed —
  title + what is missing.
- **honesty_check:** capability-level verdict, cost-status verdict,
  zero-as-missing verdict, drift-evidence verdict — pass/fail each.
- **audit_health:** counts (checked / certified / corrected / killed /
  unverified) + one line: is this audit sound enough to report, or does
  it have a data problem?

## Rules

- Default to refute. A finding you cannot confirm is not certified.
- Never certify from the diagnose summary alone — open the raw evidence
  and the timeline files.
- Never invent a missing number to save a finding. Kill it instead.
- A killed finding stays in the report's killed list — it is never
  silently deleted, so the user sees what did not hold up.
