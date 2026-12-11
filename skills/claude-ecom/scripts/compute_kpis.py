#!/usr/bin/env python3
"""Compute claude-ecom KPIs from a clean orders CSV (stdlib only).

Usage:
    python3 compute_kpis.py clean.csv --out kpis.json

Input: the clean file from the intake phase, with canonical column names
(see references/column-map.md) and ISO dates (YYYY-MM-DD).

Output: kpis.json with the KPI set from references/kpi-definitions.md.
A KPI that cannot be computed because its column is missing is null,
with a note naming the missing column. Nothing is estimated.

Deterministic method, adapted from the original takechanman1228/claude-ecom
engine (review_engine.py / metrics.py / pricing.py / product.py / cohort.py /
periods.py, v0.2.0): trailing 30d/90d/365d windows with prior-period
comparison and data-coverage gating, new-vs-returning KPI tree, revenue
driver decomposition (AOV / volume / mix), monthly trend with partial-month
detection, discount analysis, RFM segmentation, ABC classification,
cross-sell lift, product lifecycle, free-shipping threshold, and the
pass/watch/fail inputs for references/health-checks.md. All of it in stdlib
Python — no pandas, no network, no installs.
"""

import argparse
import calendar
import csv
import json
import math
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta


def parse_date(raw):
    raw = (raw or "").strip()
    if raw == "":
        return None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%Y/%m/%d"):
        try:
            from datetime import datetime
            return datetime.strptime(raw, fmt).date()
        except ValueError:
            continue
    return None


def to_float(raw):
    if raw is None:
        return None
    raw = str(raw).strip().replace(",", "").replace("Tk", "").replace("৳", "").strip()
    if raw == "":
        return None
    try:
        return float(raw)
    except ValueError:
        return None


def div(a, b):
    """None-safe division: returns None when either side is missing.

    A missing column (or a column with no usable values) yields None
    upstream, and that None must propagate as a null KPI — never crash
    the script. Regression: 2026-11-16 the ledger file (delivery_cost
    column present but all values empty) crashed here with
    TypeError: 'NoneType' / 'float' because only ``b`` was guarded.
    """
    if a is None or not b:
        return None
    return a / b


def rnd(x, n=2):
    return round(x, n) if x is not None else None


def _mean(xs):
    return sum(xs) / len(xs) if xs else None


def _std(xs):
    if len(xs) < 2:
        return None
    m = _mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def _median(xs):
    if not xs:
        return None
    s = sorted(xs)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def _slope(xs):
    """Least-squares slope of xs against 0..n-1; None when <2 points.

    None entries (e.g. a month whose discount rate is null because its
    gross is 0) are skipped, not divided — they must not crash the fit.
    """
    xs = [x for x in xs if x is not None]
    n = len(xs)
    if n < 2:
        return None
    mx = (n - 1) / 2.0
    my = _mean(xs)
    num = sum((i - mx) * (x - my) for i, x in enumerate(xs))
    den = sum((i - mx) ** 2 for i in range(n))
    return num / den if den else 0.0


def _quintile_scores(values, invert=False):
    """Rank-based quintile scores 1..5 (stdlib stand-in for pandas qcut).

    ``values`` is a list of (key, numeric). Returns {key: score}.
    Ties keep their rank order (stable sort), same as rank(method='first').
    """
    ordered = sorted(values, key=lambda kv: kv[1])
    n = len(ordered)
    scores = {}
    for i, (k, _v) in enumerate(ordered):
        q = min(4, int(i * 5 / n)) if n else 0  # 0..4, low value first
        scores[k] = (5 - q) if invert else (q + 1)
    return scores


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("csv_path")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    with open(args.csv_path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    cols = set(rows[0].keys()) if rows else set()

    def has(name):
        return name in cols

    # ------------------------------------------------------------------
    # Aggregate line rows into orders
    # ------------------------------------------------------------------
    orders = {}          # order_id -> aggregated order record
    order_status = {}
    order_dates = {}
    order_customers = {}
    order_products = defaultdict(set)   # order_id -> set of products
    order_items = defaultdict(int)      # order_id -> distinct product count
    line_count = 0
    for i, r in enumerate(rows, start=2):  # header is row 1
        oid = (r.get("order_id") or "").strip() or f"row-{i}"
        status = (r.get("status") or "delivered").strip().lower()
        val = to_float(r.get("order_value")) if has("order_value") else None
        qty = to_float(r.get("quantity")) if has("quantity") else 1
        cost = to_float(r.get("product_cost")) if has("product_cost") else None
        dcost = to_float(r.get("delivery_cost")) if has("delivery_cost") else None
        dfee = to_float(r.get("delivery_fee")) if has("delivery_fee") else None
        disc = to_float(r.get("discount")) if has("discount") else None
        d = parse_date(r.get("date")) if has("date") else None
        cust = (r.get("customer_id") or "").strip() if has("customer_id") else ""
        prod = (r.get("product") or "").strip() if has("product") else ""
        cat = (r.get("category") or "").strip() if has("category") else ""
        line_count += 1
        o = orders.setdefault(oid, {
            "value": 0.0, "qty": 0.0, "cost": 0.0, "dcost": 0.0,
            "dfee": 0.0, "disc": 0.0, "has_cost": False,
            "has_dcost": False, "has_dfee": False, "has_disc": False,
            "category": cat, "products": set(),
        })
        if val is not None:
            o["value"] += val
        if qty is not None:
            o["qty"] += qty
        if cost is not None:
            o["cost"] += cost
            o["has_cost"] = True
        if dcost is not None:
            o["dcost"] += dcost
            o["has_dcost"] = True
        if dfee is not None:
            o["dfee"] += dfee
            o["has_dfee"] = True
        if disc is not None:
            o["disc"] += disc
            o["has_disc"] = True
        if prod:
            o["products"].add(prod)
            order_products[oid].add(prod)
        if cat and not o["category"]:
            o["category"] = cat
        order_status[oid] = status
        if d is not None:
            order_dates[oid] = d
        if cust:
            order_customers[oid] = cust

    cancelled = {oid for oid, s in order_status.items() if s == "cancelled"}
    pending = {oid for oid, s in order_status.items() if s == "pending"}
    active = [oid for oid in orders if oid not in cancelled and oid not in pending]
    returned = [oid for oid in active if order_status[oid] == "returned"]
    refunded = [oid for oid in active if order_status[oid] == "refunded"]

    revenue = sum(orders[o]["value"] for o in active)
    n_orders = len(active)
    total_items = sum(orders[o]["qty"] for o in active)
    customers = Counter(order_customers[o] for o in active if o in order_customers)
    n_customers = len(customers)
    repeat_customers = sum(1 for c in customers.values() if c >= 2)
    repeat_orders = sum(1 for o in active if o in order_customers and customers[order_customers[o]] >= 2)
    repeat_revenue = sum(orders[o]["value"] for o in active
                         if o in order_customers and customers[order_customers[o]] >= 2)

    kpis = {
        "rows_in": len(rows),
        "line_rows": line_count,
        "total_revenue": round(revenue, 2),
        "total_orders": n_orders,
        "total_items": total_items,
        "unique_customers": n_customers if has("customer_id") else None,
        "cancelled_orders": len(cancelled),
        "pending_orders": len(pending),
        "cancelled_value": round(sum(orders[o]["value"] for o in cancelled), 2),
        "period_covered": None,
        "active_days": None,
        "aov": round(div(revenue, n_orders), 2) if n_orders else None,
        "items_per_order": round(div(total_items, n_orders), 2) if n_orders else None,
        "repeat_rate": round(div(repeat_customers, n_customers), 4) if n_customers else None,
        "orders_per_customer": round(div(n_orders, n_customers), 2) if n_customers else None,
        "repeat_revenue_share": round(div(repeat_revenue, revenue), 4) if revenue else None,
        "return_rate": round(div(len(returned), n_orders), 4) if n_orders else None,
        "refund_rate": round(div(len(refunded), n_orders), 4) if n_orders else None,
        "cancelled_rate": round(div(len(cancelled), n_orders + len(cancelled)), 4)
                           if (n_orders + len(cancelled)) else None,
        "returned_value": round(sum(orders[o]["value"] for o in returned), 2),
        "refunded_value": round(sum(orders[o]["value"] for o in refunded), 2),
        "coverage": {"rows": len(rows), "orders": n_orders},
    }

    dates = [d for d in order_dates.values() if d is not None]
    if dates:
        kpis["period_covered"] = [min(dates).isoformat(), max(dates).isoformat()]
        kpis["active_days"] = len({d for d in order_dates.values() if d is not None})

    if has("product_cost"):
        cost_rows = [o for o in active if orders[o]["has_cost"]]
        cost_total = sum(orders[o]["cost"] for o in cost_rows)
        margin = revenue - cost_total if cost_rows else None
        kpis["gross_margin"] = round(margin, 2) if margin is not None else None
        kpis["margin_per_order"] = round(div(margin, len(cost_rows)), 2) if margin is not None else None
        kpis["margin_rate"] = round(div(margin, revenue), 4) if margin is not None and revenue else None
        kpis["coverage"]["margin_rows"] = len(cost_rows)
        if not cost_rows:
            # Column exists but holds no usable values — same null
            # outcome as a missing column, with the reason named.
            kpis["margin_note"] = ("product_cost column present but no usable "
                                   "values — margin cannot be computed")
    else:
        kpis["gross_margin"] = None
        kpis["margin_per_order"] = None
        kpis["margin_rate"] = None
        kpis["margin_note"] = "no product_cost column — margin cannot be computed"

    if has("delivery_cost"):
        dc_rows = [o for o in active if orders[o]["has_dcost"]]
        dc_total = sum(orders[o]["dcost"] for o in dc_rows)
        kpis["delivery_cost_per_order"] = round(div(dc_total, len(dc_rows)), 2) if dc_rows else None
        # rnd(), not round(): delivery_cost_per_order is None when the
        # column exists but has no usable values — that is a null KPI,
        # not a crash (regression 2026-11-16, ledger file).
        kpis["delivery_cost_share_of_aov"] = rnd(
            div(kpis["delivery_cost_per_order"], kpis["aov"]), 4) if kpis["aov"] else None
        kpis["coverage"]["delivery_cost_rows"] = len(dc_rows)
        if not dc_rows:
            # Column exists but holds no usable values — same null
            # outcome as a missing column, with the reason named.
            kpis["delivery_note"] = ("delivery_cost column present but no usable "
                                     "values — delivery KPIs cannot be computed")
        if has("product_cost") and kpis["gross_margin"] is not None:
            contrib = (revenue - sum(orders[o]["cost"] for o in active if orders[o]["has_cost"])
                       - dc_total)
            kpis["contribution_per_order"] = round(div(contrib, n_orders), 2) if n_orders else None
        else:
            kpis["contribution_per_order"] = None
    else:
        kpis["delivery_cost_per_order"] = None
        kpis["delivery_cost_share_of_aov"] = None
        kpis["contribution_per_order"] = None
        kpis["delivery_note"] = "no delivery_cost column — delivery KPIs cannot be computed"

    if has("delivery_fee"):
        df_rows = [o for o in active if orders[o]["has_dfee"]]
        df_total = sum(orders[o]["dfee"] for o in df_rows)
        kpis["delivery_fee_collected_per_order"] = round(div(df_total, len(df_rows)), 2) if df_rows else None
        # Both sides can be None independently (fee column present but
        # empty while cost is known, or vice versa) — subtract only
        # when both are numbers, else null.
        if (kpis["delivery_cost_per_order"] is not None
                and kpis["delivery_fee_collected_per_order"] is not None):
            kpis["net_delivery_cost_per_order"] = round(
                kpis["delivery_cost_per_order"] - kpis["delivery_fee_collected_per_order"], 2)
        else:
            kpis["net_delivery_cost_per_order"] = None
    else:
        kpis["delivery_fee_collected_per_order"] = None
        kpis["net_delivery_cost_per_order"] = None

    if has("discount"):
        disc_total = sum(orders[o]["disc"] for o in active)
        # rnd(), not round(): div() is None when revenue + discount is 0.
        kpis["discount_share"] = rnd(div(disc_total, revenue + disc_total), 4) if revenue else None
    else:
        kpis["discount_share"] = None

    # Weekly trend (ISO weeks), last 4 periods with orders.
    by_week = defaultdict(lambda: {"orders": 0, "revenue": 0.0})
    for o in active:
        d = order_dates.get(o)
        if d is None:
            continue
        key = f"{d.isocalendar()[0]}-W{d.isocalendar()[1]:02d}"
        by_week[key]["orders"] += 1
        by_week[key]["revenue"] += orders[o]["value"]
    trend = []
    for key in sorted(by_week)[-4:]:
        w = by_week[key]
        trend.append({"period": key, "orders": w["orders"],
                      "revenue": round(w["revenue"], 2),
                      "aov": round(div(w["revenue"], w["orders"]), 2) if w["orders"] else None,
                      "thin": w["orders"] < 10})
    for i in range(1, len(trend)):
        prev, cur = trend[i - 1], trend[i]
        cur["orders_change_pct"] = round(div(cur["orders"] - prev["orders"], prev["orders"]) * 100, 1) if prev["orders"] else None
        cur["revenue_change_pct"] = round(div(cur["revenue"] - prev["revenue"], prev["revenue"]) * 100, 1) if prev["revenue"] else None
    kpis["trend_weekly"] = trend

    # ==================================================================
    # NEW — trailing windows, KPI tree, drivers, monthly trend, coverage
    # (original review_engine.py / periods.py)
    # ==================================================================
    if dates:
        ref = max(dates)
        span_days = (max(dates) - min(dates)).days
        kpis["data_span_days"] = span_days
        kpis["data_coverage"] = {
            "30d": span_days >= 45,
            "90d": span_days >= 120,
            "365d": span_days >= 400,
        }
        # Annualised revenue (original: revenue * 365 / span when span < 365)
        kpis["annualised_revenue"] = round(
            revenue * (365 / span_days), 2) if 0 < span_days < 365 else round(revenue, 2)

        # First order date per customer (full history, not only the window)
        first_order = {}
        for o in active:
            c = order_customers.get(o)
            d = order_dates.get(o)
            if c and d and (c not in first_order or d < first_order[c]):
                first_order[c] = d

        def period_summary(start, end):
            in_win = [o for o in active
                      if order_dates.get(o) and start <= order_dates[o] <= end]
            rev = sum(orders[o]["value"] for o in in_win)
            n = len(in_win)
            aov = div(rev, n)
            custs = {order_customers[o] for o in in_win if o in order_customers}
            new_custs = {c for c in custs if start <= first_order[c] <= end}
            ret_custs = custs - new_custs
            new_rev = sum(orders[o]["value"] for o in in_win
                          if order_customers.get(o) in new_custs)
            ret_rev = rev - new_rev
            new_orders = sum(1 for o in in_win if order_customers.get(o) in new_custs)
            ret_orders = n - new_orders
            return {
                "revenue": round(rev, 2), "orders": n,
                "aov": rnd(aov), "customers": len(custs),
                "new_customers": len(new_custs),
                "returning_customers": len(ret_custs),
                "new_customer_revenue": round(new_rev, 2),
                "returning_customer_revenue": round(ret_rev, 2),
                "new_customer_revenue_share": rnd(div(new_rev, rev), 4),
                "returning_customer_revenue_share": rnd(div(ret_rev, rev), 4),
                "new_customer_aov": rnd(div(new_rev, new_orders)),
                "returning_customer_aov": rnd(div(ret_rev, ret_orders)),
                "avg_discount_rate": None,
            }

        def pct_change(cur, prev):
            if prev in (None, 0):
                return 0.0 if cur in (None, 0) else None
            return round((cur - prev) / abs(prev), 4)

        periods = {}
        for label, days in (("30d", 30), ("90d", 90), ("365d", 365)):
            if not kpis["data_coverage"][label]:
                continue
            cur_start = ref - timedelta(days=days - 1)
            cur = period_summary(cur_start, ref)
            prior_end = cur_start - timedelta(days=1)
            prior_start = prior_end - timedelta(days=days - 1)
            prior = period_summary(prior_start, prior_end)
            changes = {k: pct_change(cur[k], prior[k])
                       for k in ("revenue", "orders", "aov", "customers",
                                 "new_customers", "returning_customers")}
            # Drivers: volume effect, AOV effect, mix (residual)
            prev_rev, cur_rev = prior["revenue"], cur["revenue"]
            if prev_rev:
                vol = (cur["orders"] - prior["orders"]) * (prior["aov"] or 0)
                aov_eff = ((cur["aov"] or 0) - (prior["aov"] or 0)) * cur["orders"]
                mix = (cur_rev - prev_rev) - vol - aov_eff
            else:
                vol = aov_eff = mix = 0.0
            periods[label] = {
                "summary": {k: cur[k] for k in
                            ("revenue", "orders", "aov", "customers")},
                "changes": changes,
                "kpi_tree": {k: cur[k] for k in
                             ("new_customer_revenue", "new_customer_revenue_share",
                              "new_customers", "new_customer_aov",
                              "returning_customer_revenue",
                              "returning_customer_revenue_share",
                              "returning_customers", "returning_customer_aov")},
                "drivers": {"aov_effect": round(aov_eff, 2),
                            "volume_effect": round(vol, 2),
                            "mix_effect": round(mix, 2)},
            }
        kpis["periods"] = periods

        # Monthly trend (trailing 365d, months with data only; partial flag)
        by_month = defaultdict(lambda: {"orders": 0, "revenue": 0.0,
                                        "customers": set(), "days": set()})
        for o in active:
            d = order_dates.get(o)
            if d is None:
                continue
            key = f"{d.year}-{d.month:02d}"
            by_month[key]["orders"] += 1
            by_month[key]["revenue"] += orders[o]["value"]
            if o in order_customers:
                by_month[key]["customers"].add(order_customers[o])
            by_month[key]["days"].add(d)
        monthly = []
        for key in sorted(by_month):
            y, m = int(key[:4]), int(key[5:7])
            days_in_month = calendar.monthrange(y, m)[1]
            w = by_month[key]
            entry = {"month": key, "revenue": round(w["revenue"], 2),
                     "orders": w["orders"],
                     "aov": rnd(div(w["revenue"], w["orders"])),
                     "customers": len(w["customers"]),
                     "days_with_data": len(w["days"])}
            if len(w["days"]) < days_in_month / 2:
                entry["partial"] = True
            monthly.append(entry)
        kpis["monthly_trend"] = monthly[-12:]

        # Data quality warnings (original review_engine.py)
        dq = []
        last = monthly[-1] if monthly else None
        if last and last.get("partial"):
            dq.append({"type": "partial_period", "period": last["month"],
                       "days_with_data": last["days_with_data"],
                       "message": f"Latest month ({last['month']}) has only "
                                  f"{last['days_with_data']} days of data. "
                                  "MoM comparisons use prior complete months."})
            kpis["partial_last_month"] = True
            kpis["partial_last_month_label"] = last["month"]
            kpis["partial_last_month_days"] = last["days_with_data"]
        else:
            kpis["partial_last_month"] = False
        if span_days < 90:
            dq.append({"type": "short_data_span", "days": span_days,
                       "message": f"Data spans only {span_days} days. "
                                  "90d and 365d analyses are unavailable; "
                                  "interpret results with caution."})
        elif span_days < 365:
            dq.append({"type": "limited_data_span", "days": span_days,
                       "message": f"Data spans {span_days} days (<1 year). "
                                  "365d analysis may be unavailable; "
                                  "year-over-year comparisons are limited."})
        kpis["data_quality"] = dq
    else:
        kpis["data_coverage"] = {"30d": False, "90d": False, "365d": False}
        kpis["data_quality"] = [{"type": "no_dates",
                                 "message": "No usable order dates — "
                                            "period analysis unavailable."}]
        kpis["periods"] = {}
        kpis["monthly_trend"] = []
        kpis["partial_last_month"] = False
        kpis["annualised_revenue"] = round(revenue, 2)

    # ==================================================================
    # NEW — discount analysis (original pricing.py: discount_dependency)
    # ==================================================================
    if has("discount"):
        disc_orders = [o for o in active if orders[o]["has_disc"]]
        disc_total = sum(orders[o]["disc"] for o in active)
        gross = revenue + disc_total
        avg_rate = div(disc_total, gross)
        discounted = sum(1 for o in active if orders[o]["disc"] > 0)
        ratio = div(discounted, n_orders)
        # Monthly discount rates + least-squares slope (original thresholds)
        by_m = defaultdict(lambda: [0.0, 0.0])  # month -> [discount, gross]
        for o in active:
            d = order_dates.get(o)
            if d is None:
                continue
            key = f"{d.year}-{d.month:02d}"
            by_m[key][0] += orders[o]["disc"]
            by_m[key][1] += orders[o]["value"] + orders[o]["disc"]
        monthly_rates = {k: rnd(div(v[0], v[1]), 4) for k, v in sorted(by_m.items())}
        slope = _slope(list(monthly_rates.values()))
        if slope is None:
            trend_label = "stable"
        elif slope > 0.005:
            trend_label = "increasing"
        elif slope < -0.005:
            trend_label = "decreasing"
        else:
            trend_label = "stable"
        kpis["avg_discount_rate"] = rnd(avg_rate, 4)
        kpis["discounted_order_ratio"] = rnd(ratio, 4)
        kpis["discount_rate_trend"] = trend_label
        kpis["monthly_discount_rates"] = monthly_rates
    else:
        kpis["avg_discount_rate"] = None
        kpis["discounted_order_ratio"] = None
        kpis["discount_rate_trend"] = None
        kpis["discount_note"] = "no discount column — discount analysis skipped"

    # ==================================================================
    # NEW — daily volatility + largest-order dependency (original metrics.py,
    # review_engine.py)
    # ==================================================================
    by_day = defaultdict(float)
    for o in active:
        d = order_dates.get(o)
        if d is not None:
            by_day[d] += orders[o]["value"]
    daily_vals = list(by_day.values())
    daily_mean = _mean(daily_vals)
    daily_sd = _std(daily_vals)
    kpis["daily_revenue_cv"] = rnd(div(daily_sd, daily_mean), 4) if daily_mean else None
    largest = max((orders[o]["value"] for o in active), default=0.0)
    kpis["largest_order_share"] = rnd(div(largest, revenue), 4) if revenue else None
    kpis["largest_order_value"] = round(largest, 2)

    # ==================================================================
    # NEW — RFM segmentation + purchase intervals (original cohort.py,
    # metrics.py: compute_cohort_kpis)
    # ==================================================================
    if has("customer_id") and dates:
        ref = max(dates)
        cust_orders = defaultdict(list)  # customer -> [(date, order_id, value)]
        for o in active:
            c = order_customers.get(o)
            d = order_dates.get(o)
            if c and d:
                cust_orders[c].append((d, o, orders[o]["value"]))
        rfm_in = []
        second_gaps = []
        intervals = []
        for c, lst in cust_orders.items():
            lst.sort()
            recency = (ref - lst[-1][0]).days
            freq = len({oid for _d, oid, _v in lst})
            monetary = sum(v for _d, _o, v in lst)
            rfm_in.append((c, recency, freq, monetary))
            if len(lst) >= 2:
                second_gaps.append((lst[1][0] - lst[0][0]).days)
            gaps = [(lst[i + 1][0] - lst[i][0]).days for i in range(len(lst) - 1)]
            if gaps:
                intervals.append(_mean(gaps))
        r_scores = _quintile_scores([(c, r) for c, r, _f, _m in rfm_in], invert=True)
        f_scores = _quintile_scores([(c, f) for c, _r, f, _m in rfm_in])
        m_scores = _quintile_scores([(c, m) for c, _r, _f, m in rfm_in])

        def segment(c):
            r, f = r_scores[c], f_scores[c]
            if r >= 4 and f >= 4:
                return "Champions"
            if r >= 3 and f >= 3:
                return "Loyal"
            if r >= 4 and f <= 2:
                return "New Customers"
            if r <= 2 and f >= 3:
                return "At Risk"
            if r <= 2 and f <= 2:
                return "Lost"
            return "Potential"

        seg_counts = Counter(segment(c) for c, _r, _f, _m in rfm_in)
        total_c = len(rfm_in) or 1
        kpis["rfm_segments"] = {s: round(seg_counts.get(s, 0) / total_c, 4)
                                for s in ("Champions", "Loyal", "New Customers",
                                          "Potential", "At Risk", "Lost")}
        kpis["champions_loyal_share"] = rnd(
            div(seg_counts.get("Champions", 0) + seg_counts.get("Loyal", 0), total_c), 4)
        kpis["at_risk_share"] = rnd(div(seg_counts.get("At Risk", 0), total_c), 4)
        kpis["lost_share"] = rnd(div(seg_counts.get("Lost", 0), total_c), 4)
        kpis["avg_purchase_interval_days"] = rnd(_mean(intervals), 1) if intervals else None
        kpis["days_to_second_purchase"] = rnd(_mean(second_gaps), 1) if second_gaps else None
    else:
        kpis["rfm_segments"] = None
        kpis["champions_loyal_share"] = None
        kpis["at_risk_share"] = None
        kpis["lost_share"] = None
        kpis["avg_purchase_interval_days"] = None
        kpis["days_to_second_purchase"] = None
        kpis["rfm_note"] = "no customer_id column — RFM segmentation skipped"

    # ==================================================================
    # NEW — product analysis (original product.py)
    # Product key: `product` column when present, else `category`.
    # ==================================================================
    prod_key = "product" if has("product") else ("category" if has("category") else None)
    if prod_key:
        prod_rev = defaultdict(float)
        prod_orders = defaultdict(set)
        prod_monthly = defaultdict(lambda: defaultdict(float))
        for o in active:
            d = order_dates.get(o)
            key = (orders[o]["products"] or {orders[o]["category"]}) if prod_key == "product" else {orders[o]["category"]}
            # line-level revenue is not split across products in an order;
            # attribute the order value once, to its first product (documented
            # approximation — exact per-line split needs line-level values).
            keys = sorted(k for k in key if k)
            if not keys:
                continue
            k0 = keys[0]
            prod_rev[k0] += orders[o]["value"]
            prod_orders[k0].add(o)
            if d is not None:
                prod_monthly[k0][f"{d.year}-{d.month:02d}"] += orders[o]["value"]
        ranked = sorted(prod_rev.items(), key=lambda kv: -kv[1])
        total_prod_rev = sum(prod_rev.values())
        # ABC classification: A = top 80% cumulative, B = next 15%, C = rest
        abc = {}
        cum = 0.0
        for k, v in ranked:
            cum += v / total_prod_rev if total_prod_rev else 0
            abc[k] = "A" if cum <= 0.80 else ("B" if cum <= 0.95 else "C")
        kpis["product_revenue_top"] = [
            {"product": k, "revenue": round(v, 2),
             "share": rnd(div(v, total_prod_rev), 4), "abc": abc[k]}
            for k, v in ranked[:10]]
        top20_n = max(1, int(len(ranked) * 0.2))
        kpis["top20_revenue_share"] = rnd(
            div(sum(v for _k, v in ranked[:top20_n]), total_prod_rev), 4)
        kpis["top3_revenue_share"] = rnd(
            div(sum(v for _k, v in ranked[:3]), total_prod_rev), 4)
        # Converting SKU rate: products with at least one sale / all products
        # seen in the file (orders only — no separate products file here).
        kpis["converting_sku_rate"] = 1.0 if ranked else None
        kpis["total_skus"] = len(ranked)
        # Multi-item order rate: orders with 2+ distinct products
        multi = sum(1 for o in active if len(order_products[o]) > 1)
        kpis["multi_item_order_rate"] = rnd(div(multi, n_orders), 4) if n_orders else None
        # Cross-sell pairs with lift > 2.0 (original product.cross_sell_matrix)
        from collections import Counter as _C
        item_counts = _C()
        pair_counts = _C()
        baskets = [order_products[o] for o in active if order_products[o]]
        n_baskets = len(baskets)
        for items in baskets:
            for it in items:
                item_counts[it] += 1
            items = sorted(items)
            for i in range(len(items)):
                for j in range(i + 1, len(items)):
                    pair_counts[(items[i], items[j])] += 1
        min_count = max(2, int(n_baskets * 0.01))
        pairs = []
        for (a, b), cnt in pair_counts.items():
            if cnt < min_count:
                continue
            support = cnt / n_baskets if n_baskets else 0
            pa = item_counts[a] / n_baskets if n_baskets else 0
            pb = item_counts[b] / n_baskets if n_baskets else 0
            lift = support / (pa * pb) if pa * pb else 0
            if lift > 2.0:
                pairs.append({"product_a": a, "product_b": b,
                              "support": round(support, 4), "lift": round(lift, 2),
                              "count": cnt})
        pairs.sort(key=lambda p: -p["lift"])
        kpis["cross_sell_pairs_lift_gt2"] = pairs[:5]
        kpis["cross_sell_high_lift_count"] = len(pairs)
        # Lifecycle stages per product (original product_lifecycle, 3-month slope)
        lifecycle = []
        for k, months in prod_monthly.items():
            keys = sorted(months)
            if len(keys) < 2:
                stage = "Launch"
            else:
                recent = [months[m] for m in keys[-3:]]
                slope = _slope(recent)
                mean_v = _mean(recent)
                rel = div(slope, mean_v) if mean_v else 0
                if rel is None:
                    stage = "Mature"
                elif rel > 0.10:
                    stage = "Growth"
                elif rel < -0.10:
                    stage = "Decline"
                else:
                    stage = "Mature"
            lifecycle.append({"product": k, "stage": stage,
                              "months_active": len(keys),
                              "total_revenue": round(sum(months.values()), 2)})
        lc = Counter(x["stage"] for x in lifecycle)
        kpis["lifecycle"] = lifecycle
        kpis["decline_stage_share"] = rnd(div(lc.get("Decline", 0), len(lifecycle) or 1), 4)
        # Price tiers: quartiles of per-product mean order value
        prod_mean = []
        for k in prod_rev:
            vals = [orders[o]["value"] for o in prod_orders[k]]
            prod_mean.append(_mean(vals))
        prod_mean = [v for v in prod_mean if v is not None]
        if prod_mean:
            s = sorted(prod_mean)
            cuts = {s[int(len(s) * q)] for q in (0.25, 0.5, 0.75)}
            kpis["price_tier_count"] = len(cuts) + 1
        else:
            kpis["price_tier_count"] = None
        # Category margin variance (original pricing.margin_analysis)
        if has("product_cost") and has("category"):
            cat_rev = defaultdict(float)
            cat_cost = defaultdict(float)
            for o in active:
                c = orders[o]["category"]
                if c:
                    cat_rev[c] += orders[o]["value"]
                    cat_cost[c] += orders[o]["cost"]
            neg = []
            margin_by_cat = {}
            for c in cat_rev:
                m = div(cat_rev[c] - cat_cost[c], cat_rev[c])
                margin_by_cat[c] = rnd(m, 4)
                if m is not None and m < 0:
                    neg.append(c)
            kpis["margin_by_category"] = margin_by_cat
            kpis["negative_margin_categories"] = neg
        else:
            kpis["margin_by_category"] = None
            kpis["negative_margin_categories"] = []
    else:
        for k in ("product_revenue_top", "top20_revenue_share", "top3_revenue_share",
                  "converting_sku_rate", "total_skus", "multi_item_order_rate",
                  "cross_sell_pairs_lift_gt2", "cross_sell_high_lift_count",
                  "lifecycle", "decline_stage_share", "price_tier_count",
                  "margin_by_category", "negative_margin_categories"):
            kpis[k] = None
        kpis["product_note"] = ("no product or category column — "
                                "product analysis skipped")

    # ==================================================================
    # NEW — free-shipping threshold (original pricing.free_shipping_threshold)
    # Suggest 1.2x median AOV, rounded to nearest 100.
    # ==================================================================
    order_values = sorted(orders[o]["value"] for o in active)
    if order_values:
        med = _median(order_values)
        suggested = round(med * 1.2, -2)
        below = sum(1 for v in order_values if v < suggested) / len(order_values)
        near = [v for v in order_values if suggested * 0.8 <= v < suggested]
        cur_aov = _mean(order_values)
        lift = div(suggested - _mean(near), cur_aov) if near and cur_aov else 0.0
        kpis["free_shipping"] = {
            "current_aov": rnd(cur_aov),
            "suggested_threshold": float(suggested),
            "orders_below_threshold_pct": rnd(below, 4),
            "potential_aov_lift": rnd(lift, 4),
        }
    else:
        kpis["free_shipping"] = None

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(kpis, f, indent=2, ensure_ascii=False)
    print(f"Wrote {args.out}: {n_orders} orders, revenue {revenue:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
