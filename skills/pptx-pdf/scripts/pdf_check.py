#!/usr/bin/env python3
"""Survey a PDF before reading it: page count, metadata, per-page text.

Reports, per page, the extracted character count, whether the page contains
Bengali text (U+0980–U+09FF), and warns when a page has no extractable text
at all (usually a scanned/image page — report it, don't call it empty).

Usage: python3 pdf_check.py file.pdf
Exit code 0 = readable; 2 = problem found (unreadable file, encrypted,
or one or more pages with no extractable text).

Part of the pptx-pdf skill. Written for this skill; uses pypdf only.
"""

import sys
from pathlib import Path

BENGALI_START, BENGALI_END = 0x0980, 0x09FF


def _has_bengali(text: str) -> bool:
    return any(BENGALI_START <= ord(ch) <= BENGALI_END for ch in text)


def main(argv) -> int:
    if len(argv) != 2:
        print("Usage: python3 pdf_check.py file.pdf", file=sys.stderr)
        return 2
    path = Path(argv[1])
    if not path.is_file():
        print(f"Error: {path} does not exist", file=sys.stderr)
        return 2
    try:
        from pypdf import PdfReader
        reader = PdfReader(str(path))
    except Exception as exc:
        print(f"Error: cannot read {path}: {exc}", file=sys.stderr)
        return 2
    if reader.is_encrypted:
        print(f"{path}: encrypted — supply the password; will not attempt "
              "to open it", file=sys.stderr)
        return 2

    meta = reader.metadata
    print(f"file: {path}")
    print(f"pages: {len(reader.pages)}")
    if meta is not None:
        for key in ("title", "author", "subject", "creator", "producer"):
            value = getattr(meta, key, None)
            if value:
                print(f"{key}: {value}")

    problems = 0
    for i, page in enumerate(reader.pages, 1):
        try:
            text = page.extract_text() or ""
        except Exception as exc:
            print(f"page {i}: extraction failed ({type(exc).__name__})")
            problems += 1
            continue
        chars = len(text)
        bengali = "bengali=yes" if _has_bengali(text) else "bengali=no"
        if chars == 0:
            print(f"page {i}: 0 chars, {bengali} — NO EXTRACTABLE TEXT "
                  "(scanned/image page?)")
            problems += 1
        else:
            print(f"page {i}: {chars} chars, {bengali}")
    if problems:
        print(f"problems: {problems} page(s) need attention "
              "(render them, or OCR if scanned)")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
