---
name: code-review-aggregation
description: Phase 4 of code-review — aggregate the two axis reports into two side-by-side blocks, never merged or re-ranked, with a worst issue per axis and a one-line summary.
---

# Aggregation (Code Review, Phase 4)

Combine the two axis reports into one report. Your only job is the shape of the report — you do not re-judge the findings.

## Inputs

- The Standards report and the Spec report from phases 2 and 3 (run in parallel).
- The fixed point and diff from pinning.

## Steps

1. **Present the two reports under `## Standards` and `## Spec` headings**, verbatim or lightly cleaned (typos, formatting — never substance).
2. **Do not merge or re-rank.** The two axes stay separate blocks. Never combine the findings into one list, never order all findings by severity across axes, and never pick a single overall winner — a passing axis must never hide a failing one.
3. **If the Spec axis reported "no spec available"**, the Spec block says exactly that — no invented requirements, no inferred checklist.
4. **End with a one-line summary:** total findings per axis, and the worst issue *within each axis* (if any). Two worsts, one per axis — never one.
5. **Check every citation once.** A finding whose citation doesn't check out (wrong file, wrong line, no quoted hunk) is dropped with a one-line note saying so — a dropped finding is reported as dropped, never silently removed.

## Rules

- Never add findings of your own. If something looks wrong that neither axis reported, say so in one line after the summary — don't insert it into a block.
- Never soften a finding to make the report read better. Light cleaning is formatting only.
- Keep the whole report tight: the two blocks plus the one-line summary. The user acts on cited findings, not on prose about them.

## Return

Return to the coordinator:

- The finished report text (two blocks + one-line summary), ready to deliver.
- `dropped:` any findings dropped for a bad citation, one line each.
- `counts:` findings per axis.
