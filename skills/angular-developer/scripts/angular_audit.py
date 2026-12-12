#!/usr/bin/env python3
"""Own implementation: static Angular anti-pattern audit (read-only).
Flags decorator inputs/outputs where signal APIs fit, *ngIf/*ngFor
legacy control flow, effect() writing signals, ::ng-deep, untyped
forms, subscriptions without teardown, and missing track in @for."""
import argparse, json, re, sys
from pathlib import Path

CHECKS = [
    ("info", r"@Input\(\)", "*.ts", "decorator @Input; prefer signal input()/input.required()"),
    ("info", r"@Output\(\)", "*.ts", "decorator @Output; prefer output()"),
    ("medium", r"\*ngIf|\*ngFor|\*ngSwitch", "*.html", "legacy structural directive; prefer @if/@for/@switch"),
    ("medium", r"::ng-deep", "*.scss", "::ng-deep pierces encapsulation; prefer CSS custom properties"),
    ("medium", r"::ng-deep", "*.css", "::ng-deep pierces encapsulation; prefer CSS custom properties"),
    ("high", r"effect\(\s*\(\)\s*=>\s*\{[^}]*\.set\(", "*.ts",
     "effect() writing a signal; derive with computed()/linkedSignal() instead"),
    ("medium", r"\.subscribe\(", "*.ts", "manual subscribe; check teardown (takeUntilDestroyed) or async pipe/toSignal"),
    ("info", r"ChangeDetectionStrategy\.Default", "*.ts", "consider OnPush with signals for predictable rendering"),
    ("medium", r"any\b", "*.ts", "explicit any weakens template type checking"),
]

def audit(root: Path) -> list[dict]:
    findings = []
    for severity, pattern, glob, message in CHECKS:
        for f in root.rglob(glob):
            if "node_modules" in f.parts:
                continue
            for i, line in enumerate(f.read_text(errors="ignore").splitlines(), 1):
                if re.search(pattern, line):
                    findings.append({"severity": severity, "file": str(f.relative_to(root)),
                                     "line": i, "message": message})
    for f in root.rglob("*.html"):
        if "node_modules" in f.parts:
            continue
        text = f.read_text(errors="ignore")
        for m in re.finditer(r"@for\s*\(([^)]*)\)", text):
            if "track" not in m.group(1):
                line = text[:m.start()].count("\n") + 1
                findings.append({"severity": "high", "file": str(f.relative_to(root)), "line": line,
                                 "message": "@for without track; add track <stable id>"})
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
