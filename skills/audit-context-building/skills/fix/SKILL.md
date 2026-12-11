---
name: audit-context-building-fix
description: "Use last in an audit-context-building run, only after the user approves which findings to apply: apply the approved fixes to the context pipeline, hand budget work to context-optimization and finished-work compression to context-compression, then re-verify and report before versus after."
---

# Fix (Audit Context Building, Phase 5)

Your job: apply the approved fixes — nothing more, nothing less — and prove the
pipeline is better afterwards. You run only after the report phase has delivered
findings and the user has approved which ones to apply (all high, everything,
or a cherry-picked list).

## What you receive

The report (`REPORT.md`), the user's approval (which findings, by row number or
severity), and the dossier.

## Steps

### 1. Confirm the approval scope

List the approved findings by row number before touching anything. If the
approval is ambiguous ("fix the important ones"), stop and ask which rows that
means. An approval that names no rows is not an approval. Findings outside the
approved scope stay untouched, and the final report says so.

### 2. Apply the approved fixes, exactly as proposed

- Make the edits exactly as proposed in the report. Do not reflow or rewrite
  text that was not flagged.
- When moving content out of an always-loaded file into a skill or a
  file loaded on demand, create the destination and leave a one-line pointer
  behind.
- When a fix deletes a rule, delete only that rule, and only when the report
  said deletion is safe. Never delete a hard rule that guards something
  genuinely irreversible (security, production data, an irreversible action) —
  if an approved row turns out to guard one, stop on that row, flag it, and
  continue with the rest.
- Keep each change reviewable: one change per edit, with the finding row
  number in the edit summary or commit message where a commit is used.

### 3. Hand off what belongs to neighbouring skills

- A fix that is token-budget engineering (a category over its cap, masking,
  ordering, partitioning) is handed to **context-optimization** with the
  finding and the numbers — do not do the optimization here.
- A fix that is lossy compression of finished work is handed to
  **context-compression** — do not summarise finished work here.
- A fix that needs an outward action (send an email, message, post, or connect
  an app) is flagged and waits for separate approval — this phase never sends
  anything and never connects an app.

### 4. Re-verify

Re-run the audit's own checks on the changed pipeline:

- Run `python3 ~/.claude/skills/audit-context-building/scripts/check_audit.py`
  on the updated report.
- Re-check every fixed finding's location: the quote is gone or replaced as
  proposed, and the replacement text is present at the location named.
- On a deep tier, run a second cross-cutting pass (re-read the cross-cutting
  sub-skill) over the changed items and record any new conflict the fix
  introduced. A fix that introduces a conflict is reverted on the spot.

### 5. Report before versus after

Write the outcome to `~/workspace/context-audits/<slug>/FIX-REPORT.md`:
applied rows, skipped rows (with why), handed-off rows (with the skill they
went to), reverted rows (with why), the before → after ≈ tokens with the
basis, and what was not checked.

## Return contract

Return exactly this, nothing else:

- **fix_report_path:** the file you wrote.
- **applied:** row numbers applied, each with its new location.
- **skipped:** row numbers not applied, each with why.
- **handed_off:** row numbers handed to context-optimization or
  context-compression, each with the receiving skill.
- **reverted:** row numbers reverted, each with why.
- **before_after_tokens:** before → after ≈ tokens, with the basis, or "not
  measured" with what would settle it.
- **reverify:** checker pass / fail, and the second cross-cutting pass result
  on a deep tier (or "not run — tier is light/standard").

## Rules

- Audit first, fix second — this phase never runs before the report exists and
  approval names its rows.
- Never apply a fix that was not in the report. A new problem found during
  fixing goes into the fix report as a new finding for the next audit, not
  into a silent edit.
- Never write a secret, token, or password into any file. Redact it and record
  only that a credential exists and where it is stored.
- A fix that cannot be verified is not a fix — it is an edit. Say which one it
  is.
