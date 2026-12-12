# Forecasting methods, accuracy metrics, segmentation

Planning is being wrong by a known amount in the cheaper direction, with
buffers sized to uncertainty. Segment first, forecast second, buffer
third — a single method across the whole assortment is wrong everywhere.

## ABC/XYZ segmentation

- **ABC** by value contribution (revenue or margin): A ≈ top ~80% of
  value from few SKUs, B middle, C long tail. Review cadence and service
  targets follow value.
- **XYZ** by demand variability (coefficient of variation): X stable,
  Y moderate/seasonal, Z erratic/intermittent. Method choice follows
  variability.
- The 9-cell grid drives policy: AX gets tight forecasts + high service;
  CZ gets minimal investment and discontinuation candidacy; AZ gets
  expediting capability instead of mountains of safety stock.

## Forecasting methods and when to use each

| Demand pattern | Primary method | Fallback | Review trigger |
|---|---|---|---|
| Stable, high-volume, no seasonality | Weighted moving average (4–8 weeks) | Single exponential smoothing | WMAPE >25% for 4 consecutive weeks |
| Trending (growth/decline) | Holt's double exponential smoothing | Linear regression on recent 26 weeks | Tracking signal beyond ±4 |
| Seasonal, repeating | Holt-Winters (multiplicative if seasonal amplitude grows, additive if stable) | STL decomposition + SES on residual | Season-over-season correlation <0.7 |
| Intermittent/lumpy (>30% zero periods) | Croston's method or SBA (Syntetos-Boylan) | Bootstrap on demand intervals | Mean inter-demand interval shifts >30% |
| Promotion-driven | Causal regression (baseline + promo lift layer) | Analogous-item lift + baseline | Post-promo actuals deviate >40% |
| New product (0–12 weeks history) | Analogous-item profile + lifecycle curve | Category average decaying toward actual | Own-data WMAPE beats analog-based WMAPE |
| Event-driven (weather, local events) | Regression with external regressors | Manual override, documented rationale | Regressor correlation <0.6 or event error >30% |

Method notes: exponential smoothing weights recent data (alpha); Holt adds
trend (beta); Holt-Winters adds seasonality (gamma) needing ≥2 full
seasons to initialise honestly. Croston forecasts demand size and
inter-demand interval separately — applying moving averages to
intermittent SKUs produces a permanent small forecast that never stocks
enough for actual demand spikes. Causal models need clean promo/price/
display history; garbage flags in, confident garbage out.

Clean the history before fitting: stockout periods censor demand (sales
≠ demand), one-off bulk orders and returns distort, price changes shift
baseline. Uncleaned history teaches the model your past mistakes.

## Forecast accuracy metrics

- **MAPE**: mean absolute percentage error. Standard but breaks on
  low-volume items (near-zero actuals inflate percentages). Use only for
  items averaging 50+ units/week.
- **WMAPE**: sum |error| ÷ sum actuals. Low-volume items cannot dominate;
  reflects dollars — the metric finance cares about. Target <25%, red
  flag >35% (category-dependent; intermittent assortments run higher).
- **Bias**: average signed error %. Positive = systematically high
  (overstock risk), negative = systematically low (stockout risk).
  Healthy within ±5%; beyond ±10% for 4+ weeks = structural problem
  (model, overrides, or censored history), trigger model review.
- **Tracking signal**: cumulative error ÷ MAD. Beyond ±4 the model has
  drifted; re-parameterise or switch methods.
- Measure at the lag that matters (forecast made one lead-time before
  the period), by segment, and separate statistical forecast from planner
  overrides — override value-add (FVA) tells you whether humans help.

## Planner overrides

Overrides are legitimate for known future events the model cannot see
(listings, delistings, competitor exit, weather). Rules: documented
rationale, magnitude, expiry; measured for value-add; reviewed when bias
appears. Undocumented permanent overrides are how bias hides.
