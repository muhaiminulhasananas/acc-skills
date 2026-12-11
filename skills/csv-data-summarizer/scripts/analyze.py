#!/usr/bin/env python3
"""Deterministic facts extractor for the csv-data-summarizer skill.

Stdlib only: no pandas, no matplotlib, no network. Reads a CSV/TSV file
(delimiter and encoding supplied by the Intake phase), infers column types
from values, and writes a JSON facts file. It never modifies the source file
and never writes outside the --out path.

Usage:
    python3 analyze.py --file data.csv --delimiter , --encoding utf-8-sig \
        --out facts.json [--sample-every N]

Row numbers in the output use the intake base: row 1 = header,
row 2 = first data row.
"""

import argparse
import csv
import json
import math
import re
import statistics
import sys
from collections import Counter
from datetime import datetime

DATE_FORMATS = ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%d-%b-%Y",
                "%Y/%m/%d", "%d-%m-%Y", "%Y-%m-%d %H:%M:%S")
NUM_RE = re.compile(r"^[+-]?[\d,]*\.?\d+$")
CURRENCY_PREFIX = ("tk", "৳", "$", "£", "€")


def clean_number(raw):
    """Strip currency symbols, thousand separators and whitespace; None if not numeric."""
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


def try_date(raw):
    """Return (datetime, format) for the first matching format, else (None, None)."""
    s = raw.strip()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(s, fmt), fmt
        except ValueError:
            continue
    return None, None


def infer_type(values):
    """Classify a column from up to 1000 non-empty sampled values."""
    sample = [v for v in values if v.strip() != ""][:1000]
    if not sample:
        return "empty", {}
    nums = sum(1 for v in sample if clean_number(v) is not None)
    dates, fmt_counts = 0, Counter()
    for v in sample:
        d, fmt = try_date(v)
        if d is not None:
            dates += 1
            fmt_counts[fmt] += 1
    n = len(sample)
    if nums / n >= 0.95:
        return "numeric", {}
    if dates / n >= 0.95:
        return "date", {"date_format": fmt_counts.most_common(1)[0][0]}
    distinct = len(set(sample))
    if distinct <= 20:
        return "categorical", {}
    if nums / n >= 0.5 or dates / n >= 0.5:
        return "mixed", {"numeric_share": round(nums / n, 2),
                         "date_share": round(dates / n, 2)}
    return "text", {}


def numeric_stats(vals):
    vals = sorted(vals)
    n = len(vals)
    out = {"n": n, "min": vals[0], "max": vals[-1],
           "mean": round(statistics.fmean(vals), 4),
           "median": round(statistics.median(vals), 4)}
    if n > 1:
        out["stdev"] = round(statistics.stdev(vals), 4)
        qs = statistics.quantiles(vals, n=4, method="inclusive")
        out["q1"], out["q3"] = round(qs[0], 4), round(qs[2], 4)
    return out


def pearson(xs, ys):
    n = len(xs)
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) *
                    sum((y - my) ** 2 for y in ys))
    return round(num / den, 4) if den else None


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--file", required=True)
    ap.add_argument("--delimiter", default=",")
    ap.add_argument("--encoding", default="utf-8-sig")
    ap.add_argument("--out", required=True)
    ap.add_argument("--sample-every", type=int, default=1)
    args = ap.parse_args()

    with open(args.file, newline="", encoding=args.encoding) as fh:
        reader = csv.reader(fh, delimiter=args.delimiter)
        rows = [r for r in reader]
    if not rows:
        print("error: file is empty", file=sys.stderr)
        return 1
    header = [h.strip() for h in rows[0]]
    data = [r for r in rows[1:] if any(c.strip() for c in r)]
    if args.sample_every > 1:
        data = data[::args.sample_every]

    ncols = len(header)
    malformed = [i + 2 for i, r in enumerate(rows[1:])
                 if len(r) != ncols and any(c.strip() for c in r)]
    # Rebuild data excluding malformed rows for stats (they are reported, not used).
    usable = []
    for i, r in enumerate(rows[1:]):
        if not any(c.strip() for c in r):
            continue
        if len(r) == ncols:
            usable.append((i + 2, r))  # (row number, values)
    data_rows = len(usable)

    columns = []
    col_values = {c: [] for c in range(ncols)}
    for _, r in usable:
        for c in range(ncols):
            col_values[c].append(r[c])

    numeric_cols = {}
    for c, name in enumerate(header):
        vals = col_values[c]
        non_empty = [v for v in vals if v.strip() != ""]
        ctype, extra = infer_type(vals)
        info = {"name": name, "position": c + 1, "type": ctype,
                "non_empty": len(non_empty),
                "missing": len(vals) - len(non_empty),
                "missing_pct": round(100 * (len(vals) - len(non_empty)) / max(len(vals), 1), 2),
                "distinct": len(set(non_empty))}
        info.update(extra)
        if ctype == "numeric":
            nums = [clean_number(v) for v in non_empty]
            nums = [x for x in nums if x is not None]
            info["stats"] = numeric_stats(nums)
            numeric_cols[c] = nums
            # Outliers: |z| >= 3 or outside 1.5*IQR; top 10 by |z|.
            st = info["stats"]
            out = []
            if "stdev" in st and st["stdev"] > 0:
                for (rn, r) in usable:
                    x = clean_number(r[c])
                    if x is None:
                        continue
                    z = (x - st["mean"]) / st["stdev"]
                    iqr_bad = ("q1" in st and
                               (x < st["q1"] - 1.5 * (st["q3"] - st["q1"]) or
                                x > st["q3"] + 1.5 * (st["q3"] - st["q1"])))
                    if abs(z) >= 3 or iqr_bad:
                        out.append({"row": rn, "value": x,
                                    "z": round(z, 2),
                                    "median": st["median"],
                                    "test": "z-score" if abs(z) >= 3 else "IQR"})
                out.sort(key=lambda o: -abs(o["z"]))
                info["outliers"] = out[:10]
            if any(x < 0 for x in nums):
                info["negative_values"] = sorted(
                    {"row": rn, "value": clean_number(r[c])}
                    for rn, r in usable
                    if clean_number(r[c]) is not None and clean_number(r[c]) < 0
                )[:10]
        elif ctype == "categorical":
            counts = Counter(non_empty)
            info["top_values"] = [
                {"value": v, "count": k,
                 "share_pct": round(100 * k / max(len(non_empty), 1), 2)}
                for v, k in counts.most_common(10)]
        elif ctype == "date":
            parsed = []
            for (rn, r) in usable:
                d, _ = try_date(r[c])
                if d is not None:
                    parsed.append((rn, d))
            if parsed:
                ds = sorted(d for _, d in parsed)
                info["min"] = ds[0].isoformat()
                info["max"] = ds[-1].isoformat()
                info["span_days"] = (ds[-1] - ds[0]).days
                per_day = Counter(d.date().isoformat() for _, d in parsed)
                info["per_day"] = dict(sorted(per_day.items()))
        columns.append(info)

    # Correlations: Pearson r, only n >= 30 paired rows.
    correlations = []
    num_idx = list(numeric_cols)
    for i in range(len(num_idx)):
        for j in range(i + 1, len(num_idx)):
            a, b = num_idx[i], num_idx[j]
            pairs = [(clean_number(usable[k][1][a]), clean_number(usable[k][1][b]))
                     for k in range(len(usable))]
            pairs = [(x, y) for x, y in pairs if x is not None and y is not None]
            if len(pairs) >= 30:
                r = pearson([x for x, _ in pairs], [y for _, y in pairs])
                if r is not None:
                    correlations.append({
                        "col_a": header[a], "col_b": header[b],
                        "r": r, "n": len(pairs),
                        "strength": ("strong" if abs(r) > 0.7 else
                                     "moderate" if abs(r) >= 0.3 else "weak"),
                        "note": "correlation is not causation"})

    # Duplicate rows (identical across all columns).
    seen, dup_rows = {}, []
    for rn, r in usable:
        key = tuple(r)
        if key in seen:
            dup_rows.append({"row": rn, "first_seen_row": seen[key]})
        else:
            seen[key] = rn

    total_cells = max(data_rows * ncols, 1)
    total_missing = sum(c["missing"] for c in columns)
    facts = {
        "file": args.file, "delimiter": args.delimiter,
        "encoding": args.encoding,
        "sampled": args.sample_every > 1,
        "sample_every": args.sample_every,
        "rows": data_rows, "columns": ncols,
        "malformed_rows": malformed[:50],
        "malformed_count": len(malformed),
        "missing_total": total_missing,
        "missing_pct": round(100 * total_missing / total_cells, 2),
        "columns": columns,
        "correlations": correlations,
        "duplicate_rows": dup_rows[:20],
        "duplicate_count": len(dup_rows),
    }
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(facts, fh, indent=2, ensure_ascii=False)
    print(f"facts written to {args.out}: {data_rows} rows x {ncols} columns, "
          f"{len(malformed)} malformed, {len(dup_rows)} duplicates")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
