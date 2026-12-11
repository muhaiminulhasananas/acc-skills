# Impact Formulas — Claude-Ecom

How the action plan turns a finding into a Tk/month estimate. Adapted from
the original's `impact-formulas.md` and `checks.py` (severity-based
estimates plus one check-specific formula). Every estimate shows its
arithmetic; an estimate without a shown basis is not ranked.

## The default rule (kept from the build)

```text
expected impact (Tk/month) = affected base per month × per-order effect
```

- **Affected base per month:** the orders or revenue the finding touches,
  scaled to a month from the file's period.
- **Per-order effect:** the Tk saved or gained per affected order when the
  fix works (for example delivery cost/order falling from Tk 58 to Tk 38
  saves Tk 20 per express order).
- An action whose arithmetic cannot be shown is labelled "impact unknown"
  and ranks below every action with a shown figure.

## Severity-based annual impact (original fallback)

When no check-specific formula exists, the original estimates annual
revenue impact from severity, on **annualised revenue** (revenue × 365 /
data span when the span is under 365 days; otherwise total revenue):

| Severity | Annual impact | Confidence |
| --- | --- | --- |
| critical | 3% of annualised revenue | high |
| high | 1.5% of annualised revenue | medium |
| medium | 0.5% of annualised revenue | low |
| low | 0.1% of annualised revenue | low |

Watch results halve the percentage. Use this only as a **rough ordering
aid** — label it "severity-based estimate, low confidence" in the report
and prefer a check-specific formula whenever one applies. Never present a
severity-based figure as a measured saving.

## Check-specific formulas (original)

### Discount reduction — margin recovery

```text
margin recovered per 1pp reduction = discounted revenue × 0.01
```

Worked example from the original (per 1pp): annual gross revenue $12M,
discounted portion $4M, current average discount 20% → $40,000/year
recovered per percentage point. The margin-erosion table the original
gives: at 30% gross margin a 10% discount gives away 33% of profit, a 20%
discount 67%, a 30% discount sells at cost; at 50% margin the same
discounts give away 20% / 40% / 60%.

For ShopExample in Tk: margin recovered per 1pp = (revenue from discounted
orders) × 0.01 per month, scaled to the file's period. State the
discounted-revenue base explicitly.

### Repeat purchase rate — LTV uplift

```text
uplift per 1pp RPR improvement = new customers × 0.01 × (LTV of repeat buyer − LTV of one-time buyer)
```

Original worked example (per 1pp): 50,000 annual new customers, one-time
LTV $215, repeat-buyer LTV $538 (2.5×) → $161,500/year. LTV multipliers
by purchase count from the original: 1 purchase = 1.0×, 2 = 2.5×,
3 = 3.8×, 5+ = 7.3×; ~18.8% of first-time buyers make a second purchase,
~38.8% of second-time buyers make a third.

For ShopExample in Tk: use the file's own new-customer count and AOVs
(new-customer AOV vs returning-customer AOV from the KPI tree) instead of
the original's dollar LTVs. If the file cannot supply a repeat-buyer LTV,
say so and fall back to the severity-based estimate with low confidence —
never import the original's $215/$538 figures as if they were ShopExample's.

### Repeat revenue share — CAC savings

```text
savings per 1pp shift (new → repeat) = annualised revenue × 0.01 × CAC rate on new revenue
```

Original worked example (per 1pp): $10M annual revenue, CAC at 25% of new
revenue → $25,000/year in CAC savings, plus lower volatility. Only use
when the user supplies a CAC figure; without one, this formula does not apply.

## Priority order (original)

1. Repeat purchase rate — medium effort, very high (LTV) impact, 4–12 weeks.
2. Average discount rate — low effort, medium-high impact, immediate.
3. Repeat revenue share — medium effort, medium impact, 8–24 weeks.

## Timelines by severity (original `checks.py`)

| Severity | Timeline |
| --- | --- |
| critical | this week |
| high | this month |
| medium | this quarter |
| low | this quarter |

## Impact chains

Improving one metric cascades: a higher repeat purchase rate raises
repeat revenue share, which lowers blended CAC and steadies revenue;
reducing discounts recovers margin directly and improves full-price
conversion. When an action's impact depends on a chain, say which link is
assumed and what would break it.
