---
name: validate-data-challenge
description: "Use in a validate-data run after verify, to execute check 3 (methodology), check 4 (bias), and check 5 (staleness): test definitions, periods, and comparisons for consistency, run the pitfall catalog against the analysis, and test every source for currency. You recheck no arithmetic. You return a PASS/FAIL verdict per check with the evidence that decided it."
---

# Challenge (Validate Data, Phase 3)

Your job: attack the analysis. Three checks, all adversarial: methodology (are the definitions, populations, and comparisons sound?), bias (is a pitfall from the catalog in play?), and staleness (is every source current enough for the decision?). You recheck no arithmetic — the verify phase already owns that.

## What you receive

The intake inventory (`~/workspace/validation/<slug>/intake.md`) and the verify verdicts (`~/workspace/validation/<slug>/verify.md`). Read both in full. You also need the analysis itself for the parts intake copied verbatim — read it when a definition or period needs its surrounding context.

## Steps

### 1. Methodology check

Test each of these, one by one, against the intake definitions and periods:

- **Question framing:** does the analysis answer the question it claims to answer? Could the question be read a different way, and would that change the answer?
- **Population definition:** is the analysed population correctly defined? Who is excluded, and does the exclusion change the conclusion? Ask "who is NOT in this dataset?"
- **Metric definitions:** is each metric defined once, clearly, and used the same way everywhere? Flag any metric whose definition shifts between periods, segments, or pages.
- **Baseline and comparison:** are compared periods the same length? Are cohort sizes and contexts comparable? Flag a partial period compared to a full one, and any comparison across a definition change.
- **Filters and joins:** are filters applied consistently across all metrics? Do joins inflate counts (check row counts before and after; count entities with `COUNT(DISTINCT id)`)?
- **PASS** when every test holds. **FAIL** when any test fails — record which test, the exact definition or period involved, and the impact on the conclusion.

### 2. Bias check — run the pitfall catalog

Test the analysis against each pitfall. For each one, record "in play" with the evidence, or "not in play" with the one-line reason.

- **Join explosion** — many-to-many join inflating counts and sums.
- **Survivorship bias** — only surviving entities analysed; churned, failed, or deleted ones missing.
- **Incomplete period comparison** — partial period vs full period.
- **Denominator shifting** — denominator changed between periods.
- **Average of averages** — pre-computed averages averaged across unequal group sizes.
- **Timezone mismatch** — sources in different timezones or with different cutoffs. ShopExample and Bangladesh figures use Asia/Dhaka; record the timezone actually used.
- **Selection bias in segmentation** — segments defined by the outcome being measured.
- **Simpson's paradox** — trend reverses between aggregated and segmented views; check both levels.
- **Correlation as causation** — a correlation stated as a cause with no causal evidence.
- **Small samples** — n too small to support the claim; state n and what it can support.
- **Outliers driving an average** — one extreme value moving the mean; compare mean vs median.
- **Cherry-picked ranges** — a time range chosen because it favours the narrative.
- **Look-ahead bias** — future information used to explain the past.
- **PASS** when no pitfall is in play. **FAIL** when any pitfall is in play — record the pitfall, the numbers it affects, and how the conclusion changes if it is corrected.

### 3. Staleness check

For each source in the intake list:

- Record the source's as-of date and the date of the decision the analysis supports.
- **PASS** when the source is current enough for that decision. A source from before a known change — a superseded plan, a revised rollout sequence, an expired rate — fails even if it was current when the analysis was first written.
- **FAIL** when any source is superseded or too old for the decision. Name the superseding fact: for ShopExample, the live rollout sequence is example-city first, then example-port-city month 11, then Gazipur month 20, with example-region dropped — any figure built on the old Gulshan-first / example-region month 11 / example-port-city month 19 sequence fails this check. For rates and market figures, the live source's date decides.
- When you cannot determine a source's date, record it as FAIL ("date unknown"), never as PASS.

### 4. Deep tier — second adversarial pass

On deep tier only: after steps 1–3, re-read the analysis once with the single question "what would make this conclusion false?" Write down the strongest counter-argument you can build from the evidence, even if you do not believe it. If the counter-argument holds, it becomes a FAIL in the check it belongs to.

### 5. Persist the verdicts

Write `~/workspace/validation/<slug>/challenge.md` with three sections (methodology, bias, staleness), each ending in its PASS/FAIL verdict with evidence, plus the pitfall table from step 2.

## Return contract

Return to the orchestrator:

- `methodology_check:` PASS or FAIL, with the failing test, the definition or period involved, and the impact.
- `bias_check:` PASS or FAIL, with each pitfall in play (or "none in play").
- `staleness_check:` PASS or FAIL, with the superseded source and the superseding fact.
- `counter_argument:` (deep tier only) the strongest case against the conclusion, and whether it holds.
- `challenge_file:` the path of `challenge.md`.

## Rules

- Attack the analysis, not the author. Every FAIL names the check, the number, and the impact — never a judgement of the person.
- A pitfall you cannot rule out is not "not in play" — it is "cannot rule out", and it goes in the report as an open question, not a PASS.
- Never downgrade a FAIL to a suggestion because the fix looks hard. Difficulty does not change the verdict.
- Never introduce a new number of your own. If a corrected figure is needed, state what the recompute must use — the verify phase (or a re-run of it) produces it.
