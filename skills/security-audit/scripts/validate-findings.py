#!/usr/bin/env python3
"""Validate a security-audit findings.json against the findings contract.

Zero-dependency. Checks structure only: verdict branches, required/forbidden
fields, fingerprint pattern, trace ordering (entrypoint first, sink last,
propagation only between), severity only on confirmed, and size caps.
Format validity is not proof a finding is true — that is Phases 3 and 5.

Usage: python3 validate-findings.py <findings.json>
Exit 0 = valid, 1 = invalid (errors listed, capped at 100).
"""

import json
import re
import sys

FINGERPRINT = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/@+-]*$")
MAX_BYTES = 5 * 1024 * 1024
MAX_FINDINGS = 1000
MAX_ERRORS = 100

CONFIRMED_REQ = ["verdict", "fingerprint", "title", "description",
                 "root_cause", "intended_behavior", "trace", "evidence",
                 "conditions", "execution", "remediation", "severity",
                 "confidence"]
CONFIRMED_FORBIDDEN = ["claimed_root_cause", "blockers", "validation_plan",
                       "reason"]
NEEDS_VAL_REQ = ["verdict", "fingerprint", "title", "description",
                 "claimed_root_cause", "trace", "evidence", "blockers",
                 "validation_plan"]
NEEDS_VAL_FORBIDDEN = ["severity", "execution", "remediation", "reason",
                       "root_cause"]
REJECTED_REQ = ["verdict", "fingerprint", "title", "description",
                "claimed_root_cause", "trace", "evidence", "reason"]
REJECTED_FORBIDDEN = ["severity", "execution", "remediation", "blockers",
                      "validation_plan", "root_cause"]
SEVERITIES = {"critical", "high", "medium", "low", "informational"}
CONFIDENCES = {"high", "medium", "low"}
TRACE_KINDS = {"entrypoint", "propagation", "sink"}


def check_trace(trace, errors, where):
    if not isinstance(trace, list) or not trace:
        errors.append(f"{where}: trace must be a non-empty array")
        return
    kinds = []
    for i, step in enumerate(trace):
        if not isinstance(step, dict):
            errors.append(f"{where}: trace[{i}] must be an object")
            continue
        for field in ("kind", "file", "line", "scope", "description"):
            if field not in step:
                errors.append(f"{where}: trace[{i}] missing '{field}'")
        kind = step.get("kind")
        if kind not in TRACE_KINDS:
            errors.append(f"{where}: trace[{i}] bad kind {kind!r}")
        else:
            kinds.append(kind)
        line = step.get("line")
        if not isinstance(line, int) or isinstance(line, bool) or line < 1:
            errors.append(f"{where}: trace[{i}] line must be an integer >= 1")
        for field in ("file", "scope", "description"):
            value = step.get(field)
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{where}: trace[{i}] '{field}' must be a non-empty string")
    if kinds:
        if kinds[0] not in ("entrypoint", "sink"):
            errors.append(f"{where}: trace must start with entrypoint or sink")
        if kinds[-1] not in ("sink", "entrypoint"):
            errors.append(f"{where}: trace must end with sink (or be a single entrypoint/sink)")
        if "propagation" in kinds:
            if kinds[0] != "entrypoint" or kinds[-1] != "sink":
                errors.append(f"{where}: propagation steps need entrypoint first and sink last")


def check_record(record, errors, index):
    where = f"findings[{index}]"
    if not isinstance(record, dict):
        errors.append(f"{where}: record must be an object")
        return
    verdict = record.get("verdict")
    if verdict == "confirmed":
        required, forbidden = CONFIRMED_REQ, CONFIRMED_FORBIDDEN
    elif verdict == "needs_validation":
        required, forbidden = NEEDS_VAL_REQ, NEEDS_VAL_FORBIDDEN
    elif verdict == "rejected":
        required, forbidden = REJECTED_REQ, REJECTED_FORBIDDEN
    else:
        errors.append(f"{where}: verdict must be confirmed|needs_validation|rejected, got {verdict!r}")
        return
    for field in required:
        if field not in record:
            errors.append(f"{where}: missing required field '{field}'")
    for field in forbidden:
        if field in record:
            errors.append(f"{where}: forbidden field for {verdict}: '{field}'")
    fp = record.get("fingerprint")
    if not isinstance(fp, str) or not FINGERPRINT.match(fp):
        errors.append(f"{where}: bad fingerprint {fp!r}")
    for field in ("title", "description"):
        value = record.get(field)
        if value is not None and (not isinstance(value, str) or not value.strip()):
            errors.append(f"{where}: '{field}' must be a non-empty string")
    if "trace" in record:
        check_trace(record["trace"], errors, where)
    for field in ("evidence", "conditions", "blockers"):
        if field in record:
            value = record[field]
            if not isinstance(value, list) or not value or not all(
                    isinstance(x, str) and x.strip() for x in value):
                errors.append(f"{where}: '{field}' must be a non-empty array of non-empty strings")
    if verdict == "confirmed":
        if record.get("severity") not in SEVERITIES:
            errors.append(f"{where}: bad severity {record.get('severity')!r}")
        if record.get("confidence") not in CONFIDENCES:
            errors.append(f"{where}: bad confidence {record.get('confidence')!r}")
        for field in ("execution", "remediation", "root_cause", "intended_behavior"):
            value = record.get(field)
            if value is not None and (not isinstance(value, str) or not value.strip()):
                errors.append(f"{where}: '{field}' must be a non-empty string")
    if verdict == "needs_validation":
        plan = record.get("validation_plan")
        if not isinstance(plan, dict):
            errors.append(f"{where}: validation_plan must be an object")
        else:
            local = plan.get("local") or []
            deployment = plan.get("deployment") or []
            if not local and not deployment:
                errors.append(f"{where}: validation_plan needs at least one local or deployment step")
            for key in ("local", "deployment"):
                steps = plan.get(key)
                if steps is not None and (not isinstance(steps, list) or not all(
                        isinstance(x, str) and x.strip() for x in steps)):
                    errors.append(f"{where}: validation_plan.{key} must be an array of non-empty strings")


def main(argv):
    if len(argv) != 2:
        print("usage: validate-findings.py <findings.json>", file=sys.stderr)
        return 2
    path = argv[1]
    try:
        raw = open(path, "rb").read()
    except OSError as exc:
        print(f"error: cannot read {path}: {exc}", file=sys.stderr)
        return 1
    errors = []
    if len(raw) > MAX_BYTES:
        errors.append(f"file exceeds {MAX_BYTES} bytes")
    try:
        data = json.loads(raw.decode("utf-8"))
    except (ValueError, UnicodeDecodeError) as exc:
        print(f"INVALID: {path}: not valid JSON: {exc}")
        return 1
    if not isinstance(data, list):
        print(f"INVALID: {path}: top level must be an array of findings")
        return 1
    if len(data) > MAX_FINDINGS:
        errors.append(f"more than {MAX_FINDINGS} findings")
    fingerprints = [r.get("fingerprint") for r in data if isinstance(r, dict)]
    if fingerprints != sorted(fingerprints):
        errors.append("findings are not sorted by fingerprint")
    if len(set(fingerprints)) != len(fingerprints):
        errors.append("duplicate fingerprints")
    for i, record in enumerate(data):
        check_record(record, errors, i)
        if len(errors) >= MAX_ERRORS:
            errors.append("... error cap reached, fix these first")
            break
    if errors:
        print(f"INVALID: {path}: {len(errors)} error(s)")
        for error in errors[:MAX_ERRORS]:
            print(f"  - {error}")
        return 1
    counts = {}
    for record in data:
        counts[record["verdict"]] = counts.get(record["verdict"], 0) + 1
    print(f"VALID: {path}: {len(data)} finding(s) {counts}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
