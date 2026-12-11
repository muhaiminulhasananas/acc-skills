#!/usr/bin/env python3
"""Validate a .docx: ZIP integrity, required parts, XML well-formedness,
and that python-docx can open it. Exit 0 on success, non-zero on failure.

Usage:
    python3 validate_docx.py document.docx
"""

import sys
import zipfile

from lxml import etree

REQUIRED = ("[Content_Types].xml", "word/document.xml")


def main():
    if len(sys.argv) != 2:
        print("usage: python3 validate_docx.py <document.docx>")
        sys.exit(1)
    path = sys.argv[1]
    errors = []
    try:
        z = zipfile.ZipFile(path)
    except (zipfile.BadZipFile, FileNotFoundError) as exc:
        print(f"FAIL: not a valid .docx/ZIP: {exc}")
        sys.exit(2)
    if z.testzip():
        errors.append("corrupt ZIP entry")
    names = set(z.namelist())
    for req in REQUIRED:
        if req not in names:
            errors.append(f"missing required part: {req}")
    for name in z.namelist():
        if name.endswith((".xml", ".rels")):
            try:
                etree.fromstring(z.read(name))
            except etree.XMLSyntaxError as exc:
                errors.append(f"malformed XML in {name}: {exc}")
    paragraphs = None
    try:
        from docx import Document

        paragraphs = len(Document(path).paragraphs)
    except Exception as exc:  # noqa: BLE001
        errors.append(f"python-docx could not open it: {exc}")
    if errors:
        print("VALIDATION FAILED:")
        for error in errors:
            print("  -", error)
        sys.exit(1)
    print(
        f"VALIDATION OK — ZIP intact, XML well-formed, required parts present, "
        f"python-docx opens it ({paragraphs} paragraphs)"
    )


if __name__ == "__main__":
    main()
