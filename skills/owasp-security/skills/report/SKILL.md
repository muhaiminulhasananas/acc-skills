---
name: report
description: "Phase 4 of owasp-security — write the findings in the fixed report format, highest severity first, with concrete fixes and verify steps, run stats, and the not-checked section."
---

# Report (OWASP Security, Phase 4)

Write the report the findings deserve: short, exact, and honest about what
was not checked.

## Inputs

- The triage phase return: findings, dropped list, checked-and-safe list,
  needs-verification list, counts.
- The scope phase return: tier, files reviewed vs in scope, report path.
- The language the user used (Bengali script for study/exam work and for a
  review he requested in Bengali; otherwise the language he used).

## Steps

1. **Write the report file** (standard/deep tier) at the scope report path,
   `~/workspace/owasp-security/<slug>_report.md`. Quick tier: no file —
   the findings go in chat in the same format, condensed to Critical and
   High in full plus a one-line table for the rest.
2. **Follow the report template exactly:**

   ```markdown
   # OWASP Security Review — <target>
   - Date: <today>
   - Tier: <quick | standard | deep>
   - Scope: <files reviewed> of <files in scope> files reviewed
   - Verdict: <one line — for example "2 High findings, both confirmed; no Critical findings">

   ## Findings (highest severity first)
   ### F-01 — [High] <title> (CWE-###, OWASP A##:2025)
   - **Location:** `path:line`
   - **Path:** <entry point> -> <hops> -> <sink>
   - **Evidence (verbatim):** <exact code, up to 10 lines>
   - **Impact (one sentence):** <what an attacker can actually do, in this project>
   - **Fix:** <concrete change, with a code snippet when it is not obvious>
   - **Verify:** <command, test, or manual check that proves the fix worked>
   - **Confidence:** Confirmed | Likely | Needs verification (<what could not be seen>)
   - **Status:** open

   ## Checked and safe
   - <one line per decoy: what was checked and why it is safe>

   ## Dropped candidates
   - <one line per dropped candidate: which rubric question it failed and why>

   ## What was not checked
   - <files over budget, languages with no checklist, anything the scope phase excluded — named, not waved away>

   ## Run stats
   - Candidates in: <n> | Findings out: <n> (Critical <n>, High <n>, Medium <n>, Low <n>, Info <n>) | Dropped: <n> | Needs verification: <n>
   ```

3. **Order findings highest severity first.** Within a severity, order by
   OWASP category (A01 → A10, then LLM, then ASI).
4. **Cap the findings at `MAX_FINDINGS` (40).** Report the 40
   highest-severity findings; the rest go in a "not reported — over budget"
   line with their count, never silently dropped.
5. **Say it plainly when nothing exploitable was found.** Write the verdict
   as "No exploitable findings" and do not pad the report with Info items
   to look thorough. A long list is what makes real findings get ignored.
6. **Never copy a secret value into the report.** If a finding is a leaked
   secret, describe where it is (file and line) and tell the user to rotate
   it. The secret value itself stays out of the report, out of chat, and
   out of every file.
7. **Keep fixes to one finding each.** A fix is a code snippet or an exact
   config change. If no concrete fix exists, mark the finding `no fix known`
   and say so. Never write "use better security" as a fix.
8. **Summarise in chat.** After writing the file, give the user the verdict,
   the Critical/High findings in full, the finding count by severity, the
   report path, and what was not checked — in his language.

## Rules

- Never change a finding's severity, ID, or evidence in this phase. If
  something looks wrong, send it back to triage — do not edit it here.
- Never add a finding that triage did not pass. The report phase writes;
  it does not judge.
- Never present a quick-tier chat answer as a complete project review.

## Return contract

Return exactly this, nothing else:

- `report_path:` the report file path, or "in chat" (quick tier).
- `verdict:` the one-line verdict.
- `findings_table:` ID, severity, OWASP/CWE IDs, file:line, one-sentence impact, confidence — every finding.
- `critical_and_high:` the full finding blocks for Critical and High findings.
- `not_checked:` the full "what was not checked" list.
- `run_stats:` candidates in, findings out by severity, dropped, needs verification.
