# Column Map — Claude-Ecom

Canonical column names the clean file uses, and the aliases the intake
phase accepts. Matching is case-insensitive, and underscores, spaces, and
hyphens are treated as the same separator. A column that matches no row
below is `unmapped` — kept in the clean file untouched, never dropped.

| Canonical | Aliases |
| --- | --- |
| `order_id` | orderid, order_no, order number, invoice, invoice_no, order |
| `date` | order_date, orderdate, created_at, order_time, purchase_date, transaction_date |
| `customer_id` | customer, customerid, customer_id, user_id, buyer, phone, customer_phone |
| `area` | delivery_area, area, zone, cluster, location, district, city |
| `category` | product_category, category, department, type |
| `product` | product_name, product, item, item_name, sku, product_id |
| `quantity` | qty, quantity, items, item_count, units |
| `order_value` | total, order_total, amount, revenue, order_value, price, total_amount, grand_total, subtotal |
| `product_cost` | cost, product_cost, cogs, cost_price, unit_cost |
| `delivery_fee` | delivery_charge, delivery_fee, shipping_fee, deliveryfee |
| `delivery_cost` | delivery_cost, rider_cost, courier_cost, delivery_expense, shipping_cost |
| `discount` | discount, discount_amount, coupon, voucher |
| `status` | order_status, status, state |
| `delivery_tier` | tier, delivery_tier, service_type, delivery_type (values such as quick / express) |
| `payment_method` | payment, payment_method, payment_type, cod, bkash, nagad |

## Status values

The file's own status set is recorded verbatim in `intake.json`. The
standard values the later phases understand:

- `delivered` — counts in revenue, orders, and all KPIs.
- `returned` — counts in orders and revenue, and in the return rate.
- `refunded` — counts in orders and revenue, and in the refund rate.
- `cancelled` — excluded from revenue and orders; counted in the cancelled rate only.
- `pending` — excluded from revenue and orders; reported as a count.

Any other status value is listed verbatim in `intake.json` and excluded
from revenue and orders until the user explains what it means.

## Two-tier column mapping (added 2026-11-16 re-research)

From the original's `loader.py`. Intake maps columns in two tiers and
records which tier each mapping came from in `intake.json`:

- **Tier 1 — exact alias match:** case-insensitive match against the
  aliases in the table above (underscores, spaces, and hyphens treated as
  the same separator).
- **Tier 2 — fuzzy match:** only for required columns still missing after
  Tier 1. Token similarity (Jaccard on word tokens) between the column
  name and the alias set, boosted by +0.2 when the column's value type
  matches the expected type (date-like for `date`, currency-like for
  `order_value`/`discount`/`quantity`, id-like — mostly unique values —
  for `order_id`/`customer_id`). A column maps only at similarity ≥ 0.5,
  and a column already consumed by Tier 1 is never re-mapped. A Tier 2
  mapping is flagged in `intake.json` so the user can confirm it — never
  silently trusted.

**Shopify format detection:** when the file has the columns `Name`,
`Created at`, and `Financial Status`, it is a Shopify export — map
`Name → order_id`, `Created at → date`, `Total → order_value`,
`Email → customer_id`, `Discount Amount → discount`,
`Financial Status → status`, `Shipping → delivery_cost`,
`Billing City → area`, `Lineitem name → product`,
`Lineitem quantity → quantity`, `Lineitem price → item_price` (used only
to derive `order_value` as quantity × item_price when no total column
exists), `Lineitem sku → product`. Otherwise treat it as generic.

**Deriving the order value:** when no `order_value` column exists but
`quantity` and a per-item price column do, derive
`order_value = quantity × item_price` per line and record the derivation
in `intake.json` — never silently. When neither exists, stop: the review
cannot proceed.

**Products and inventory files (optional):** a second CSV may be a
products file (required: product id, name, price, category) or an
inventory file (required: sku, quantity on hand). When supplied, the KPI
phase computes stockout rate (SKUs at zero on hand / all SKUs), overstock
(SKUs with 90+ days on hand), and total inventory value — all recorded
with the same coverage rules. The review never requires these files.
