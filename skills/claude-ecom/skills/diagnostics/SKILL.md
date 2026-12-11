---
name: diagnostics
description: "Use in a claude-ecom review after the KPIs are computed: flag anomalies against fixed thresholds and write diagnostics where every claim cites the rows and columns behind it."
---

# Diagnostics (Claude-Ecom, Phase 3)

Your job: say what is wrong, and prove it. You recommend nothing — that is phase 4. You return findings, each tied to evidence, plus a list of what could not be verified.

## What you receive

The review folder path, `kpis.json` and `intake.json`, and `clean.csv` for tracing rows.

## Steps

### 1. Run the health checks

Evaluate all 23 checks in `references/health-checks.md` against
`kpis.json` (Revenue 12, Customer 5, Product 6). Each returns **pass /
watch / fail** (or `na` when its data is missing — never a guess). The
values are already in `kpis.json`; this step reads them off and records
the verdict, the value, and the threshold — it computes nothing new.

Rules from the original:

- A check whose data is missing is `na`, not a pass and not a finding.
- **Partial last month:** when `kpis.json` flags `partial_last_month`,
  MoM trend checks use the prior complete months — a partial month is
  never presented as a real performance signal.
- **Repeat share vs repeat rate:** repeat revenue share 0% together with
  a repeat purchase rate above 30% is a data-quality problem (the customer
  link is broken), not a business finding.
- The checks power the 🟢/🟡/🔴 markers on the KPI tree: a node's marker
  is the worst result among its mapped checks (🟢 all pass, 🟡 any watch
  and none fail, 🔴 any fail).

### 2. Run the anomaly flags

Apply every flag in the table to `kpis.json`. A flag fires only when its condition is met on the computed numbers — never on a feeling about the business. These are this skill's own Tk-at-stake layer on top of the original's checks: they put a Taka figure on the problem, where the health checks say pass/watch/fail.

| Flag | Condition | Severity |
| --- | --- | --- |
| High returns | return rate > 10% | high |
| Returns concentrated | one product/category holds > 50% of all returns | high |
| Delivery eats the order | delivery cost > 25% of AOV, or net delivery cost/order is negative (fee collected < cost paid) | high |
| Negative margin | margin/order < 0 overall, or in any category with 20+ orders | high |
| Thin margin | margin rate < 10% | medium |
| One-product dependence | top product > 40% of revenue | medium |
| One-customer dependence | top 10% of customers > 60% of revenue | medium |
| No repeat | repeat rate < 10% with 100+ customers | medium |
| Falling trend | orders down 20%+ for 2 consecutive periods | high |
| AOV collapse | AOV down 20%+ vs the previous period | medium |
| Data thin | any headline KPI covers < 50% of rows | medium |
| Single-day spike | one day holds > 3× the median daily orders | low — check for a promotion or a data error first |

### 2. Trace every fired flag to rows

For each fired flag, find the rows behind it in `clean.csv` with `muse.exec` (filter, count, list row numbers):

- The exact rows or row range (original row numbers from the intake file, so the user can find them).
- The column values that show the problem (for example: `category = medicine, return rate 22%, rows 41–58, 63, 71`).
- The size of the affected base: orders, revenue, and Tk value involved.

A flag whose rows cannot be traced is demoted to "could not verify" — it never appears as a finding.

### 3. Group non-pass checks into clusters

Apply `references/finding-clusters.md`: when 2+ related checks are
non-pass under a cluster's activation rule, write one cluster finding
instead of several separate ones. The four clusters — Promo-Led Growth
and Margin Compression, Assortment and Merchandising Misfit, Customer and
LTV Engine Weakness, Revenue Concentration Risk — activate in priority
order B → C → F → G. A cluster counts as structural only when it activates
in both a short window (trailing ~28 days) and a long window (trailing 90
days), or repeatedly across weeks; otherwise say so.

### 4. Diagnose, in cause order

For each traced flag and each activated cluster, write one diagnostic in
the finding format from `references/report-format.md` — **What is → Why it
matters → What to do**:

- **What is:** 1 sentence, quantitative fact, no interpretation.
- **Why it matters:** data-backed tension ("despite", "however", "but").
  Abstract concerns are prohibited.
- **What to do:** direction and rationale only, 1 sentence. The verbs
  "consider", "improve", "optimize", "explore" are prohibited — name the
  concrete move. Deadlines and success metrics belong to phase 4.

Never repeat a finding across periods — state it once at the most
structural level and reference supporting signals from shorter periods.
Apply the risk rubric in `references/report-format.md`: high-severity
risks must appear as findings; medium risks only if the period's finding
cap allows (30d: 1, 90d: 2, 365d: 3; 5–7 total); low risks are omitted.

For each diagnostic, label the cause kind and the check that would
disprove it. Distinguish three kinds, and label each:

- **Data problem** — the numbers look wrong because the file is wrong (duplicates intake missed, a miscoded status, a currency mix). Evidence: the rows themselves.
- **Cost problem** — the money is wrong (delivery cost, discounting, a loss-making product). Evidence: the margin and delivery cuts.
- **Demand problem** — customers are not coming back or not ordering enough (repeat rate, AOV, trend). Evidence: the repeat and period cuts.

When two causes could explain the same numbers, say so and name the check that would separate them — never pick one and hide the other.

### 5. Cross-check against the comparison points

Where the coordinator gave ShopExample comparison points (Tk 49 contribution per order on Tk 71 income; quick vs express tiers; the 4–5 km radius), state how the file's numbers compare, in one line per KPI, as context. A gap from the comparison point is context, not a flag — flags come only from the health checks in step 1 and the anomaly table in step 2. Where the file's dominant category matches a row in `references/benchmarks.md` (fashion, food/grocery, gadget accessories), the vertical thresholds may be cited as context too — never as a pass/fail verdict on their own.

## Return contract

Return exactly this, nothing else:

- **health_checks[]:** each of the 23 checks with `check`, `result` (pass / watch / fail / na), `value`, `threshold` — including the ones that passed, so the user sees what was checked.
- **findings[]:** each with `flag`, `severity`, `what` (one sentence, with numbers), `evidence` (file, columns, row numbers or row count, Tk value), `likely_cause` (data / cost / demand, with the reason), `would_disprove` (the check that would overturn it).
- **clusters[]:** each activated cluster with its name, the checks that fired, the hypothesis, and whether it counts as structural.
- **not_flagged[]:** the flags that did not fire, each with its computed value — so the user sees what was checked and passed.
- **could_not_verify[]:** every claim that lacked traceable rows, with the reason.
- **strongest_finding:** the single finding with the largest Tk value at stake, named explicitly for phase 4 to rank first unless phase 4 shows a larger impact elsewhere.

## Rules

- No finding without a row citation. "Returns are high" is not a finding; "return rate 14%, 62 of 440 orders, rows listed in findings.json, Tk 26,100 of revenue returned" is.
- Never diagnose from a KPI whose coverage is under 50% — that goes in `could_not_verify` with the coverage stated.
- Never state a cause the evidence does not support. When the cause is unknown, the diagnostic says "cause unknown — the check that would tell us is X".
