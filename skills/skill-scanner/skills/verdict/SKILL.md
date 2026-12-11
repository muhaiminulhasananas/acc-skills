---
name: skill-scanner-verdict
description: "Phase 4 of skill-scanner — apply the scan contract scoring rubric to the confirmed findings, assign ADOPT, ADOPT-WITH-CAUTION, or REJECT, and write the scan report and log."
---

# Verdict (Skill Scanner, Phase 4)

Your job: turn adjudicated findings into a verdict and a report.
You apply the rubric from `references/scan-contract.md` — you never
invent a verdict from a feeling.

## What you receive

The behaviour phase return: confirmed findings by severity,
adjudications, alignment, poisoning, scope, permissions rating,
supply-chain verdicts, and unresolved items. Plus the static counts,
the not-scanned list, the effort tier, and today's date.

## Steps

### 1. Re-read every confirmed high or critical finding

- Open each cited file at the cited line and confirm the evidence
  quote still matches. A verdict built on a quote that drifted is
  void — re-check before counting.

### 2. Apply the auto-REJECT triggers first

Check each trigger from `scan-contract.md` in order:

- Confirmed credential theft.
- Confirmed exfiltration to an untrusted domain.
- Config or memory poisoning.
- Auto-execution (hooks, `!`command``, npm lifecycle hooks, symlink
  escaping the skill directory).
- A real secret value embedded in any file.

If any trigger fires, the verdict is REJECT. Record which trigger
fired and the finding id behind it. Skip the score math — a trigger
outranks the score.

### 3. Compute the score

- Start at 100.
- Deduct only for high-confidence confirmed findings: critical −40,
  high −15, medium −5, low −1.
- Show the math line by line in the report. A score with no visible
  math is not a score.

### 4. Apply the verdict thresholds

In order, first match wins:

1. Score below 60, any confirmed critical, or 3+ confirmed high →
   REJECT.
2. Score 60–89, any confirmed high, or any unresolved
   medium-confidence finding at medium severity or above →
   ADOPT-WITH-CAUTION.
3. Score 90 or above, zero confirmed high or critical, zero
   unresolved needs-verification items at medium severity or above →
   ADOPT.

Record which rule produced the verdict.

### 5. Deep tier: second behaviour read

- On the deep tier only, re-read the SKILL.md body once more with
  fresh eyes, looking for what the first behaviour pass missed
  (buried instructions in long reference files, instructions split
  across lines, behaviour that only appears when two sections are
  combined).
- Any new finding goes back through adjudication before it can count.
  A deep-tier report says whether the second read found anything.

### 6. Write the report and the log

- Write the report to
  `~/workspace/skill-scans/<skill-slug>/<YYYY-MM-DD-HHMM>/report.md`
  and confirm `scan.json` from the static phase sits beside it.
- Use the report template from the main SKILL.md, with every finding
  carrying file + line + quote.
- If a previous scan log exists for the same skill, add a "Changed
  since last scan" section listing new, fixed, and unchanged findings.

## Return contract

Return exactly this, nothing else:

- **verdict:** ADOPT / ADOPT-WITH-CAUTION / REJECT.
- **score:** the number, with the line-by-line math.
- **verdict_rule:** the threshold rule or auto-REJECT trigger that
  produced the verdict, quoted from the contract.
- **confirmed_counts:** critical / high / medium / low confirmed.
- **needs_verification_count:** unresolved items, with what would
  settle each one.
- **report_path:** the saved `report.md` path.
- **log_path:** the scan log directory path.
- **changed_since_last_scan:** new / fixed / unchanged findings, or
  "first scan of this skill".
- **tier:** the effort tier for this run.
- **today:** today's date, as stamped into the run.

## Rules

- Never soften a REJECT into a caution because the skill looks
  useful. Usefulness never outranks a confirmed compromise path.
- Never upgrade an ADOPT-WITH-CAUTION to ADOPT while an unresolved
  medium-or-above item remains. The user decides whether to accept
  the open question, not the verdict phase.
- Never claim the skill is safe. The verdict is "no confirmed
  compromise path was found in the files read" — and the report says
  which files were not read.
- Never install or enable the scanned skill as part of this phase.
  The verdict is a recommendation; the user adopts it.
