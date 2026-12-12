#!/usr/bin/env python3
"""Measure and slim a frozen Python distribution directory.

Dry-run by default: reports what would be removed and the size delta.
Pass --apply to delete. Classes removed: debug symbols (.pdb),
type stubs (.pyi), __pycache__, test suites, docs/examples payloads,
and .dist-info metadata beyond METADATA/entry_points. Every removal
class can be disabled; smoke-test features after each class.
"""
import argparse, json, os, shutil, sys
from pathlib import Path

RULES = [
    ("debug-symbols", lambda p: p.suffix == ".pdb"),
    ("type-stubs", lambda p: p.suffix == ".pyi"),
    ("bytecode-cache", lambda p: "__pycache__" in p.parts or p.suffix == ".pyc"),
    ("test-suites", lambda p: any(part in ("tests", "test", "testing") for part in p.parts)),
    ("docs-examples", lambda p: any(part in ("docs", "doc", "examples", "example", "samples") for part in p.parts)),
    ("dist-info-extra", lambda p: ".dist-info" in str(p) and p.name not in ("METADATA", "entry_points.txt", "top_level.txt")),
]

def dir_size(root: Path) -> int:
    return sum(f.stat().st_size for f in root.rglob("*") if f.is_file())

def scan(root: Path, disabled: set[str]) -> dict[str, list[Path]]:
    hits: dict[str, list[Path]] = {}
    for f in root.rglob("*"):
        if not f.is_file():
            continue
        rel = f.relative_to(root)
        for name, rule in RULES:
            if name not in disabled and rule(rel):
                hits.setdefault(name, []).append(f)
                break
    return hits

def duplicate_dlls(root: Path) -> dict[str, list[str]]:
    by_name: dict[str, list[Path]] = {}
    for f in root.rglob("*"):
        if f.is_file() and f.suffix.lower() in (".dll", ".so", ".dylib"):
            by_name.setdefault(f.name.lower(), []).append(f)
    return {k: [str(p.relative_to(root)) for p in v] for k, v in by_name.items() if len(v) > 1}

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("dist", help="distribution directory to slim")
    ap.add_argument("--apply", action="store_true", help="actually delete (default: dry run)")
    ap.add_argument("--disable", action="append", default=[], choices=[r[0] for r in RULES])
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    root = Path(args.dist)
    if not root.is_dir():
        print(f"not a directory: {root}", file=sys.stderr); return 2
    before = dir_size(root)
    hits = scan(root, set(args.disable))
    report = {"dist": str(root), "before_bytes": before, "classes": {}, "duplicate_native_libs": duplicate_dlls(root)}
    removable = 0
    for name, files in sorted(hits.items()):
        size = sum(f.stat().st_size for f in files)
        removable += size
        report["classes"][name] = {"files": len(files), "bytes": size}
        if args.apply:
            for f in files:
                f.unlink()
    if args.apply:
        for d in sorted(root.rglob("*"), reverse=True):
            if d.is_dir() and not any(d.iterdir()):
                d.rmdir()
    report["removable_bytes"] = removable
    report["after_bytes"] = dir_size(root) if args.apply else before - removable
    report["applied"] = args.apply
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"{root}: {before/1e6:.1f} MB -> {report['after_bytes']/1e6:.1f} MB "
              f"({'applied' if args.apply else 'dry run, use --apply'})")
        for name, c in report["classes"].items():
            print(f"  {name}: {c['files']} files, {c['bytes']/1e6:.2f} MB")
        for name, paths in report["duplicate_native_libs"].items():
            print(f"  duplicate {name}: {paths}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
