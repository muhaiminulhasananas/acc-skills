#!/usr/bin/env python3
"""Own implementation: static Laravel security audit (read-only).

Flags: debug on, missing APP_KEY, $guarded = [], $request->all() mass
assignment, raw DB queries with interpolation, {!! !!} unescaped Blade,
CSRF exclusions, permissive CORS, insecure session cookie settings,
.env committed beside .gitignore gaps. Findings are leads, not proof.
"""
import argparse, json, re, sys
from pathlib import Path

CHECKS = [
    ("critical", r"APP_DEBUG\s*=\s*true", ".env", "APP_DEBUG=true leaks stack traces and config"),
    ("critical", r"\$guarded\s*=\s*\[\s*\]", "*.php", "$guarded = [] allows mass assignment of every column"),
    ("high", r"->fill\(\s*\$request->all\(\)|::create\(\s*\$request->all\(\)|->update\(\s*\$request->all\(\)",
     "*.php", "mass assignment from $request->all(); use validated() with $fillable"),
    ("high", r"DB::(select|statement|raw)\([^)]*\$", "*.php", "raw query with variable interpolation; use bindings"),
    ("high", r"\{!!", "*.blade.php", "unescaped Blade output {!! !!}; confirm the value is sanitised HTML"),
    ("medium", r"'allowed_origins'\s*=>\s*\[\s*'\*'\s*\]", "cors.php", "CORS allows every origin"),
    ("medium", r"SESSION_SECURE_COOKIE\s*=\s*false", ".env", "session cookie not marked Secure"),
    ("medium", r"SESSION_ENCRYPT\s*=\s*false", ".env", "session payload not encrypted"),
    ("high", r"md5\(|sha1\(", "*.php", "weak hash present; passwords need bcrypt/argon2 via Hash::make"),
    ("medium", r"->withoutMiddleware\(.*VerifyCsrfToken|except\s*=\s*\[[^\]]*'\*'", "*.php",
     "CSRF protection excluded; confirm the route is stateless and token-authenticated"),
]

def audit(root: Path) -> list[dict]:
    findings = []
    env = root / ".env"
    if env.exists():
        text = env.read_text(errors="ignore")
        if not re.search(r"^APP_KEY=base64:.+", text, re.M):
            findings.append({"severity": "critical", "file": ".env", "line": 0,
                             "message": "APP_KEY missing or empty; run php artisan key:generate"})
        gitignore = root / ".gitignore"
        if gitignore.exists() and ".env" not in gitignore.read_text(errors="ignore"):
            findings.append({"severity": "critical", "file": ".gitignore", "line": 0,
                             "message": ".env is not gitignored"})
    for severity, pattern, glob, message in CHECKS:
        targets = [root / ".env"] if glob == ".env" else list(root.rglob(glob))
        for f in targets:
            if not f.is_file() or "vendor" in f.parts:
                continue
            for i, line in enumerate(f.read_text(errors="ignore").splitlines(), 1):
                if re.search(pattern, line):
                    findings.append({"severity": severity,
                                     "file": str(f.relative_to(root)) if f.is_relative_to(root) else str(f),
                                     "line": i, "message": message})
    order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    return sorted(findings, key=lambda x: (order[x["severity"]], x["file"], x["line"]))

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("root", nargs="?", default=".")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    findings = audit(Path(args.root))
    if args.json:
        print(json.dumps(findings, indent=2))
    else:
        for f in findings:
            print(f"{f['severity'].upper():8} {f['file']}:{f['line']} {f['message']}")
        print(f"{len(findings)} findings")
    return 1 if any(f["severity"] in ("critical", "high") for f in findings) else 0

if __name__ == "__main__":
    raise SystemExit(main())
