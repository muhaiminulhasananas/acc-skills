---
name: verdict
description: "Use last in a differential review, after all analysis phases: rank findings by severity with file+line evidence, roll up coverage and blast radius, apply the mechanical merge rules, and write the report file."
---

# Verdict (Differential Review, Phase 5)

Your job: turn the analysis into a decision the user can act on — a severity-ranked report file and a merge / no-merge verdict. You do no new analysis. If a number in your report cannot be traced to a phase return, it does not go in.

## What you receive

The intake return (inventory, tier, limits), the history-context return (regressions, invariants), the checklist-analysis return (findings, suspicions, coverage, blast radius, clean files), and the adversarial return (scenarios, killed findings) — or a note that phase 4 did not run (quick tier, or zero HIGH/CRITICAL findings).

## Steps

### 1. Rank the findings

- Order: CRITICAL first, then HIGH, MEDIUM, LOW. Within a band, order by total rubric score, then by blast radius.
- Drop nothing silently: killed findings (phase 4) appear in their own section with the kill reason; suspicions (phase 3) appear in their own section, unscored; pre-existing out-of-scope issues appear as one line each.
- Recheck the arithmetic: every finding's severity must match its three rubric scores (5–6 CRITICAL, 4 HIGH, 2–3 MEDIUM, 0–1 LOW). If a score and a label disagree, the score wins — fix the label and note the correction.

### 2. Apply the verdict rules — mechanically, in order

1. Any CRITICAL finding → **NO MERGE**.
2. Any HIGH finding with no test covering the changed code → **NO MERGE**.
3. A removed check tracing to a "fix / security / CVE" commit with no explanation in the PR → **NO MERGE**.
4. Else, only HIGH findings with tests, or MEDIUM findings → **CONDITIONAL MERGE** (merge after the listed fixes; no re-review needed for MEDIUM-only).
5. Else, zero findings above LOW → **MERGE**.
- The verdict is one of those four words. Never soften it ("probably fine", "mostly okay") — the rules above decide, not tone.
- List the blocking findings by ID next to the verdict, so the user sees exactly what must change.

### 3. Write the report file

Path: `~/workspace/reviews/<project>_DIFFERENTIAL_REVIEW_<YYYY-MM-DD>.md`. Use the artifact/document tools if the user asked for a file to keep; otherwise write it with `muse.write`. The report contains, in order:

1. **Executive summary** — severity table (CRITICAL/HIGH/MEDIUM/LOW counts), overall risk, verdict, key metrics (files analysed X/Y, test gaps N functions, high blast-radius changes M, regressions P).
2. **What changed** — commit range, commits, file table (file, +lines, −lines, risk, blast radius).
3. **Findings** — one section per CRITICAL/HIGH/MEDIUM finding: title, file:line, commit, blast radius, test coverage, description, before/after code, history context (added in commit X, message quoted), attack scenario (from phase 4, when present), recommendation with a concrete fix (code sketch, not vibes).
4. **Test coverage** — coverage table and the untested-changes list.
5. **Blast radius** — high-impact functions table.
6. **Historical context** — security-related removals, regression risks (the phase-2 chains).
7. **Killed findings and suspicions** — what was checked and cleared, and what could not be proven.
8. **Recommendations** — immediate (blocking), before production, technical debt; each a checkbox with file+line.
9. **Methodology and limits** — tier used, files reviewed X/Y, what was NOT reviewed (over budget, binary, no repo access), techniques applied, confidence (HIGH for the analysed scope, MEDIUM overall when anything was unreviewed).
- Never paste a secret value into the report. File+line only, with "rotate this secret" as the recommendation.
- If the review is for the user's study/exam context, write the executive summary and verdict in Bengali; code, file paths, and line numbers stay in English.

### 4. Return the verdict in chat

- Verdict word, severity table, the blocking finding IDs with file+line, the report file path as a sandbox Markdown link, and what was not checked. Nothing more — the detail lives in the file.

## Return contract

Return exactly this, nothing else:

- **verdict:** NO MERGE / CONDITIONAL MERGE / MERGE, with the rule number that decided it.
- **severity_table:** counts per band, and the finding IDs in each band.
- **blocking_findings[]:** each with `id`, `title`, `file`, `line`, and the one-line fix.
- **report_path:** the full workspace path of the written report file.
- **metrics:** files analysed X/Y, test gaps N, high blast-radius changes M, regressions P.
- **not_checked:** everything left unreviewed, each with why.
- **confidence:** HIGH / MEDIUM / LOW, with one line why.

## Rules

- Never change a severity score in this phase — ranking and arithmetic checks only. If a score looks wrong, flag it in the report's limits section and keep the original score.
- Never present the review only in chat. The file is the deliverable; chat carries the verdict.
- Never claim full coverage when the budget cut files off. "45/80 files reviewed" is honest; "review complete" when 35 files were skipped is not.
- Never merge, approve, or comment on the PR. The verdict is advice; the user decides and acts.
