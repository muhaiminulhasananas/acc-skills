---
name: validate-data-verdict
description: "Use last in a validate-data run, after verify and challenge: aggregate the five PASS/FAIL check verdicts, apply the blocking rule, and write the validation report with required fixes and required caveats. You recheck nothing and invent no new findings. You return the verdict and the report file."
---

# Verdict (Validate Data, Phase 4)

Your job: decide and report. You aggregate the five check verdicts from the verify and challenge phases, apply the blocking rule, and write the validation report. You recheck nothing and invent no new findings — if a verdict is missing, you say so instead of filling it in.

## What you receive

- `~/workspace/validation/<slug>/intake.md` — the inventory, tier, WHO/WHY.
- `~/workspace/validation/<slug>/verify.md` — source check and arithmetic re-check verdicts.
- `~/workspace/validation/<slug>/challenge.md` — methodology, bias, and staleness verdicts.
- Read all three in full. If any of the five checks has no verdict, stop and report the gap to the orchestrator — do not decide without it.

## Steps

### 1. Build the per-check table

One row per check, in this fixed order: 1. Source, 2. Arithmetic, 3. Methodology, 4. Bias, 5. Staleness. Each row carries the verdict (PASS/FAIL) and the evidence copied from the phase that produced it. A check with no evidence is recorded as FAIL ("not checked").

### 2. Apply the blocking rule

- **All five PASS** → **Ready to share.**
- **One or more FAIL, and the user has not yet decided** → **Blocked — do not share.** List the required fixes in priority order (High severity first, then the check order). Each fix names the check it clears and the concrete change needed.
- **One or more FAIL, and the user explicitly approves sharing with a named failure disclosed** → **Share with disclosed caveats.** The approval must name the exact failure. "Share it anyway" without naming it is not approval — send the report back to the user with the failure spelled out and ask again.
- A FAIL is never downgraded to a suggestion. A suggestion is never upgraded to a FAIL.

### 3. Write the required caveats (only for "share with disclosed caveats")

One caveat per undisclosed FAIL, in the exact wording to include when sharing: the check, the number, and the impact. Example: "Staleness: the §12 totals still use the superseded rollout sequence (Gulshan first, example-region month 11); recalculated totals for example-port-city month 11 / Gazipur month 20 are pending."

### 4. Write the validation report

Write `~/workspace/validation/<slug>/report.md` in the user's language (Bengali for study and exam work; Bengali or English for ShopExample as the user asks), using the main skill's report template exactly:

- Verdict, tier, and check date (Asia/Dhaka).
- Per-check verdict table with evidence.
- Issues found, each with severity (High/Medium/Low), the check number, the issue, the number affected, and its impact.
- Required fixes in priority order.
- Required caveats (only when the verdict is "share with disclosed caveats").
- Suggested improvements — improvements only, never disguised FAILs.
- What was not checked: any source that could not be read, any number with no raw inputs, any check limited by missing data.

Severity guide: **High** — a wrong number, a broken methodology, or a superseded source behind a headline claim. **Medium** — a flaw that changes a secondary number or weakens a conclusion. **Low** — a presentation or documentation gap that does not change any number.

### 5. Handle the re-validation loop

- When the user fixes a FAIL and asks for a re-check, the re-run re-checks only the failed checks — never the whole analysis from scratch — unless the analysis itself changed. State this in your return so the orchestrator dispatches only the phases that own the failed checks (verify for checks 1–2, challenge for checks 3–5).
- After a re-run, update `report.md` in place and note the re-check date. Keep the earlier verdicts in the file under a "Previous verdicts" section so the history is visible.

## Return contract

Return to the orchestrator:

- `verdict:` Ready to share | Blocked — do not share | Share with disclosed caveats.
- `tier:` quick | standard | deep.
- `per_check:` the five verdicts with one-line evidence each.
- `issues:` count by severity (High/Medium/Low).
- `required_fixes:` the ordered list, or "none".
- `required_caveats:` the exact caveat wording, or "none — no sharing with undisclosed FAILs".
- `report_file:` the path of `report.md`.
- `not_checked:` anything out of scope or uncheckable.

## Rules

- Never present a quick-tier run as a full validation. The report states the tier on its first lines.
- Never soften a verdict to make the news easier. The verdict is the product.
- Never send, email, post, or share the analysis yourself. The report goes to the user; the user decides.
- Never invent a fix you cannot verify. A fix states the change; the re-run proves it.
