#!/usr/bin/env python3
"""Own implementation: static audit for Kotlin Exposed code (read-only).
Flags queries outside transaction blocks (heuristic), string-built SQL,
selectAll without limit on list endpoints, missing indexes on foreign
keys (heuristic), and DAO/DSL mixing in one file."""
import argparse, json, re, sys
from pathlib import Path

def audit(root: Path) -> list[dict]:
    findings = []
    for f in root.rglob("*.kt"):
        text = f.read_text(errors="ignore")
        rel = str(f.relative_to(root))
        if re.search(r"exec\(\s*\"[^\"]*\$", text) or re.search(r"prepareStatement\([^)]*\+", text):
            findings.append({"severity": "high", "file": rel, "line": 0,
                             "message": "string-built SQL; use DSL predicates or bound parameters"})
        has_dao = bool(re.search(r":\s*(IntEntity|LongEntity|UUIDEntity)\b", text))
        has_dsl = bool(re.search(r"\.selectAll\(\)|\.insertAndGetId", text))
        if has_dao and has_dsl:
            findings.append({"severity": "info", "file": rel, "line": 0,
                             "message": "DAO entities and DSL queries in one file; pick one style per aggregate"})
        for i, line in enumerate(text.splitlines(), 1):
            if ".selectAll()" in line and "limit" not in text[max(0, text.find(line)):text.find(line) + 400]:
                findings.append({"severity": "medium", "file": rel, "line": i,
                                 "message": "selectAll() without nearby limit; page large tables"})
            if re.search(r"reference\(\s*\"[^\"]+\"", line) and "index" not in line.lower():
                findings.append({"severity": "info", "file": rel, "line": i,
                                 "message": "foreign key reference; confirm an index exists for join/delete paths"})
        if has_dsl and "transaction" not in text and "newSuspendedTransaction" not in text:
            findings.append({"severity": "medium", "file": rel, "line": 0,
                             "message": "DSL queries with no transaction block in file; verify caller wraps them"})
    return sorted(findings, key=lambda x: (x["file"], x["line"]))

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("root", nargs="?", default="src")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    findings = audit(Path(args.root))
    if args.json:
        print(json.dumps(findings, indent=2))
    else:
        for f in findings:
            print(f"{f['severity'].upper():6} {f['file']}:{f['line']} {f['message']}")
        print(f"{len(findings)} findings")
    return 1 if any(f["severity"] == "high" for f in findings) else 0

if __name__ == "__main__":
    raise SystemExit(main())
