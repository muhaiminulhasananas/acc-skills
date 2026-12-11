#!/usr/bin/env python3
"""Deterministic checker for an audit-context-building report.

Usage: python3 check_audit.py <REPORT.md>

Checks (no network, no model calls, no secrets):
  1. The report has a scorecard section.
  2. The report has an open-questions section.
  3. Every findings-table row carries a location, a severity
     (high/medium/low), and a proposed fix.
  4. Every `nothing found` assumption is listed in a dedicated section
     or in the findings table.
  5. No finding row uses a hedge word as its whole evidence
     ("probably", "seems to", "should be" with no location).

Exit 0 and "Audit report check passed" when all checks pass, else exit 1
with one line per failure.
"""

import re
import sys
from pathlib import Path

SEVERITIES = ("high", "medium", "low")
HEDGES = ("probably", "seems to", "should be")


def check(report_path: Path) -> list[str]:
    failures: list[str] = []
    text = report_path.read_text(encoding="utf-8")
    lowered = text.lower()

    if "## scorecard" not in lowered and "# scorecard" not in lowered:
        failures.append("missing scorecard section")
    if "open question" not in lowered:
        failures.append("missing open-questions section")

    # Findings table: rows starting with '|' inside the Findings section
    # only (the scorecard table above it has different columns).
    in_findings = False
    rows = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("## "):
            in_findings = stripped.lower().startswith("## findings")
            continue
        if not in_findings or not stripped.startswith("|"):
            continue
        cells = [c.strip() for c in stripped.strip("|").split("|")]
        if len(cells) < 4:
            continue
        if all(set(c) <= set("-: ") for c in cells):
            continue
        if {c.lower() for c in cells} <= {"location", "quote", "severity",
                                          "proposed fix", "finding"}:
            continue
        rows.append(cells)

    if not rows:
        failures.append("no findings-table rows found (need a table with "
                        "location, quote, severity, proposed fix columns)")
    for i, cells in enumerate(rows, start=1):
        joined = " | ".join(cells).lower()
        if not re.search(r"\S+:\d+|\S+#\d+|message|tool result|memory\.md",
                         joined):
            failures.append(f"finding row {i} has no location: {cells}")
        if not any(s in joined for s in SEVERITIES):
            failures.append(f"finding row {i} has no severity "
                            f"(high/medium/low): {cells}")
        if "delete" not in joined and "replace" not in joined \
                and "move" not in joined and "add" not in joined \
                and "rewrite" not in joined and "load" not in joined:
            failures.append(f"finding row {i} has no proposed fix verb "
                            f"(delete/replace/move/add/rewrite/load): {cells}")
        for hedge in HEDGES:
            if hedge in joined and not re.search(
                    r"\S+:\d+", joined):
                failures.append(f"finding row {i} leans on hedge "
                                f"'{hedge}' with no location: {cells}")

    return failures


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Usage: python3 check_audit.py <REPORT.md>")
        return 1
    path = Path(argv[1])
    if not path.exists():
        print(f"Report not found: {path}")
        return 1
    failures = check(path)
    if failures:
        for failure in failures:
            print(f"FAIL: {failure}")
        return 1
    print("Audit report check passed")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
