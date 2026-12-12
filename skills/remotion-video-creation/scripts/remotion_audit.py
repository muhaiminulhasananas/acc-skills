#!/usr/bin/env python3
"""Own implementation: audit Remotion sources for non-deterministic
animation. Flags CSS transitions/animations, setTimeout/setInterval,
requestAnimationFrame, Date.now/Math.random in render code, plain
<img>/<video> instead of <Img>/<OffthreadVideo>, and interpolate()
without clamping extrapolation."""
import argparse, json, re, sys
from pathlib import Path

CHECKS = [
    ("high", r"transition\s*:", "CSS transition drives motion; derive from useCurrentFrame()"),
    ("high", r"animation\s*:", "CSS animation drives motion; derive from useCurrentFrame()"),
    ("high", r"setTimeout|setInterval", "wall-clock timer in render code; use frame arithmetic"),
    ("high", r"requestAnimationFrame", "rAF is not frame-driven; use useCurrentFrame()"),
    ("high", r"Date\.now|Math\.random", "non-deterministic value in render; seed it or pass as prop"),
    ("medium", r"<img[\s>]", "plain <img>; use <Img> so rendering waits for load"),
    ("medium", r"<video[\s>]", "plain <video>; use <OffthreadVideo> for frame-accurate rendering"),
    ("medium", r"performance\.now", "wall-clock read in render code"),
]

def audit(root: Path) -> list[dict]:
    findings = []
    for f in list(root.rglob("*.tsx")) + list(root.rglob("*.ts")):
        if "node_modules" in f.parts:
            continue
        text = f.read_text(errors="ignore")
        for severity, pattern, message in CHECKS:
            for i, line in enumerate(text.splitlines(), 1):
                if re.search(pattern, line):
                    findings.append({"severity": severity, "file": str(f.relative_to(root)),
                                     "line": i, "message": message})
        for m in re.finditer(r"interpolate\((.*?)\)", text, re.S):
            if "extrapolate" not in m.group(1):
                line = text[:m.start()].count("\n") + 1
                findings.append({"severity": "info", "file": str(f.relative_to(root)), "line": line,
                                 "message": "interpolate() without extrapolate clamp; confirm overshoot is intended"})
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
