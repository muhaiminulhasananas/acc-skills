#!/usr/bin/env python3
"""Deterministic audit gate for tool-design specs.

Stdlib only: no network, no writes except the optional --out file. Reads
one tool spec JSON (see references/tool-spec-template.md), runs the audit
checklist, and prints a scored verdict. The ship gate is score >= 0.80
with zero P0 failures. It never modifies the spec file.

Usage:
    python3 tool_audit.py --spec shop_order_get.spec.json [--out audit.json]

Spec shape (all fields required unless noted):
    {
      "name": "shop_order_get",
      "description": "routing description, answers what/when/inputs/returns",
      "triggers": ["user asks about an order status"],
      "parameters": [{"name": "order_id", "type": "string",
                      "description": "...", "required": true,
                      "pattern": "ORD-######", "example": "ORD-000123"}],
      "returns": {"type": "object", "description": "...",
                  "properties": {"id": "string"}, "concise_mode": true},
      "errors": [{"code": "ORDER_NOT_FOUND", "category": "not_found",
                  "message": "...", "expected": "...", "example": "...",
                  "resolution": "...", "retryable": false}],
      "safety": {"destructive": false, "idempotent": false,
                 "dry_run_default": false}
    }

Exit code: 0 when the tool passes the ship gate, 1 when it fails,
2 when the spec cannot be read or is malformed.
"""

import argparse
import json
import re
import sys

VAGUE_TERMS = ("helps with", "can be used for", "handles stuff",
               "does things", "etc.", "and more", "various")
ENUM_FORMAT_VALUES = {"concise", "detailed"}
ERROR_CATEGORIES = {"validation", "not_found", "conflict",
                    "rate_limited", "auth", "system"}
NAME_RE = re.compile(r"^[a-z][a-z0-9_]*$")
CODE_RE = re.compile(r"^[A-Z][A-Z0-9_]*$")
CAMEL_RE = re.compile(r"[a-z][A-Z]")

# (check id, severity P0/P1/P2, weight) — weights sum to 1.00.
CHECKS = [
    ("name_verb_noun", "P1", 0.08),
    ("name_snake_case", "P1", 0.04),
    ("description_answers_four", "P0", 0.14),
    ("description_no_vague_terms", "P1", 0.06),
    ("description_length", "P2", 0.03),
    ("triggers_present", "P1", 0.05),
    ("parameters_documented", "P0", 0.10),
    ("parameter_count", "P1", 0.05),
    ("required_count", "P2", 0.03),
    ("defaults_for_optional", "P1", 0.05),
    ("enum_vocabulary", "P2", 0.03),
    ("returns_documented", "P0", 0.10),
    ("large_output_mode", "P1", 0.04),
    ("errors_complete", "P0", 0.10),
    ("error_codes_consistent", "P1", 0.04),
    ("idempotency_for_destructive", "P0", 0.06),
]
TOTAL_WEIGHT = sum(w for _, _, w in CHECKS)


def fail(check, detail):
    return {"check": check, "passed": False, "detail": detail}


def ok(check):
    return {"check": check, "passed": True, "detail": ""}


def audit(spec):
    """Run every check against *spec*; return (results, score, p0_failures)."""
    results = []
    name = spec.get("name", "")
    desc = spec.get("description", "")
    triggers = spec.get("triggers", [])
    params = spec.get("parameters", [])
    returns = spec.get("returns", {}) or {}
    errors = spec.get("errors", [])
    safety = spec.get("safety", {}) or {}

    # -- naming ------------------------------------------------------------
    # Verb-noun: at least two parts, and one part is a verb. Namespaced
    # names put the domain first (shop_order_get, stripe_refund_create),
    # so the verb need not be the first segment.
    parts = name.split("_")
    verbs = {"get", "create", "update", "delete", "list", "search",
             "send", "fetch", "run", "check", "schedule", "extract",
             "refund", "cancel", "sync"}
    if len(parts) >= 2 and any(p in verbs for p in parts):
        results.append(ok("name_verb_noun"))
    else:
        results.append(fail("name_verb_noun",
                            "name '%s' is not verb-noun (e.g. get_customer)" % name))
    if NAME_RE.match(name):
        results.append(ok("name_snake_case"))
    else:
        results.append(fail("name_snake_case",
                            "name '%s' is not lower snake_case" % name))

    # -- description -------------------------------------------------------
    desc_lower = desc.lower()
    missing = []
    if not desc.strip():
        missing.append("what")
    if not triggers:
        missing.append("when")
    if not params:
        missing.append("inputs")
    if not returns.get("description"):
        missing.append("returns")
    if not missing:
        results.append(ok("description_answers_four"))
    else:
        results.append(fail("description_answers_four",
                            "description/spec missing: %s" % ", ".join(missing)))
    vague = [t for t in VAGUE_TERMS if t in desc_lower]
    if not vague:
        results.append(ok("description_no_vague_terms"))
    else:
        results.append(fail("description_no_vague_terms",
                            "vague terms found: %s" % ", ".join(vague)))
    words = len(desc.split())
    if words <= 150:
        results.append(ok("description_length"))
    else:
        results.append(fail("description_length",
                            "routing description is %d words (aim <= 150)" % words))

    # -- triggers ----------------------------------------------------------
    if triggers and all(isinstance(t, str) and t.strip() for t in triggers):
        results.append(ok("triggers_present"))
    else:
        results.append(fail("triggers_present",
                            "triggers must be a non-empty list of strings"))

    # -- parameters --------------------------------------------------------
    undocumented = [p.get("name", "?") for p in params
                    if not p.get("type") or not p.get("description")]
    if params and not undocumented:
        results.append(ok("parameters_documented"))
    elif not params:
        results.append(fail("parameters_documented",
                            "tool has no parameters documented"))
    else:
        results.append(fail("parameters_documented",
                            "parameters missing type/description: %s"
                            % ", ".join(undocumented)))
    if len(params) <= 10:
        results.append(ok("parameter_count"))
    else:
        results.append(fail("parameter_count",
                            "%d parameters (max 10 — split the tool)" % len(params)))
    required = [p for p in params if p.get("required")]
    if len(required) <= 5:
        results.append(ok("required_count"))
    else:
        results.append(fail("required_count",
                            "%d required parameters (max 5)" % len(required)))
    # An optional parameter without a "default" key is the failure;
    # an explicit default of null is allowed only when the spec says why.
    optional_no_default = [p.get("name", "?") for p in params
                           if not p.get("required") and "default" not in p]
    if not optional_no_default:
        results.append(ok("defaults_for_optional"))
    else:
        results.append(fail("defaults_for_optional",
                            "optional parameters without a default: %s"
                            % ", ".join(optional_no_default)))
    format_params = [p for p in params if p.get("name") == "format"]
    bad_enums = [p.get("name", "?") for p in format_params
                 if p.get("enum") and set(p["enum"]) != ENUM_FORMAT_VALUES]
    mixed_case = [p.get("name", "?") for p in params
                  if p.get("name") and CAMEL_RE.search(p["name"])]
    if not bad_enums and not mixed_case:
        results.append(ok("enum_vocabulary"))
    else:
        detail = []
        if bad_enums:
            detail.append("format enum must be concise|detailed: %s"
                          % ", ".join(bad_enums))
        if mixed_case:
            detail.append("camelCase parameter names: %s" % ", ".join(mixed_case))
        results.append(fail("enum_vocabulary", "; ".join(detail)))

    # -- returns -----------------------------------------------------------
    if returns.get("description") and returns.get("properties"):
        results.append(ok("returns_documented"))
    else:
        results.append(fail("returns_documented",
                            "returns need a description and properties"))
    if returns.get("concise_mode") or returns.get("file_reference_mode"):
        results.append(ok("large_output_mode"))
    else:
        results.append(fail("large_output_mode",
                            "no concise mode or file-reference mode declared"))

    # -- errors ------------------------------------------------------------
    incomplete = [e.get("code", "?") for e in errors
                  if not all(k in e for k in
                             ("code", "category", "message", "resolution"))
                  or "retryable" not in e]
    bad_categories = [e.get("code", "?") for e in errors
                      if e.get("category") not in ERROR_CATEGORIES]
    if errors and not incomplete and not bad_categories:
        results.append(ok("errors_complete"))
    elif not errors:
        results.append(fail("errors_complete", "no errors documented"))
    else:
        detail = []
        if incomplete:
            detail.append("incomplete errors: %s" % ", ".join(incomplete))
        if bad_categories:
            detail.append("unknown categories: %s" % ", ".join(bad_categories))
        results.append(fail("errors_complete", "; ".join(detail)))
    bad_codes = [e.get("code", "?") for e in errors
                 if e.get("code") and not CODE_RE.match(e["code"])]
    desc_codes = set(re.findall(r"\b[A-Z][A-Z0-9_]{2,}\b", desc))
    spec_codes = {e.get("code") for e in errors if e.get("code")}
    unmentioned = spec_codes - desc_codes
    if not bad_codes and not unmentioned:
        results.append(ok("error_codes_consistent"))
    else:
        detail = []
        if bad_codes:
            detail.append("codes not UPPER_SNAKE: %s" % ", ".join(bad_codes))
        if unmentioned:
            detail.append("codes missing from description: %s"
                          % ", ".join(sorted(unmentioned)))
        results.append(fail("error_codes_consistent", "; ".join(detail)))

    # -- safety ------------------------------------------------------------
    destructive = bool(safety.get("destructive"))
    param_names = {p.get("name") for p in params}
    if not destructive:
        results.append(ok("idempotency_for_destructive"))
    elif "idempotency_key" in param_names and safety.get("dry_run_default"):
        results.append(ok("idempotency_for_destructive"))
    else:
        missing_bits = []
        if "idempotency_key" not in param_names:
            missing_bits.append("idempotency_key parameter")
        if not safety.get("dry_run_default"):
            missing_bits.append("dry_run_default=true")
        results.append(fail("idempotency_for_destructive",
                            "destructive tool missing: %s" % ", ".join(missing_bits)))

    weights = {c: w for c, _, w in CHECKS}
    severity = {c: s for c, s, _ in CHECKS}
    score = sum(weights[r["check"]] for r in results if r["passed"]) / TOTAL_WEIGHT
    p0 = [r["check"] for r in results
          if not r["passed"] and severity[r["check"]] == "P0"]
    return results, round(score, 2), p0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", required=True, help="path to tool spec JSON")
    parser.add_argument("--out", help="optional path to write audit JSON")
    args = parser.parse_args(argv)

    try:
        with open(args.spec, encoding="utf-8") as f:
            spec = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        print("cannot read spec %s: %s" % (args.spec, e), file=sys.stderr)
        return 2
    if not isinstance(spec, dict) or not spec.get("name"):
        print("spec must be a JSON object with a 'name' field", file=sys.stderr)
        return 2

    results, score, p0 = audit(spec)
    verdict = "PASS" if score >= 0.80 and not p0 else "FAIL"
    report = {"tool": spec.get("name"), "score": score,
              "gate": "score >= 0.80 and zero P0 failures",
              "verdict": verdict, "p0_failures": p0, "checks": results}

    for r in results:
        mark = "ok  " if r["passed"] else "FAIL"
        line = "[%s] %s" % (mark, r["check"])
        if r["detail"]:
            line += " — %s" % r["detail"]
        print(line)
    print("score: %.2f  p0 failures: %d  verdict: %s"
          % (score, len(p0), verdict))

    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
