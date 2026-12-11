#!/usr/bin/env python3
"""Dump the text of a .docx with its location labelled.

Covers body paragraphs, tables (nested tables recursed), headers/footers,
footnotes, endnotes, and comments. Read-only: never writes to the input.

Usage:
    python3 extract_text.py document.docx
"""

import sys

from docx import Document


def dump_paragraphs(paragraphs, label, out):
    for p in paragraphs:
        style = p.style.name if p.style is not None else "?"
        text = p.text
        if text.strip():
            out.append(f"[{label} | {style}] {text}")


def dump_table(table, label, out, depth=0):
    indent = "  " * depth
    for ri, row in enumerate(table.rows):
        cells = []
        for cell in row.cells:
            cell_text = " / ".join(p.text for p in cell.paragraphs if p.text.strip())
            cells.append(cell_text)
            for nested in cell.tables:
                dump_table(nested, f"{label} nested", out, depth + 1)
        out.append(f"{indent}[{label} row {ri + 1}] " + " | ".join(cells))


def main():
    if len(sys.argv) != 2:
        print("usage: python3 extract_text.py <document.docx>")
        sys.exit(1)
    doc = Document(sys.argv[1])
    out = []
    dump_paragraphs(doc.paragraphs, "body", out)
    for i, table in enumerate(doc.tables, 1):
        dump_table(table, f"table {i}", out)
    for si, section in enumerate(doc.sections, 1):
        for part_name, part in (
            ("header", section.header),
            ("footer", section.footer),
        ):
            dump_paragraphs(part.paragraphs, f"section {si} {part_name}", out)
        for table in section.header.tables:
            dump_table(table, f"section {si} header table", out)
        for table in section.footer.tables:
            dump_table(table, f"section {si} footer table", out)
    # Footnotes / endnotes / comments live outside python-docx's Document API;
    # read them from the package parts when present.
    from docx.opc.constants import RELATIONSHIP_TYPE as RT

    try:
        pkg = doc.part.package
        for rel in doc.part.rels.values():
            if rel.reltype in (RT.FOOTNOTES, RT.ENDNOTES, RT.COMMENTS):
                from lxml import etree

                root = etree.fromstring(rel.target_part.blob)
                ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
                kind = rel.reltype.rsplit("/", 1)[-1]
                for node in root.iter():
                    tag = node.tag.split("}", 1)[-1] if "}" in node.tag else node.tag
                    if tag in ("footnote", "endnote", "comment"):
                        text = "".join(t.text or "" for t in node.iter() if t.tag.endswith("}t"))
                        if text.strip():
                            out.append(f"[{kind} id={node.get('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}id')}] {text}")
    except Exception as exc:  # noqa: BLE001 - footnotes/comments are best-effort
        print(f"(note: footnotes/comments unreadable: {exc})", file=sys.stderr)
    print("\n".join(out))


if __name__ == "__main__":
    main()
