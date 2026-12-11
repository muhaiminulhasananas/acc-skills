#!/usr/bin/env python3
"""Evaluation scoring harness (Muse `evaluation` skill).

Scores the DETERMINISTIC dimensions of an eval run and aggregates
judge scores supplied in the results file. It never invents a score:

- completeness: fraction of the case's required_keywords present in the
  output (case-insensitive substring). Labelled "keyword coverage" in the
  report -- a keyword present is "mentioned", never "verified".
- format: fraction of format checks passed. Each case may carry
  "must_not_contain" phrases; each forbidden phrase present in the
  output is a GATE failure for that case (the output claims something
  it must never claim). A gate failure makes the case FAIL outright --
  no score can rescue it. Cases with no forbidden phrases pass the gate.
- All other dimensions (factual_accuracy, citation_accuracy,
  source_quality, tool_efficiency) come from judge scores in the results
  file. A dimension with no judge score and no deterministic check is
  UNMEASURED -- never a default number.
- Coverage: the headline `overall_mean` is computed over scored
  dimensions only, so a case missing judge dimensions can still score
  1.00 from deterministic checks alone. The aggregate therefore also
  reports `fully_measured_cases`, `measured_coverage` (fraction of
  cases with no missing dimension), `overall_mean_fully_measured`
  (mean over fully measured cases only), and `coverage_gate`
  (COMPLETE only when every case is fully measured). Quote the mean
  only with its coverage -- a mean with coverage below 1.00 is not a
  quality verdict on the run.

Usage:
    python3 score.py --rubric rubric.json --cases golden-set.jsonl \\
        --results results.jsonl --out results.json

results.jsonl lines: {"case_id": ..., "output": "...",
  "judge_scores": {"factual_accuracy": {"score": 0.8, "evidence": ["..."]}}}

Exit code 0 when the aggregate was written (even when cases fail --
failure is a result, not a crash). Exit code 2 on bad input files.
"""

import argparse
import json
import sys
from collections import defaultdict

LEVELS = [(0.9, "excellent"), (0.7, "good"), (0.5, "acceptable"),
          (0.25, "poor"), (0.0, "failed")]


def level_name(score):
    for threshold, name in LEVELS:
        if score >= threshold:
            return name
    return "failed"


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_jsonl(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def deterministic_scores(case, output):
    """Machine-checkable dimensions only. Returns {dimension: {...}}."""
    text = output.lower()
    scores = {}

    required = case.get("required_keywords", [])
    if required:
        found = sum(1 for kw in required if kw.lower() in text)
        coverage = found / len(required)
        scores["completeness"] = {
            "score": round(coverage, 2),
            "level": level_name(coverage),
            "evidence": [f"keyword coverage {found}/{len(required)}"],
            "method": "deterministic: required-keyword coverage",
        }

    forbidden = case.get("must_not_contain", [])
    gate_fail = [p for p in forbidden if p.lower() in text]
    return scores, gate_fail


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rubric", required=True)
    parser.add_argument("--cases", required=True)
    parser.add_argument("--results", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)

    try:
        rubric = load_json(args.rubric)
        case_rows = load_jsonl(args.cases)
        result_rows = load_jsonl(args.results)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"score.py: cannot read input: {exc}", file=sys.stderr)
        return 2

    weights = {name: d["weight"]
               for name, d in rubric["dimensions"].items()}
    if abs(sum(weights.values()) - 1.0) > 0.001:
        print("score.py: rubric weights must sum to 1.0, got "
              f"{sum(weights.values()):.3f}", file=sys.stderr)
        return 2
    pass_overall = rubric.get("pass_overall", 0.70)
    minima = rubric.get("per_dimension_minima", {})

    cases = {}
    header = None
    for row in case_rows:
        if "id" not in row:
            header = row  # version stamp line, e.g. {"version": "v1"}
            continue
        cases[row["id"]] = row

    per_case = []
    dim_totals = defaultdict(float)
    dim_counts = defaultdict(int)
    stratum = defaultdict(lambda: {"n": 0, "passed": 0})
    failures = []
    unmeasured = []

    for row in result_rows:
        case_id = row.get("case_id")
        case = cases.get(case_id)
        if case is None:
            print(f"score.py: result for unknown case id: {case_id}",
                  file=sys.stderr)
            continue
        output = row.get("output", "")

        scores, gate_fail = deterministic_scores(case, output)
        for dim, judge in (row.get("judge_scores") or {}).items():
            if dim not in weights:
                print(f"score.py: judge score for unknown dimension "
                      f"'{dim}' on case {case_id}, ignored",
                      file=sys.stderr)
                continue
            scores[dim] = {
                "score": round(float(judge["score"]), 2),
                "level": level_name(float(judge["score"])),
                "evidence": judge.get("evidence", []),
                "method": "judge",
            }

        # Weighted overall over scored dimensions only; a missing
        # dimension is UNMEASURED, never a default.
        missing = [d for d in weights if d not in scores]
        present_weight = sum(weights[d] for d in scores if d in weights)
        if present_weight > 0:
            overall = sum(scores[d]["score"] * weights[d]
                          for d in scores if d in weights) / present_weight
        else:
            overall = 0.0
        overall = round(overall, 2)

        below_min = [d for d, s in scores.items()
                     if d in minima and s["score"] < minima[d]]
        verdict = "PASS" if (overall >= pass_overall and not below_min
                             and not missing and not gate_fail) else "FAIL"
        if missing:
            verdict = "UNMEASURED" if overall >= pass_overall else "FAIL"
            unmeasured.append({"case_id": case_id, "missing": missing})
        if gate_fail:
            verdict = "FAIL"

        per_case.append({
            "case_id": case_id,
            "complexity": case.get("complexity", "medium"),
            "gate": ("FAIL: forbidden phrase present: " + ", ".join(gate_fail)
                     if gate_fail else "PASS"),
            "overall": overall,
            "verdict": verdict,
            "below_minimum": below_min,
            "unmeasured_dimensions": missing,
            "dimension_scores": scores,
        })
        for dim, s in scores.items():
            dim_totals[dim] += s["score"]
            dim_counts[dim] += 1
        s = stratum[case.get("complexity", "medium")]
        s["n"] += 1
        if verdict == "PASS":
            s["passed"] += 1
        if verdict != "PASS":
            failures.append({"case_id": case_id, "overall": overall,
                             "verdict": verdict})

    total = len(per_case)
    passed = sum(1 for c in per_case if c["verdict"] == "PASS")
    fully_measured = sum(1 for c in per_case
                         if not c["unmeasured_dimensions"])
    measured_coverage = (round(fully_measured / total, 2)
                         if total else 0.0)
    fully_measured_overalls = [c["overall"] for c in per_case
                               if not c["unmeasured_dimensions"]]
    overall_mean_fully_measured = (
        round(sum(fully_measured_overalls) / len(fully_measured_overalls), 2)
        if fully_measured_overalls else None)
    coverage_gate = ("COMPLETE" if fully_measured == total and total > 0
                     else "INCOMPLETE")
    aggregate = {
        "rubric": rubric.get("name", "rubric"),
        "rubric_version": rubric.get("version", "v1"),
        "golden_set": (header or {}).get("set", "golden-set"),
        "golden_set_version": (header or {}).get("version", "unknown"),
        "total_cases": total,
        "passed": passed,
        "failed": total - passed,
        "pass_rate": round(passed / total, 2) if total else 0.0,
        "overall_mean": (round(sum(c["overall"] for c in per_case) / total, 2)
                         if total else 0.0),
        # Coverage: the headline mean is computed over scored dimensions
        # only, so a case missing judge dimensions can still score 1.00
        # from deterministic checks alone. Quote the mean ONLY with its
        # coverage: fully_measured_cases / total_cases. A mean with
        # coverage below 1.00 is not a quality verdict on the run.
        "fully_measured_cases": fully_measured,
        "measured_coverage": measured_coverage,
        "overall_mean_fully_measured": overall_mean_fully_measured,
        "coverage_gate": coverage_gate,
        "pass_overall": pass_overall,
        "dimension_averages": {
            d: round(dim_totals[d] / dim_counts[d], 2)
            for d in sorted(dim_counts)},
        "dimension_measured_n": {d: dim_counts[d] for d in sorted(dim_counts)},
        "per_stratum": {
            k: {"n": v["n"], "passed": v["passed"],
                "pass_rate": round(v["passed"] / v["n"], 2) if v["n"] else 0.0}
            for k, v in sorted(stratum.items())},
        "failures": failures,
        "unmeasured": unmeasured,
        "per_case": per_case,
        "note": ("completeness here is required-keyword coverage: a keyword "
                 "present is 'mentioned', never 'verified'."),
    }

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(aggregate, f, ensure_ascii=False, indent=2)

    print(f"cases: {total}  passed: {passed}  failed: {total - passed}  "
          f"pass_rate: {aggregate['pass_rate']:.0%}")
    print(f"overall_mean: {aggregate['overall_mean']:.2f} "
          f"(pass >= {pass_overall:.2f}) "
          f"measured on {fully_measured}/{total} cases "
          f"(coverage {measured_coverage:.0%})")
    if overall_mean_fully_measured is not None:
        print(f"overall_mean_fully_measured: "
              f"{overall_mean_fully_measured:.2f} "
              f"(mean over the {fully_measured} fully measured cases only)")
    else:
        print("overall_mean_fully_measured: none "
              "(no case is fully measured)")
    print(f"coverage_gate: {coverage_gate}")
    for dim, avg in aggregate["dimension_averages"].items():
        print(f"  {dim}: {avg:.2f} (n={dim_counts[dim]})")
    for name, v in aggregate["per_stratum"].items():
        print(f"  stratum {name}: {v['passed']}/{v['n']} passed")
    if failures:
        print("failures:")
        for f in failures:
            print(f"  - {f['case_id']}: {f['overall']:.2f} ({f['verdict']})")
    if unmeasured:
        print("unmeasured:")
        for u in unmeasured:
            print(f"  - {u['case_id']}: missing {', '.join(u['missing'])}")
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
