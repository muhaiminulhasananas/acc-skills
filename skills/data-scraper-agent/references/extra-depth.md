# Extra depth: robustness, storage choices, operations

## Selector robustness and change detection
Prefer semantic anchors: data-testid/data attributes, ARIA labels,
structured data (JSON-LD/microdata), then stable class names; avoid
positional selectors (`div:nth-child(7)`) that break on any layout tweak.
Saved-HTML fixture tests per connector assert field extraction; a weekly
canary run against the live site with volume sanity checks (items found
within expected range, required-field fill rate > threshold) detects
redesigns as alerts, not silent empty datasets. Zero items collected is
an error state to alert on, never a successful run — unless the source
legitimately empties, which the config should declare.

## Normalisation and data quality
Canonicalise URLs (strip tracking params, trailing slash, scheme/host
case) before dedupe; parse prices/dates into typed values with currency/
timezone, keeping the raw string for audit. Validate records against a
schema (required fields, types, ranges) before enrichment/storage;
quarantine invalid records with reasons in the run summary instead of
dropping silently. Dedupe keys: source id where stable, canonical URL
otherwise, content hash as fallback for URL-less items. Near-duplicate
detection (same title, different URL) is a policy choice — flag, do not
auto-merge, unless the use case proves it safe.

## Storage choice guide
| Store | Fits | Watch |
|---|---|---|
| Notion | human review boards, small volume | API rate limits, property types |
| Google Sheets | sharing, formulas, small volume | quota, concurrent-edit conflicts |
| Supabase/Postgres | querying, history, scale | schema migrations, RLS/auth |
| Local JSON/CSV in repo | tiny, git-auditable | merge conflicts, size growth |
| SQLite file | single-agent history, SQL queries | artefact persistence in CI |
History/price-tracking needs append-only records with timestamps, not
upsert-overwrite: decide at design time whether the agent tracks current
state or history — retrofitting history is impossible for past runs.

## LLM enrichment quality control
Structured output (JSON schema/response mime type) plus validation;
score calibration with labelled examples in the prompt; periodic human
audit sample comparing LLM scores to user keep/dismiss decisions;
feedback summary bounded and refreshed. Cost/latency budget per run
computed from batch count; enrichment skipped for pre-filtered-out items;
low-confidence items stored unscored rather than dropped. Model changes
are deployments: re-run a golden set of items and compare scores before
switching the fallback chain order.

## Operations: scheduling, alerting, cost
Cron in UTC with timezone conversion documented; jitter to avoid
thundering-herd on the source at round hours; concurrency guard;
timeout per run; failure notification (email/chat) with run summary;
success heartbeat so silent scheduler death is detectable (dead-man's
switch). Cost ledger: LLM calls, rendering credits, Actions minutes per
run vs budget; alert at 80% of any free-tier quota. Retention: prune raw
artefacts, keep normalised records and feedback; respect source deletion/
correction signals where the data is personal or licensed.

## Legal and ethical operating rules
Public data, robots/terms respected, no circumvention of paywalls/logins/
technical blocks, no personal-data aggregation, attribution where the
source requires it, takedown responsiveness. When in doubt, the API or
asking permission beats scraping. Document the permission basis in the
repo README so a future maintainer inherits the reasoning, not just code.

## Worked example: price tracker variant
Connector extracts product id, price, availability. Storage appends
`(product_id, price, currency, observed_at)` rows; dedupe is
product+price+day for alerting, full history retained. Alert rule:
price drop ≥10% vs 30-day median or back-in-stock transition, notified
once per transition (state machine, not every run). Enrichment LLM not
needed — deterministic rules beat LLM scoring where the criterion is
numeric. The general lesson: add the LLM layer only where judgement
(scoring, classification, summarisation) is genuinely required.
