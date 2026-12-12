#!/usr/bin/env python3
"""Inventory rule files as JSON: path, file, H2 headings, line count.

Usage: inventory-rules.py [RULES_DIR]   (default ~/.claude/rules)
Env override (testing): RULES_DISTILL_DIR.
Excludes any _archived/ subtree. Missing directory: error JSON on stderr, exit 1.
Output: {rules_dir, total, rules:[{path (~/...), file, lines, headings}]}
"""
import json, os, pathlib, sys

root = pathlib.Path(os.environ.get(
    "RULES_DISTILL_DIR",
    sys.argv[1] if len(sys.argv) > 1 else pathlib.Path.home() / ".claude" / "rules"))
if not root.is_dir():
    print(json.dumps({"error": "rules directory not found", "path": str(root)}),
          file=sys.stderr)
    sys.exit(1)

home = str(pathlib.Path.home())
rules = []
for path in sorted(root.rglob("*.md")):
    if "_archived" in path.parts:
        continue
    lines = path.read_text(errors="ignore").splitlines()
    text = str(path)
    rules.append({
        "path": "~" + text[len(home):] if text.startswith(home) else text,
        "file": path.name,
        "lines": len(lines),
        "headings": [l[3:].strip() for l in lines if l.startswith("## ")],
    })
print(json.dumps({"rules_dir": str(root), "total": len(rules), "rules": rules}, indent=2))
