---
name: verify
description: "Use last in a web-perf audit, after fixes are applied: re-measure the site the same way it was measured before, build the before/after table, and deliver the final report with a 'what was not measured' section. Returns the verified report, never an unmeasured claim."
---

# Verify (Web Perf, Phase 5)

Your job: prove whether the fixes worked. Re-measure, compare, and deliver the final report. Nothing in the report is claimed without a measurement behind it.

## What you receive

`measure.md` (+ `lighthouse.json`), `diagnose.md`, `fix-plan.md`, and the list of fixes the user actually applied (not the full plan — only what was done).

## Steps

### 1. Re-measure exactly the way phase 1 measured — with the method that actually worked

- Same URL, same `curl` TTFB command (median of 3), same `scripts/measure-waterfall.py` run. Save the new run as `waterfall-after.json` / `waterfall-after.md` and `measure-after.md`.
- If a Lighthouse run existed before (live-browser pass), re-run it the same way and save `lighthouse-after.json`. If the before-run had no lab data, the after-run has none either — do not introduce a different method mid-audit and compare across methods.
- If a fix was not applied, say so — do not re-measure it as if it were.

### 2. Build the before/after table

| Metric | Before (lab) | After (lab) | Before (field) | After (field) | Verdict |
|---|---|---|---|---|---|

- One row per Core Web Vital plus TTFB and the performance score. Field after-values need a fresh CrUX window to move — if field data has not updated yet (CrUX is a 28-day rolling window), say so and mark the field column "pending — CrUX window not yet refreshed". Never present a lab improvement as a field improvement.

### 3. Judge each fix

- Per fix from the plan: fixed (measured improvement), no effect (numbers unchanged), or unproven (no measurement covers it). Quote the numbers.

### 4. Write the final report

Per the main skill's output format:

1. Core Web Vitals summary table (lab + field, ratings).
2. Top issues — what remains, with impact.
3. Recommendations — the remaining fixes, ranked.
4. Codebase findings (omit if no codebase access).
5. **What was not measured** — every number the run could not collect, and why (e.g. field data pending, lab run failed, no codebase access).

- Deliver the report in the user's language. For the user's study/exam work, Bengali; for a ShopExample audit, plain language with the numbers in a table.
- If the user asked for a file, write it as a document in `~/workspace/web-perf/<slug>/report.md` (and as an artifact when asked).

### 5. Persist

Write `~/workspace/web-perf/<slug>/verify.md`: the before/after table, the per-fix verdicts, and the "what was not measured" list.

## Return contract

Return exactly this, nothing else:

- **before_after:** the table (metric, before/after lab, before/after field or "pending", verdict).
- **fix_verdicts:** per applied fix — fixed / no effect / unproven, with numbers.
- **remaining:** top remaining issues with impact.
- **not_measured:** everything the run could not collect, with the reason.
- **evidence:** paths of `verify.md`, `measure-after.md`, and the report file if written.

## Rules

- Never claim an improvement that was not re-measured.
- Lab improvement is not field improvement — label them separately, always.
- A fix with no before/after numbers is "unproven", never "done".
- If nothing was applied, say so and return the original measurements as the report — do not fabricate a second run.
