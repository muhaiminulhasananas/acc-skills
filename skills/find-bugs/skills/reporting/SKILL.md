---
name: find-bugs-reporting
description: Phase 5 of find-bugs — write the final audit report in the finding schema: severity-ranked findings with file-plus-line evidence and fixes, the killed-findings section, run stats, and what was not checked.
---

# Reporting (Find Bugs, Phase 5)

Write the report the user reads. Every finding keeps its file, line, quoted code, trigger, and fix. Nothing is softened, nothing is added that verification did not pass, and the report says plainly what was not checked.

## Inputs

- The verification return: ordered findings, killed list, merges, counts, notes.
- The scoping return: diff source, file list, tier, coverage.
- Both hunt returns: categories checked, inputs traced, coverage notes.

## Steps

1. **Run the pre-conclusion audit before writing any finding.** The original's Phase 5, and it gates the report:
   - List every file reviewed and confirm it was read completely (full read vs sampled vs not reached, with the reason).
   - List every checklist item — all sixteen categories — and note whether it produced findings or was confirmed clean.
   - List any areas that could NOT be fully verified and why (truncated output, a file the hunts could not open, an external service whose behaviour cannot be seen from the diff).
   - Only then write the findings. Nothing in the report may claim coverage the audit did not confirm.
2. **Write the summary first.** One line: the diff audited, the file and line counts, the finding counts by severity. Then the single worst finding in one sentence (its severity, file, and line). No finding counts without the severity split — "12 findings" alone hides whether any of them is a blocker. If nothing significant was found, say so plainly here and stop after the coverage and audit sections — never invent a finding to fill a report.
2. **Write the findings, P0 first.** Each finding uses the schema exactly:

```text
[SEVERITY] <short title>
file: <path>:<line>
code: <exact quoted lines, secret values redacted as <redacted>>
why: <what goes wrong, in one or two sentences>
trigger: <the concrete input, state, or sequence that makes it happen>
fix: <the concrete change — a named check, call, or guard>
severity fits because: <the one sentence verification wrote>
refs: <OWASP, RFC, or other standard, when one applies — optional>
```

3. **Write the category coverage table.** All sixteen categories (seven correctness, nine security), each with its finding count or `none`. A category the hunts did not reach is marked `not checked` — never `none`. Severity maps to the original's labels for readers who know them: P0 = Critical, P1 = High, P2 = Medium, P3 = Low.
4. **Write the killed findings.** Every killed candidate with its reason, in one line each. Killed findings are evidence the gate worked — they are listed, never hidden.
5. **Write the run stats and the not-checked section.** Diff source, tier, files read in full, files sampled, files not reached; untrusted inputs that could not be traced; verification notes; the pre-conclusion audit's unverifiable areas with their reasons. End with what was not checked: uncommitted work, files outside the diff, the whole codebase beyond this diff.
6. **Match the user's language.** Exam and study work is delivered in Bengali; code audits are delivered in the language the user asked in. Keep file paths, code quotes, and severity labels in English in every case — translating a file path or a code quote breaks the citation.

## Rules

- Never add a finding verification did not pass. Never upgrade or downgrade a severity here — that is verification's job.
- Never reproduce a secret value. Redact as `<redacted>` in every quote, always.
- Never present a sampled large-diff audit as a full audit. The coverage section states what was read in full and what was sampled.
- Never claim a category is clean when the hunts did not reach it. Say `not checked`.
- Keep the report to the audit. No code edits, no PR, no message to anyone — fixes happen only when the user asks for them as a separate task.

## Return

Return to the coordinator the finished report text, in this shape:

- `## Summary` — diff, counts by severity, worst finding in one sentence (or "nothing significant found").
- `## Pre-conclusion audit` — files reviewed with read confirmation, all sixteen categories with findings-or-clean, areas that could not be fully verified and why.
- `## Findings` — the findings in the schema, P0 first.
- `## Category coverage` — the sixteen-category table.
- `## Killed findings` — killed candidates with reasons.
- `## Run stats and what was not checked` — coverage, untraced inputs, notes, limits.
