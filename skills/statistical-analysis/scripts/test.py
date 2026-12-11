#!/usr/bin/env python3
"""Deterministic hypothesis-test runner for the statistical-analysis skill.

Stdlib only: no pandas, no SciPy, no network. Reads a CSV/TSV file and a
JSON test spec (written by the Frame phase), runs the planned tests, and
writes a JSON results file. It never modifies the source file and never
writes outside the --out path.

Usage:
    python3 test.py --file data.csv --delimiter , --encoding utf-8-sig \
        --spec test-spec.json --out tests.json

test-spec.json format:
    {
      "alpha": 0.05,
      "tests": [
        {"id": "fee-quick-vs-express", "test": "welch_t",
         "metric": "delivery_fee_tk", "group_col": "tier",
         "group_a": "quick", "group_b": "express"},
        {"id": "done-rate", "test": "proportions",
         "outcome": "delivered", "group_col": "tier",
         "group_a": "quick", "group_b": "express"},
        {"id": "before-after", "test": "paired_t",
         "before": "fee_before", "after": "fee_after"},
        {"id": "area-fees", "test": "anova",
         "metric": "order_value_tk", "group_col": "area"},
        {"id": "tier-vs-area", "test": "chi_square",
         "col_a": "tier", "col_b": "area"},
        {"id": "fee-vs-value", "test": "pearson",
         "col_a": "delivery_fee_tk", "col_b": "order_value_tk"},
        {"id": "fee-skewed", "test": "mann_whitney",
         "metric": "delivery_fee_tk", "group_col": "tier",
         "group_a": "quick", "group_b": "express"}
      ],
      "segments": [{"col": "area", "values": ["Dhanmondi", "Gulshan"]}]
    }

Minimum-n gates (from the skill): a test runs only when each group has
>= 10 observations; a verdict is "supported" only at >= 30 per group
(10-29 runs flagged "underpowered"). Proportions need >= 30 per group AND
>= 5 successes and >= 5 failures per group. Chi-square needs all expected
cells >= 5. Pearson needs >= 30 paired rows. Below a gate the entry records
"verdict": "too_few_rows" and no p-value is computed.

Output tests.json: {"alpha": ..., "tests": [...], "segments": [...]} where
each test entry has id, test, statistic, df (when defined), p (exact, or
null), effect {name, value, ci95: [lo, hi]}, n_per_group, verdict, and
notes. Segment entries repeat the planned group test inside each segment.
"""

import argparse
import csv
import json
import math
import sys
from collections import Counter

NUM_RE = __import__("re").compile(r"^[+-]?[\d,]*\.?\d+$")
CURRENCY_PREFIX = ("tk", "৳", "$", "£", "€")

Z_975 = 1.959963984540054  # 97.5% normal quantile, for 95% CIs


# --------------------------------------------------------------------------
# Distribution helpers (pure stdlib)
# --------------------------------------------------------------------------

def betacf(a, b, x):
    """Continued fraction for the incomplete beta function (Numerical Recipes)."""
    max_iter, eps, fpmin = 200, 3e-14, 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, max_iter + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (a + b + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def betainc_reg(a, b, x):
    """Regularized incomplete beta I_x(a, b)."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    bt = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
                  + a * math.log(x) + b * math.log(1.0 - x))
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * betacf(a, b, x) / a
    return 1.0 - bt * betacf(b, a, 1.0 - x) / b


def gammainc_reg(a, x):
    """Regularized lower incomplete gamma P(a, x)."""
    if x <= 0.0:
        return 0.0
    if x < a + 1.0:
        # Series representation.
        ap = a
        total = 1.0 / a
        term = total
        for _ in range(1000):
            ap += 1.0
            term *= x / ap
            total += term
            if abs(term) < abs(total) * 1e-14:
                break
        return total * math.exp(-x + a * math.log(x) - math.lgamma(a))
    # Continued fraction for Q(a, x); P = 1 - Q.
    b = x + 1.0 - a
    c = 1.0 / 1e-300
    d = 1.0 / b
    h = d
    for i in range(1, 1000):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < 1e-300:
            d = 1e-300
        c = b + an / c
        if abs(c) < 1e-300:
            c = 1e-300
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-14:
            break
    q = math.exp(-x + a * math.log(x) - math.lgamma(a)) * h
    return 1.0 - q


def norm_cdf(z):
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def norm_sf(z):
    """Upper-tail P(Z > z) via erfc: keeps precision for large |z| where
    1 - norm_cdf underflows to 0.0."""
    return 0.5 * math.erfc(z / math.sqrt(2.0))


def t_sf(t, df):
    """Two-sided p-value for Student's t."""
    if df <= 0:
        return None
    x = df / (df + t * t)
    return betainc_reg(df / 2.0, 0.5, x)


def f_sf(f, d1, d2):
    """Upper-tail p-value for the F distribution."""
    if f <= 0:
        return 1.0
    x = d2 / (d2 + d1 * f)
    return betainc_reg(d2 / 2.0, d1 / 2.0, x)


def chi2_sf(chi2, df):
    """Upper-tail p-value for chi-square."""
    if chi2 <= 0:
        return 1.0
    return 1.0 - gammainc_reg(df / 2.0, chi2 / 2.0)


# --------------------------------------------------------------------------
# Data helpers
# --------------------------------------------------------------------------

def clean_number(raw):
    if raw is None:
        return None
    s = raw.strip().lower()
    for p in CURRENCY_PREFIX:
        s = s.replace(p, "")
    s = s.replace(",", "").strip()
    if not NUM_RE.match(s):
        return None
    try:
        return float(s)
    except ValueError:
        return None


def mean(xs):
    return sum(xs) / len(xs)


def stdev(xs):
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1)) if len(xs) > 1 else 0.0


def pooled_sd(xs, ys):
    nx, ny = len(xs), len(ys)
    vx = sum((x - mean(xs)) ** 2 for x in xs)
    vy = sum((y - mean(ys)) ** 2 for y in ys)
    return math.sqrt((vx + vy) / (nx + ny - 2)) if nx + ny > 2 else 0.0


def cohens_d(xs, ys):
    sd = pooled_sd(xs, ys)
    if sd == 0:
        return 0.0
    return (mean(xs) - mean(ys)) / sd


def too_few(entry, reason):
    entry["verdict"] = "too_few_rows"
    entry["p"] = None
    entry["statistic"] = None
    entry["effect"] = None
    entry["notes"] = [reason]
    return entry


# --------------------------------------------------------------------------
# Tests
# --------------------------------------------------------------------------

def run_welch(spec, rows, header):
    e = {"id": spec["id"], "test": "welch_t"}
    a = [clean_number(r[header[spec["metric"]]]) for r in rows
         if r[header[spec["group_col"]]].strip() == spec["group_a"]]
    b = [clean_number(r[header[spec["metric"]]]) for r in rows
         if r[header[spec["group_col"]]].strip() == spec["group_b"]]
    a = [x for x in a if x is not None]
    b = [x for x in b if x is not None]
    e["n_per_group"] = {spec["group_a"]: len(a), spec["group_b"]: len(b)}
    if len(a) < 10 or len(b) < 10:
        return too_few(e, "need >= 10 observations per group to run a t-test")
    ma, mb = mean(a), mean(b)
    va, vb = stdev(a) ** 2, stdev(b) ** 2
    se = math.sqrt(va / len(a) + vb / len(b))
    if se == 0:
        return too_few(e, "zero variance in both groups; no test possible")
    t = (ma - mb) / se
    num = (va / len(a) + vb / len(b)) ** 2
    den = (va / len(a)) ** 2 / (len(a) - 1) + (vb / len(b)) ** 2 / (len(b) - 1)
    df = num / den if den else 0
    e["statistic"] = round(t, 4)
    e["df"] = round(df, 2)
    e["p"] = float(f"{t_sf(t, df):.6g}")
    # 95% CI for the mean difference (Welch df, normal approx on the t scale
    # via the same beta machinery is overkill; use the t critical value from
    # a normal approx only when df >= 30, else a conservative widening).
    tcrit = 1.96 if df >= 30 else 2.0 + (30.0 - df) * 0.01
    diff = ma - mb
    e["effect"] = {"name": "mean_difference", "value": round(diff, 4),
                   "ci95": [round(diff - tcrit * se, 4), round(diff + tcrit * se, 4)],
                   "cohens_d": round(cohens_d(a, b), 4)}
    e["verdict"] = ("underpowered" if len(a) < 30 or len(b) < 30
                    else ("reject H0" if e["p"] < 0.05 else "fail to reject H0"))
    e["notes"] = []
    if e["verdict"] == "underpowered":
        e["notes"].append("n < 30 per group: result is exploratory, not a supported verdict")
    return e


def run_paired_t(spec, rows, header):
    e = {"id": spec["id"], "test": "paired_t"}
    pairs = []
    for r in rows:
        x = clean_number(r[header[spec["before"]]])
        y = clean_number(r[header[spec["after"]]])
        if x is not None and y is not None:
            pairs.append(y - x)
    e["n_per_group"] = {"pairs": len(pairs)}
    if len(pairs) < 10:
        return too_few(e, "need >= 10 paired observations to run a paired t-test")
    m = mean(pairs)
    sd = stdev(pairs)
    se = sd / math.sqrt(len(pairs)) if sd > 0 else 0.0
    if se == 0:
        return too_few(e, "zero variance in paired differences; no test possible")
    t = m / se
    df = len(pairs) - 1
    e["statistic"] = round(t, 4)
    e["df"] = df
    e["p"] = float(f"{t_sf(t, df):.6g}")
    tcrit = 1.96 if df >= 30 else 2.0 + (30.0 - df) * 0.01
    e["effect"] = {"name": "mean_paired_difference", "value": round(m, 4),
                   "ci95": [round(m - tcrit * se, 4), round(m + tcrit * se, 4)],
                   "cohens_d": round(m / sd, 4) if sd else 0.0}
    e["verdict"] = ("underpowered" if len(pairs) < 30
                    else ("reject H0" if e["p"] < 0.05 else "fail to reject H0"))
    e["notes"] = []
    if e["verdict"] == "underpowered":
        e["notes"].append("n < 30 pairs: result is exploratory, not a supported verdict")
    return e


def run_proportions(spec, rows, header):
    e = {"id": spec["id"], "test": "proportions_z"}
    def group_stats(g):
        vals = [r[header[spec["outcome"]]].strip()
                for r in rows if r[header[spec["group_col"]]].strip() == g]
        succ = sum(1 for v in vals if v in ("1", "true", "True", "yes", "Yes", "delivered"))
        return len(vals), succ
    na, sa = group_stats(spec["group_a"])
    nb, sb = group_stats(spec["group_b"])
    e["n_per_group"] = {spec["group_a"]: na, spec["group_b"]: nb}
    if na < 30 or nb < 30:
        return too_few(e, "need >= 30 observations per group for a proportions test")
    if min(sa, na - sa, sb, nb - sb) < 5:
        return too_few(e, "need >= 5 successes and >= 5 failures per group")
    pa, pb = sa / na, sb / nb
    p_pool = (sa + sb) / (na + nb)
    se = math.sqrt(p_pool * (1 - p_pool) * (1.0 / na + 1.0 / nb))
    if se == 0:
        return too_few(e, "zero variance in proportions; no test possible")
    z = (pa - pb) / se
    e["statistic"] = round(z, 4)
    e["df"] = None
    e["p"] = float(f"{2 * norm_sf(abs(z)):.6g}")
    se_diff = math.sqrt(pa * (1 - pa) / na + pb * (1 - pb) / nb)
    diff = pa - pb
    e["effect"] = {"name": "difference_in_proportions", "value": round(diff, 4),
                   "ci95": [round(diff - Z_975 * se_diff, 4),
                            round(diff + Z_975 * se_diff, 4)]}
    e["verdict"] = "reject H0" if e["p"] < 0.05 else "fail to reject H0"
    e["notes"] = []
    return e


def run_anova(spec, rows, header):
    e = {"id": spec["id"], "test": "anova"}
    groups = {}
    for r in rows:
        g = r[header[spec["group_col"]]].strip()
        x = clean_number(r[header[spec["metric"]]])
        if x is not None:
            groups.setdefault(g, []).append(x)
    e["n_per_group"] = {g: len(v) for g, v in sorted(groups.items())}
    if len(groups) < 3:
        return too_few(e, "ANOVA needs >= 3 groups; use a t-test for 2 groups")
    if any(len(v) < 10 for v in groups.values()):
        return too_few(e, "need >= 10 observations per group to run ANOVA")
    all_vals = [x for v in groups.values() for x in v]
    grand = mean(all_vals)
    ssb = sum(len(v) * (mean(v) - grand) ** 2 for v in groups.values())
    ssw = sum(sum((x - mean(v)) ** 2 for x in v) for v in groups.values())
    dfb, dfw = len(groups) - 1, len(all_vals) - len(groups)
    if dfw <= 0 or ssw == 0:
        return too_few(e, "no within-group variance; no test possible")
    f = (ssb / dfb) / (ssw / dfw)
    e["statistic"] = round(f, 4)
    e["df"] = [dfb, dfw]
    e["p"] = float(f"{f_sf(f, dfb, dfw):.6g}")
    eta2 = ssb / (ssb + ssw)
    e["effect"] = {"name": "eta_squared", "value": round(eta2, 4), "ci95": None}
    e["verdict"] = ("underpowered" if any(len(v) < 30 for v in groups.values())
                    else ("reject H0" if e["p"] < 0.05 else "fail to reject H0"))
    e["notes"] = []
    if e["verdict"] == "underpowered":
        e["notes"].append("at least one group has n < 30: result is exploratory")
    return e


def run_mann_whitney(spec, rows, header):
    e = {"id": spec["id"], "test": "mann_whitney_u"}
    a = [clean_number(r[header[spec["metric"]]]) for r in rows
         if r[header[spec["group_col"]]].strip() == spec["group_a"]]
    b = [clean_number(r[header[spec["metric"]]]) for r in rows
         if r[header[spec["group_col"]]].strip() == spec["group_b"]]
    a = [x for x in a if x is not None]
    b = [x for x in b if x is not None]
    e["n_per_group"] = {spec["group_a"]: len(a), spec["group_b"]: len(b)}
    if len(a) < 10 or len(b) < 10:
        return too_few(e, "need >= 10 observations per group to run Mann-Whitney U")
    combined = sorted([(x, 0) for x in a] + [(x, 1) for x in b])
    ranks, i = {}, 0
    rank_sum = [0.0, 0.0]
    while i < len(combined):
        j = i
        while j + 1 < len(combined) and combined[j + 1][0] == combined[i][0]:
            j += 1
        avg_rank = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            rank_sum[combined[k][1]] += avg_rank
        i = j + 1
    n1, n2 = len(a), len(b)
    u1 = rank_sum[0] - n1 * (n1 + 1) / 2.0
    u = min(u1, n1 * n2 - u1)
    mu = n1 * n2 / 2.0
    sigma = math.sqrt(n1 * n2 * (n1 + n2 + 1) / 12.0)
    z = (u - mu) / sigma if sigma else 0.0
    e["statistic"] = round(u, 4)
    e["df"] = None
    e["p"] = float(f"{2 * norm_sf(abs(z)):.6g}")
    e["effect"] = {"name": "rank_biserial_r",
                   "value": round(1 - 2 * u / (n1 * n2), 4) if n1 * n2 else 0.0,
                   "ci95": None}
    e["verdict"] = ("underpowered" if n1 < 30 or n2 < 30
                    else ("reject H0" if e["p"] < 0.05 else "fail to reject H0"))
    e["notes"] = ["normal approximation used for the U distribution"]
    if e["verdict"] == "underpowered":
        e["notes"].append("n < 30 per group: result is exploratory, not a supported verdict")
    return e


def run_chi_square(spec, rows, header):
    e = {"id": spec["id"], "test": "chi_square"}
    table = Counter()
    for r in rows:
        table[(r[header[spec["col_a"]]].strip(),
               r[header[spec["col_b"]]].strip())] += 1
    ra = sorted({k[0] for k in table})
    cb = sorted({k[1] for k in table})
    n = sum(table.values())
    e["n_per_group"] = {"rows": n}
    if len(ra) < 2 or len(cb) < 2:
        return too_few(e, "chi-square needs >= 2 values in each column")
    row_tot = {a: sum(table[(a, b)] for b in cb) for a in ra}
    col_tot = {b: sum(table[(a, b)] for a in ra) for b in cb}
    expected = {(a, b): row_tot[a] * col_tot[b] / n for a in ra for b in cb}
    if any(v < 5 for v in expected.values()):
        return too_few(e, "need all expected cells >= 5 for chi-square")
    chi2 = sum((table[(a, b)] - expected[(a, b)]) ** 2 / expected[(a, b)]
               for a in ra for b in cb)
    df = (len(ra) - 1) * (len(cb) - 1)
    e["statistic"] = round(chi2, 4)
    e["df"] = df
    e["p"] = float(f"{chi2_sf(chi2, df):.6g}")
    v = math.sqrt(chi2 / (n * (min(len(ra), len(cb)) - 1))) if n else 0.0
    e["effect"] = {"name": "cramers_v", "value": round(v, 4), "ci95": None}
    e["verdict"] = "reject H0" if e["p"] < 0.05 else "fail to reject H0"
    e["notes"] = []
    return e


def run_pearson(spec, rows, header):
    e = {"id": spec["id"], "test": "pearson"}
    pairs = []
    for r in rows:
        x = clean_number(r[header[spec["col_a"]]])
        y = clean_number(r[header[spec["col_b"]]])
        if x is not None and y is not None:
            pairs.append((x, y))
    e["n_per_group"] = {"pairs": len(pairs)}
    if len(pairs) < 30:
        return too_few(e, "need >= 30 paired rows for a correlation")
    xs = [p[0] for p in pairs]
    ys = [p[1] for p in pairs]
    mx, my = mean(xs), mean(ys)
    num = sum((x - mx) * (y - my) for x, y in pairs)
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    if den == 0:
        return too_few(e, "zero variance in one column; no correlation possible")
    r = num / den
    df = len(pairs) - 2
    if abs(r) >= 1.0:
        p = 0.0
    else:
        t = r * math.sqrt(df / (1 - r * r))
        p = t_sf(t, df)
    e["statistic"] = round(r, 4)
    e["df"] = df
    e["p"] = float(f"{p:.6g}")
    zr = 0.5 * math.log((1 + r) / (1 - r)) if abs(r) < 1 else 0.0
    se_z = 1.0 / math.sqrt(len(pairs) - 3)
    lo = math.tanh(zr - Z_975 * se_z)
    hi = math.tanh(zr + Z_975 * se_z)
    strength = "weak" if abs(r) < 0.3 else ("moderate" if abs(r) <= 0.7 else "strong")
    e["effect"] = {"name": "pearson_r", "value": round(r, 4),
                   "ci95": [round(lo, 4), round(hi, 4)],
                   "strength": strength}
    e["verdict"] = "reject H0" if e["p"] < 0.05 else "fail to reject H0"
    e["notes"] = ["correlation is not causation"]
    return e


RUNNERS = {"welch_t": run_welch, "paired_t": run_paired_t,
           "proportions": run_proportions, "anova": run_anova,
           "mann_whitney": run_mann_whitney, "chi_square": run_chi_square,
           "pearson": run_pearson}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--file", required=True)
    ap.add_argument("--delimiter", default=",")
    ap.add_argument("--encoding", default="utf-8-sig")
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    with open(args.spec, encoding="utf-8") as fh:
        spec = json.load(fh)
    alpha = spec.get("alpha", 0.05)

    with open(args.file, newline="", encoding=args.encoding) as fh:
        reader = csv.reader(fh, delimiter=args.delimiter)
        rows = [r for r in reader]
    if not rows:
        print("error: file is empty", file=sys.stderr)
        return 1
    header = {h.strip(): i for i, h in enumerate(rows[0])}
    data = [r for r in rows[1:] if any(c.strip() for c in r)]
    ncols = len(rows[0])
    data = [r for r in data if len(r) == ncols]

    results = []
    for t in spec.get("tests", []):
        runner = RUNNERS.get(t.get("test"))
        if runner is None:
            results.append({"id": t.get("id"), "test": t.get("test"),
                            "verdict": "too_few_rows", "p": None,
                            "statistic": None, "effect": None,
                            "notes": ["unknown test name: %s" % t.get("test")]})
            continue
        try:
            entry = runner(t, data, header)
        except KeyError as exc:
            entry = {"id": t.get("id"), "test": t.get("test"),
                     "verdict": "too_few_rows", "p": None,
                     "statistic": None, "effect": None,
                     "notes": ["missing column in data file: %s" % exc]}
        entry["alpha"] = alpha
        results.append(entry)

    # Segment re-runs: repeat the first group-comparison test inside each segment.
    segments_out = []
    seg_spec = spec.get("segments") or []
    group_tests = [t for t in spec.get("tests", [])
                   if t.get("test") in ("welch_t", "mann_whitney", "proportions")]
    for seg in seg_spec:
        col, values = seg["col"], seg["values"]
        if col not in header:
            segments_out.append({"segment_col": col, "verdict": "too_few_rows",
                                 "notes": ["segment column not in data file"]})
            continue
        for val in values:
            sub = [r for r in data if r[header[col]].strip() == val]
            for t in group_tests:
                sub_spec = dict(t)
                sub_spec["id"] = "%s | %s=%s" % (t["id"], col, val)
                try:
                    entry = RUNNERS[t["test"]](sub_spec, sub, header)
                except KeyError as exc:
                    entry = {"id": sub_spec["id"], "test": t["test"],
                             "verdict": "too_few_rows", "p": None,
                             "statistic": None, "effect": None,
                             "notes": ["missing column: %s" % exc]}
                entry["alpha"] = alpha
                entry["segment"] = {col: val}
                segments_out.append(entry)

    out = {"alpha": alpha, "tests": results, "segments": segments_out}
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)
    print("wrote %s (%d tests, %d segment runs)"
          % (args.out, len(results), len(segments_out)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
