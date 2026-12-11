# KPI Definitions — Claude-Ecom

Every KPI in `kpis.json`, with its formula and its coverage rule. A KPI is
computed on the rows that carry the columns it needs; the row count behind
it is recorded next to it as `coverage_rows` and `coverage_share`.

**Null contract (script rule):** a KPI whose column is missing — or whose
column is present but holds no usable values — is `null`, with a note
naming the column. A missing column never crashes the script and never
produces an estimate. (Regression 2026-11-16: a file with an empty
`delivery_cost` column crashed `compute_kpis.py` with `TypeError:
'NoneType' / 'float'`; the script's `div()` is now None-safe on both
sides, and every derived KPI uses the null-safe rounding helper.)

## Scale

| KPI | Formula |
| --- | --- |
| total_revenue | sum of `order_value` over delivered + returned + refunded orders (cancelled orders excluded; their value is reported separately as `cancelled_value`) |
| total_orders | count of distinct `order_id` values, excluding cancelled orders |
| total_items | sum of `quantity` |
| unique_customers | count of distinct `customer_id` values (blank customer IDs excluded from this count) |
| period_covered | min `date` to max `date` in the clean file |
| active_days | count of distinct dates with at least one order |

## Basket

| KPI | Formula |
| --- | --- |
| aov | total_revenue / total_orders |
| items_per_order | total_items / total_orders |
| discount_share | sum of `discount` / (sum of `order_value` + sum of `discount`); `null` when no discount column exists |

## Repeat

| KPI | Formula |
| --- | --- |
| repeat_rate | customers with 2+ orders / unique_customers |
| orders_per_customer | total_orders / unique_customers |
| repeat_revenue_share | revenue from customers with 2+ orders / total_revenue |

## Margin

| KPI | Formula |
| --- | --- |
| gross_margin | total_revenue − sum of `product_cost` (over the same orders as total_revenue) |
| margin_per_order | gross_margin / total_orders |
| margin_rate | gross_margin / total_revenue |
| contribution_per_order | (total_revenue − sum of `product_cost` − sum of `delivery_cost`) / total_orders; `null` when either cost column is missing |

ShopExample comparison point (the user's own SME grant figures, context only):
contribution Tk 49 per order on Tk 71 income per order. It is a comparison
point for the report, never an input to any formula above.

## Delivery

| KPI | Formula |
| --- | --- |
| delivery_cost_per_order | sum of `delivery_cost` / total_orders |
| delivery_cost_share_of_aov | delivery_cost_per_order / aov |
| delivery_fee_collected_per_order | sum of `delivery_fee` / total_orders |
| net_delivery_cost_per_order | delivery_cost_per_order − delivery_fee_collected_per_order |

## Quality

| KPI | Formula |
| --- | --- |
| return_rate | returned orders / total_orders (total_orders here includes returned orders, excludes cancelled ones) |
| refund_rate | refunded orders / total_orders |
| cancelled_rate | cancelled orders / (total_orders + cancelled orders) |
| returned_value | sum of `order_value` over returned orders |
| refunded_value | sum of `order_value` over refunded orders |

## Trend

Week-on-week change for the last 4 periods, for orders, revenue, and AOV:

```text
change_pct = (this_period − previous_period) / previous_period × 100
```

A period with fewer than 10 orders is labelled "thin — read with care" and
its change is still shown, with the label attached.

## Trailing windows, KPI tree, drivers (added 2026-11-16 re-research)

From the original's `review_engine.py` / `periods.py`. Reference date = the
latest order date. A trailing window is `[ref − days + 1, ref]`; the prior
window is the equal-length window ending the day before it starts.

| KPI | Formula |
| --- | --- |
| data_coverage.30d / 90d / 365d | data span ≥ 45 / 120 / 400 days. Only covered periods are computed. |
| period summary | revenue, orders, AOV, customers in the window; `_change` fields are proportional change vs the prior window (0.08 = +8%) |
| new_customer_revenue | revenue in the window from customers whose first order falls inside the window |
| returning_customer_revenue | revenue in the window from all other customers in the window |
| new_customer_aov / returning_customer_aov | new (returning) revenue / new (returning) orders in the window |
| drivers.aov_effect | (current AOV − prior AOV) × current orders |
| drivers.volume_effect | (current orders − prior orders) × prior AOV |
| drivers.mix_effect | total revenue change − aov_effect − volume_effect (residual) |
| monthly_trend | one entry per month with data in the trailing 365d: revenue, orders, AOV, customers, days_with_data; `partial: true` when days_with_data < half the month's days |
| annualised_revenue | total_revenue × 365 / data_span_days when span < 365 days, else total_revenue |
| partial_last_month | true when the latest month in monthly_trend is partial — MoM comparisons then use the prior complete months, never the partial month |

## Discount (added 2026-11-16 re-research)

| KPI | Formula |
| --- | --- |
| avg_discount_rate | sum of `discount` / (sum of `order_value` + sum of `discount`); `null` when no discount column exists |
| discounted_order_ratio | orders with discount > 0 / total_orders |
| discount_rate_trend | least-squares slope of monthly discount rates: slope > 0.005 → "increasing", < −0.005 → "decreasing", else "stable" |

## Volatility and concentration (added 2026-11-16 re-research)

| KPI | Formula |
| --- | --- |
| daily_revenue_cv | standard deviation of daily revenue / mean daily revenue; `null` with fewer than 2 days |
| largest_order_share | largest single order value / total_revenue |
| top20_revenue_share | revenue of the top 20% of products / total_revenue |
| top3_revenue_share | revenue of the top 3 products / total_revenue |

## RFM and purchase intervals (added 2026-11-16 re-research)

Recency = days from the customer's last order to the latest order date;
frequency = distinct orders; monetary = total revenue. Each scored 1–5 by
rank quintile (recency inverted so recent = high). Segments per
`references/health-checks.md`.

| KPI | Formula |
| --- | --- |
| rfm_segments | share of customers in each segment: Champions, Loyal, New Customers, Potential, At Risk, Lost |
| champions_loyal_share | (Champions + Loyal) / unique_customers |
| at_risk_share / lost_share | At Risk (Lost) customers / unique_customers |
| avg_purchase_interval_days | mean, over customers with 2+ orders, of the mean gap between their consecutive orders |
| days_to_second_purchase | mean days between a customer's first and second order, over customers with 2+ orders |

## Product (added 2026-11-16 re-research)

Product key is the `product` column when present, else `category`. One
order's value is attributed to its first listed product when an order
carries several products — an approximation the report must state when it
matters (exact per-line splits need line-level values).

| KPI | Formula |
| --- | --- |
| product_revenue_top | top 10 products by revenue, each with share and ABC class |
| abc class | A = cumulative revenue share ≤ 80%, B = ≤ 95%, C = rest |
| converting_sku_rate | products with at least one sale / all products seen in the file (1.0 when the file has no separate product list) |
| multi_item_order_rate | orders with 2+ distinct products / total_orders |
| cross_sell_pairs_lift_gt2 | product pairs bought together with lift = support / (P(a) × P(b)) > 2.0, top 5 by lift; pairs need count ≥ max(2, 1% of orders) |
| lifecycle | per product: Launch (< 2 months of data), else Growth / Decline / Mature from the 3-month revenue slope relative to its mean (> +10% Growth, < −10% Decline) |
| decline_stage_share | Decline-stage products / all products |
| price_tier_count | distinct price tiers from quartiles of per-product mean order value (1–4) |
| margin_by_category | (revenue − product_cost) / revenue per category; `null` without cost and category columns |
| negative_margin_categories | categories whose margin rate is below 0 |
| free_shipping.suggested_threshold | median order value × 1.2, rounded to the nearest 100 |
| free_shipping.orders_below_threshold_pct | orders below the suggested threshold / total_orders |
| free_shipping.potential_aov_lift | (suggested threshold − mean of orders in [0.8× threshold, threshold)) / current AOV |

## Data quality (added 2026-11-16 re-research)

`data_quality[]` in `kpis.json` lists warnings the report must mention in
Data Notes: `partial_period` (latest month has under half its days of
data), `short_data_span` (span < 90 days — 90d and 365d unavailable),
`limited_data_span` (span < 365 days — 365d may be unavailable, no YoY).
A KPI computed on a subset says its coverage: the row count behind it and
the share of all rows.
