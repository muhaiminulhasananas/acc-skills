#!/usr/bin/env python3
"""Deterministic slice-manifest checker for the slicing-code-context skill.

Reads a SLICE.md manifest and verifies, without any model call or network:
  - every `file:` entry under "Included" exists on disk;
  - every listed symbol name appears in its file;
  - every start_line-end_line range lies inside the file;
  - estimated tokens are recomputed from bytes (bytes / 4, labelled estimate).

Manifest format expected (see references/slice-manifest-template.md):
  - Included entries are lines matching:  - `path/to/file.py:12-48` symbols: Foo, bar
  - A line `Estimated tokens: N` / `Budget tokens: N` is recomputed, not trusted.

Usage: python3 slice_check.py <manifest-path>
Exit 0 = all checks pass; exit 1 = any failure (details on stdout).
No secrets are read or printed; only file paths, symbol names and counts.
"""
import re
import sys
from pathlib import Path

ENTRY_RE = re.compile(
    r"^\s*-\s*`(?P<path>[^`]+):(?P<start>\d+)-(?P<end>\d+)`"
    r"(?:\s+symbols:\s*(?P<symbols>[^\n`]+))?",
    re.MULTILINE,
)
TOKEN_RE = re.compile(r"^\s*Estimated tokens:\s*(\d+)", re.MULTILINE)


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python3 slice_check.py <manifest-path>")
        return 1
    manifest = Path(sys.argv[1])
    if not manifest.exists():
        print(f"FAIL: manifest not found: {manifest}")
        return 1
    text = manifest.read_text(encoding="utf-8", errors="replace")
    entries = list(ENTRY_RE.finditer(text))
    if not entries:
        print("FAIL: no included entries found (expected lines like "
              "- `path/file.py:12-48` symbols: Foo, bar)")
        return 1

    failures = []
    total_bytes = 0
    symbols_checked = 0
    for m in entries:
        path = Path(m.group("path"))
        start, end = int(m.group("start")), int(m.group("end"))
        symbols_raw = (m.group("symbols") or "").split(" — ")[0]  # drop trailing " — reason: ..."
        symbols = [s.strip() for s in symbols_raw.split(",") if s.strip()]
        if not path.exists():
            failures.append(f"missing file: {path}")
            continue
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        total_bytes += path.stat().st_size
        if start < 1 or end > len(lines) or start > end:
            failures.append(
                f"range out of bounds: {path}:{start}-{end} (file has {len(lines)} lines)"
            )
            continue
        body = "\n".join(lines[start - 1:end])
        for sym in symbols:
            symbols_checked += 1
            if sym not in body and sym not in "\n".join(lines):
                failures.append(f"symbol not found in file: {sym} ({path})")

    est_tokens = total_bytes // 4
    claimed = TOKEN_RE.search(text)
    if claimed and int(claimed.group(1)) != est_tokens:
        failures.append(
            f"estimated tokens mismatch: manifest claims {claimed.group(1)}, "
            f"recomputed {est_tokens} (bytes/4 over included files)"
        )

    print(f"entries checked: {len(entries)}")
    print(f"symbols checked: {symbols_checked}")
    print(f"estimated tokens (bytes/4): {est_tokens}")
    if failures:
        print("FAIL:")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("OK: slice manifest verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
