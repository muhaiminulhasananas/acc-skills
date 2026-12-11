# Benchmarks — Claude-Ecom

Distilled from the original's `benchmarks.md` (six D2C verticals). These
thresholds contextualise four high-variance KPIs: repeat purchase rate,
AOV, discount rate, and gross margin.

## Scope warning — read first

- These are **US-dollar D2C benchmarks** for brand-owned online stores in
  competitive markets. They are context, never a pass/fail verdict on
  their own — for ShopExample, the file's own numbers and the user's comparison
  points (Tk 49 contribution per order on Tk 71 income) decide what counts
  as a problem. A threshold miss is a prompt to investigate, not a grade.
- Multi-brand retailers, resellers, and marketplace sellers typically run
  **10–20 percentage points lower** on gross margin than brand-owned DTC —
  adjust before judging.
- The discount-rate KPI is the **average realised discount across all
  orders in the period**, not the peak markdown depth of one sale event.
  Peak event depths run much higher and say nothing on their own.
- CAC and LTV:CAC are intentionally excluded here. A store with a low
  repeat rate but high per-order LTV (for example high-AOV electronics)
  can still be healthy on a full-funnel basis. Never judge health from
  these four KPIs alone.

## Pass / Watch / Fail by vertical

### Fashion & Apparel (ShopExample's first priority)

| KPI | Pass | Watch | Fail | Typical range |
| --- | --- | --- | --- | --- |
| Repeat purchase rate | ≥ 25% | 15–24.9% | < 15% | ~15–30% |
| AOV | ≥ $160 | $120–159 | < $120 | ~$150–220 |
| Discount rate | ≤ 20% | 20.1–30% | > 30% | ~10–25% |
| Gross margin | ≥ 50% | 40–49.9% | < 40% | ~45–60% |

Fashion peaks Aug–Sep (back-to-school) and Nov–Dec (holiday). Structural
risks: seasonal inventory (stockouts in winners, long-tail overstock),
promo-trained customers. Playbook: assortment discipline + lifecycle
merchandising, promo architecture (fewer, clearer moments; tiered
thresholds), a second-order path (styling flows, "complete the look"
bundles) to pull the second purchase forward.

### Beauty & Cosmetics

| KPI | Pass | Watch | Fail | Typical range |
| --- | --- | --- | --- | --- |
| Repeat purchase rate | ≥ 30% | 20–29.9% | < 20% | ~20–40% |
| AOV | ≥ $120 | $80–119 | < $80 | ~$80–170 |
| Discount rate | ≤ 15% | 15.1–25% | > 25% | ~10–20% |
| Gross margin | ≥ 65% | 55–64.9% | < 55% | ~55–75% |

### Food & Beverage / Grocery

| KPI | Pass | Watch | Fail | Typical range |
| --- | --- | --- | --- | --- |
| Repeat purchase rate | ≥ 40% | 25–39.9% | < 25% | ~25–45% |
| AOV | ≥ $65 | $50–64 | < $50 | ~$55–90 |
| Discount rate | ≤ 10% | 10.1–15% | > 15% | ~5–15% |
| Gross margin | ≥ 25% | 18–24.9% | < 18% | ~18–35% |

Repeat rates are structurally higher here (consumables replenish), and
margins structurally thinner — do not judge a grocery line by fashion
thresholds.

### Electronics & Gadgets (ShopExample's third priority)

| KPI | Pass | Watch | Fail | Typical range |
| --- | --- | --- | --- | --- |
| Repeat purchase rate | ≥ 12% | 8–11.9% | < 8% | ~8–15% |
| AOV | ≥ $180 | $120–179 | < $120 | ~$120–250+ |
| Discount rate | ≤ 15% | 15.1–25% | > 25% | ~10–25% |
| Gross margin | ≥ 25% | 15–24.9% | < 15% | ~15–30% |

Repeat is structurally low (long replacement cycles) and margins thin
(price transparency). Playbook: bundles and services (warranty, setup,
accessory kits) to lift AOV while protecting margin; event-led promo, not
constant markdowns.

### Home & Living

| KPI | Pass | Watch | Fail | Typical range |
| --- | --- | --- | --- | --- |
| Repeat purchase rate | ≥ 15% | 10–14.9% | < 10% | ~10–20% |
| AOV | ≥ $250 | $150–249 | < $150 | ~$200–350+ |
| Discount rate | ≤ 15% | 15.1–25% | > 25% | ~10–20% |
| Gross margin | ≥ 35% | 25–34.9% | < 25% | ~25–35% |

### Health & Wellness

| KPI | Pass | Watch | Fail | Typical range |
| --- | --- | --- | --- | --- |
| Repeat purchase rate | ≥ 30% | 18–29.9% | < 18% | ~18–40% |
| AOV | ≥ $75 | $55–74 | < $55 | ~$55–90 |
| Discount rate | ≤ 15% | 15.1–25% | > 25% | ~5–20% |
| Gross margin | ≥ 50% | 40–49.9% | < 40% | ~40–60% |

## Repeat-rate context (all verticals)

| Category | Repeat rate | Repeat revenue share |
| --- | --- | --- |
| Overall ecommerce | 15–30% | 25–45% |
| Consumables (top) | 39–44% | 62–67% |
| Health & supplements | 29% | 45–55% |
| Beauty & cosmetics | 25.9% | 35–45% |
| Fashion & apparel | 15–26% | 13–25% |
| Home & furniture | 14.7% | 12–18% |
| Pet supplies | 30%+ | 45–55% |
| Grocery & food delivery | 30–40%+ | 50–65% |
| Durables / high-ticket | 11–17% | 12–18% |

Use the row that matches the file's dominant category (for ShopExample:
fashion first, then medicine, then gadget accessories). When a file mixes
categories, compare per category, not blended.
