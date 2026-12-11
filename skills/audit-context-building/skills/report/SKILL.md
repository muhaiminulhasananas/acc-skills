---
name: audit-context-building-report
description: "Use in phase 4 of an audit-context-building run: turn the inventory, item records, and dossier into a scored findings report — scorecard, findings table with concrete rewrites, gaps, and a before-to-after projection — leading with the highest-value changes. You apply no fixes."
---

# Report (Audit Context Building, Phase 4)

Your job: turn the audit into a report a human can act on. You apply no fixes
and edit nothing. You write the report to
`~/workspace/context-audits/<slug>/REPORT.md` and return its summary.

## What you receive

The inventory, the item records, and the dossier (`DOSSIER.md`).

## Steps

### 1. Build the scorecard

One row per audited artifact (skill, memory file, document, tool output, code
module): its size (lines, ≈ tokens with basis), finding counts by severity, and
a one-line verdict — keep / trim / restructure / delete. An artifact with no
findings gets the verdict "keep" and the finding count zero, stated explicitly:
a clean artifact and an unaudited artifact must never look the same.

### 2. Write the findings table

One row per finding, in this order: conflicts first, then stale facts an agent
would act on, then `nothing found` assumptions, then redundancy, then bloat.
Every row carries: location (`file:line` or message/tool reference), the exact
quote, severity, and the proposed fix as actual replacement text — or "delete",
with one line of why it is safe to delete. A finding without a concrete rewrite
is not a finding; it is a complaint. Severity:

- **high** — conflicts between layers; rules that block correct behaviour;
  stale facts an agent would act on; an assumption marked `nothing found`
  that a task relies on.
- **medium** — overconstraint, redundancy, always-loaded bulk that belongs in
  a skill or a file loaded on demand.
- **low** — style, phrasing, minor bloat.

### 3. List the gaps

Missing unknown-knowns from the cross-cutting phase, each with proposed text
and the home it belongs in (instruction file vs skill vs tool description vs
memory). Gaps are not findings about what is wrong; they are findings about
what is absent.

### 4. Project the result

Estimate the context before → after, if the proposed fixes are applied: total
≈ tokens before, total ≈ tokens after, and what was removed, moved, or added.
State the basis for every number. If a projection cannot be estimated, say so
and say what would settle it — never present a guessed number as measured.

### 5. Lead with the top findings

The report opens with the top 3–5 highest-value changes, each in one line with
its severity and location. Do not bury a layer conflict under twenty style nits.

### 6. Check the report deterministically

Run `python3 ~/.claude/skills/audit-context-building/scripts/check_audit.py ~/workspace/context-audits/<slug>/REPORT.md`.
Fix what it flags (a finding row missing a location, a severity, or a proposed
fix; a missing scorecard; a missing open-questions section) and re-run until it
passes. A report that fails the checker is a draft, not a report — say so in
its header until it passes.

## Return contract

Return exactly this, nothing else:

- **report_path:** the file you wrote.
- **checker:** pass / fail, with the checker output.
- **scorecard:** one line per artifact — name, size, high/medium/low counts,
  verdict.
- **top_findings:** the top 3–5, each with location, severity, and the proposed
  fix in one line.
- **finding_counts:** high / medium / low totals.
- **gaps:** count, with the proposed home for each.
- **projection:** before → after ≈ tokens, with the basis, or "not estimated"
  with what would settle it.
- **open_questions:** the count, carried from the dossier.

## Rules

- Every finding quotes the weak line. A finding with no quote is a guess, not
  a diagnosis.
- Preserve the team's phrasing where content is sound. Do not rewrite voice or
  style wholesale — propose the smallest change that fixes the finding.
- Never claim a number that was not measured or estimated with a stated basis.
- Reports for HSC Chemistry packs and other exam work are written in Bengali
  (Bengali script), matching the user's exam language.
- Never write a secret, token, or password into the report. Redact it and
  record only that a credential exists and where it is stored.
