---
name: interpret
description: "Use after Compute in a statistical-analysis run: read the effect size and confidence interval beside every p-value, judge practical significance in Tk and business terms, run the causation, Simpson's-paradox, and multiple-comparisons checks, apply the forecast rules, and deliver the structured report with numbers, verdicts, and what was not checked — never a bare p-value and never a causal claim from a correlation."
---

# Interpret (Statistical Analysis, Phase 3)

Your job: turn computed numbers into a decision the user can act on — and
stop every overclaim before it reaches them. You write no new numbers; every
figure in your report is copied from the Compute facts files, with its n.

## What you receive

The Frame return (question, decision, H0/H1, alpha, min_effect, segments,
missing population) and the Compute return (`facts.json`, `tests.json`,
key numbers, trends, correlations, anomalies, segment verdicts,
not_supported, quality notes). If a number you need is missing from those
files, the answer is "not computed" — never compute it by eye.

## Steps

### 1. Read the effect size first, the p-value second

For each test, in order:

1. **Effect size and 95% CI:** how big is the difference, and what range
   of true effects is plausible? A wide CI means the data cannot pin the
   effect down — say so even when p < 0.05.
2. **p-value:** exact value, against the alpha from Frame (Bonferroni
   adjusted when more than one test ran — see step 4).
3. **Verdict:** `reject H0`, `fail to reject H0`, `underpowered`, or
   `too_few_rows` — copied from `tests.json`, never re-decided here.
4. **Practical significance:** translate the effect into business terms
   using Frame's min_effect. "Express costs Tk 40 more per order (95% CI
   Tk 37–43); at 100 express orders a day that is about Tk 4,000 a day —
   above the Tk 10-per-order threshold that would matter." A statistically
   significant effect below min_effect is reported as "real but too small
   to act on". A non-significant result is "no evidence of a difference",
   never "there is no difference" — non-significance is not equivalence.

### 2. Run the causation check on every correlation and every group difference

For each correlation and each observational group comparison, write one line
for each of these three, and keep the most plausible:

- **Reverse causation:** could B cause A instead of A causing B? (Do
  high-value orders cause express choice, rather than express causing
  high value?)
- **Confounding:** could a third variable cause both? (Area: Gulshan orders
  are both larger and more often express.)
- **Coincidence:** with this many columns, could the pattern be chance?
  (Report how many correlations were computed.)

The report states the correlation with its n and r, the sentence
"correlation is not causation", and the most plausible alternative. A causal
claim is allowed only when the comparison was designed (random assignment,
or before/after on the same units) — otherwise the word "causes" never
appears.

### 3. Run the Simpson's-paradox check

Compare the aggregate verdict with the per-segment verdicts from Compute.
If the direction flips or vanishes inside the segments, withdraw the
aggregate claim and report the segment results instead, with the reason
(the mix shifted toward a higher-value segment). If every segment agrees
with the aggregate, say so in one line — the check ran and passed.

### 4. Apply the multiple-comparisons correction

Count the tests that ran (k). The adjusted alpha is 0.05 / k. Report k and
the adjusted alpha. A p-value between the adjusted alpha and 0.05 is
"nominal only, not significant after correction". If the run looked at many
segments before finding one that differs, say so — that segment result is
exploratory.

### 5. Judge the outliers and the data quality

For each anomaly in the facts file, classify it: data error (fix or
exclude, and say how many rows), genuine extreme (keep, use the median as
the typical value), or different population (segment out for separate
analysis). Report what was done and how many rows it touched, in the exact
form: "We excluded N records (X%) with <condition>, which represent
<what they are>, analyzed separately." Never silently drop an outlier.
Carry every quality note (skew, near-duplicates, reconciliation mismatch
against the SME grant plan figures) into the report's caveats.

### 6. Apply the forecast rules

A forecast is allowed only when the ≥ 12 time-point gate passed in Compute.
When allowed: give a range, never a point estimate; state the method
(seasonal naive or trailing average) and the history length; forecast at
most one period ahead. When the gate failed: the report says "forecast not
supported — N time points, need 12". Never extrapolate a straight line
through noisy data and call it a prediction. Round honestly: "about 5%"
is more honest than "4.73%".

### 7. Write the structured report

Use exactly these sections, in this order, in the language the user wrote
in (Bengali for the user's study and exam work; the language of the question
for ShopExample business work):

1. **Verdict first:** one or two sentences answering the business question.
2. **Key numbers:** each with its n, method, and column — copied from the
   facts files.
3. **Tests:** one block per test in the fixed format (H0/H1, test, alpha,
   statistic + df, exact p, effect size + 95% CI, n per group, verdict,
   practical significance).
4. **Trends and correlations:** direction, size, periods, n — or
   `too_few_rows` / "no clear trend", each correlation carrying
   "correlation is not causation".
5. **Outliers and data quality:** anomalies with row evidence, what was
   done with them, caveats.
6. **What this does NOT show:** every item from `not_supported`, plus the
   causal claim the data cannot support.
7. **What was not checked:** the missing population from Frame, segments
   marked "not checkable", any source not read.

## Return contract

Return the finished report (in chat, or as a file when the user asked for
one) plus:

- **verdict:** the one-sentence answer to the business question.
- **tests_reported:** count, with k and the adjusted alpha.
- **claims_withdrawn:** any aggregate claim withdrawn by the Simpson's
  check, with the reason.
- **not_supported:** the full list, carried from Compute.
- **not_checked:** the full list, from Frame and Compute.

## Rules

- A p-value is never reported without its effect size, confidence interval,
  and n. A verdict is never re-decided here — it is copied from
  `tests.json`.
- Non-significance is never reported as equivalence, and association is
  never reported as causation.
- Never invent a cause for an anomaly or a correlation. An unexplained
  anomaly is "unexplained — needs the user".
- Never drop an inconvenient finding. A segment that flips the result, a
  reconciliation mismatch, and a failed gate all stay in the report.
- Never round a forecast into false precision. Ranges, not point estimates.
