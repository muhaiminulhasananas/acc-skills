#!/usr/bin/env python3
"""Deterministic checkpoint checker for the context-compression skill.

Reads a checkpoint file (see references/checkpoint-template.md) and verifies,
with no model calls and no network:

1. Every ``- path: <path>`` entry in the artifact index exists on disk.
2. Every ``- <identifier> -- cited in <file>`` entry in the Verbatim
   Identifiers section appears verbatim in the cited file.

Usage:
    python3 check_checkpoint.py <checkpoint-path> [--root <dir>]

Exit code 0 = all checks pass; 1 = one or more failures.
Paths in the checkpoint are resolved relative to --root (default: the
checkpoint file's own directory) or as given when absolute. ``~`` expands
to the user's home directory.

This script is intentionally small and deterministic: it replaces the
GitHub original's stubbed LLM-judge evaluator with checks that can
actually run. It reads files only; it writes nothing and deletes nothing.
"""

import re
import sys
from pathlib import Path

PATH_RE = re.compile(r"^\s*-\s*path:\s*(.+?)\s*(?:(?:--|—)\s+.*)?$")
IDENT_RE = re.compile(r"^\s*-\s*(.+?)\s+(?:--|—)\s+cited in\s+(.+?)\s*$")


def resolve(raw: str, root: Path) -> Path:
    raw = raw.strip().strip("`\"'")
    path = Path(raw).expanduser()
    if not path.is_absolute():
        path = root / path
    return path


def check(checkpoint: Path, root: Path) -> dict:
    text = checkpoint.read_text(encoding="utf-8")
    in_identifiers = False
    paths_checked, paths_missing = [], []
    idents_checked, idents_missing, idents_unreadable = [], [], []

    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("### Verbatim Identifiers"):
            in_identifiers = True
            continue
        if stripped.startswith("## ") and in_identifiers:
            in_identifiers = False
        if stripped.startswith("### ") and in_identifiers:
            in_identifiers = False

        if in_identifiers:
            m = IDENT_RE.match(line)
            if m:
                ident, cited_raw = m.group(1).strip(), m.group(2).strip()
                cited = resolve(cited_raw, root)
                if not cited.is_file():
                    idents_unreadable.append((ident, str(cited)))
                    continue
                content = cited.read_text(encoding="utf-8", errors="replace")
                if ident in content:
                    idents_checked.append(ident)
                else:
                    idents_missing.append((ident, str(cited)))
            continue

        m = PATH_RE.match(line)
        if m:
            target = resolve(m.group(1), root)
            if target.exists():
                paths_checked.append(str(target))
            else:
                paths_missing.append(str(target))

    return {
        "paths_checked": len(paths_checked),
        "paths_missing": paths_missing,
        "idents_checked": len(idents_checked),
        "idents_missing": idents_missing,
        "idents_unreadable": idents_unreadable,
    }


def main(argv) -> int:
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print("Usage: python3 check_checkpoint.py <checkpoint-path> [--root <dir>]")
        return 2
    checkpoint = Path(argv[1]).expanduser()
    root = checkpoint.parent
    if "--root" in argv:
        root = Path(argv[argv.index("--root") + 1]).expanduser()

    if not checkpoint.is_file():
        print(f"FAIL: checkpoint not found: {checkpoint}")
        return 1

    result = check(checkpoint, root)
    failures = (
        len(result["paths_missing"])
        + len(result["idents_missing"])
        + len(result["idents_unreadable"])
    )

    print(f"Checkpoint: {checkpoint}")
    print(f"Paths checked: {result['paths_checked']}, missing: {len(result['paths_missing'])}")
    for p in result["paths_missing"]:
        print(f"  MISSING PATH: {p}")
    print(
        f"Identifiers checked: {result['idents_checked']}, "
        f"missing: {len(result['idents_missing'])}, "
        f"unreadable source: {len(result['idents_unreadable'])}"
    )
    for ident, cited in result["idents_missing"]:
        print(f"  MISSING IDENTIFIER: {ident!r} not found in {cited}")
    for ident, cited in result["idents_unreadable"]:
        print(f"  UNREADABLE SOURCE: {cited} for identifier {ident!r}")

    if failures == 0:
        print("PASS: checkpoint verified.")
        return 0
    print(f"FAIL: {failures} check(s) failed.")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
