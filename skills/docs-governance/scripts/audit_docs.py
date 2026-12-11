#!/usr/bin/env python3
"""Read-only documentation audit: local links, ADR index, orphans.

Usage: audit_docs.py [repo_root]
Exit 0 = clean, 1 = findings. Never modifies files, never fetches URLs.
"""
import os
import re
import sys

LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
EXTERNAL = re.compile(r"^([a-z][a-z0-9+.-]*:|//|#)", re.IGNORECASE)


def md_files(root):
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in {".git", "node_modules"}]
        for f in files:
            if f.endswith(".md"):
                yield os.path.join(dirpath, f)


def main():
    root = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
    files = list(md_files(root))
    linked = set()
    findings = []
    for path in files:
        text = open(path, encoding="utf-8", errors="ignore").read()
        for target in LINK.findall(text):
            target = target.strip().split("#")[0].split(" ")[0]
            if not target or EXTERNAL.match(target):
                continue
            resolved = os.path.normpath(os.path.join(os.path.dirname(path), target))
            linked.add(resolved)
            if not os.path.exists(resolved):
                findings.append(f"broken link: {os.path.relpath(path, root)} -> {target}")
    # ADR index coverage
    for path in files:
        if os.path.basename(os.path.dirname(path)) == "adr" and os.path.basename(path) == "README.md":
            index_text = open(path, encoding="utf-8", errors="ignore").read()
            for sibling in os.listdir(os.path.dirname(path)):
                if sibling.endswith(".md") and sibling != "README.md" and sibling not in index_text:
                    findings.append(f"ADR not in index: {sibling}")
    for path in files:
        if os.path.abspath(path) not in linked and os.path.basename(path) not in {"README.md", "AGENTS.md", "CLAUDE.md", "SKILL.md"}:
            findings.append(f"possible orphan: {os.path.relpath(path, root)}")
    for f in sorted(findings):
        print(f)
    print(f"checked {len(files)} markdown files, {len(findings)} finding(s)")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
