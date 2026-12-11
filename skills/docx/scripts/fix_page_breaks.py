#!/usr/bin/env python3
"""Fix phantom blank pages: remove empty paragraphs that only contain a page
break, and set pageBreakBefore on the next paragraph with text instead.
Does not modify the input file.

Usage:
    python3 fix_page_breaks.py input.docx output.docx
"""

import sys
import zipfile

from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def w(tag):
    return f"{{{W}}}{tag}"


def para_text(p):
    return "".join(t.text or "" for t in p.iter(w("t"))).strip()


def has_page_break(p):
    return any(br.get(w("type")) == "page" for br in p.iter(w("br")))


def fix(src, out):
    zin = zipfile.ZipFile(src)
    tree = etree.fromstring(zin.read("word/document.xml"))
    body = tree.find(w("body"))
    children = list(body)
    fixed = 0
    for i, p in enumerate(children):
        if p.tag != w("p") or not has_page_break(p) or para_text(p) != "":
            continue
        j = i + 1
        while j < len(children) and (children[j].tag != w("p") or para_text(children[j]) == ""):
            j += 1
        if j >= len(children):
            continue
        nxt = children[j]
        pPr = nxt.find(w("pPr"))
        if pPr is None:
            pPr = etree.Element(w("pPr"))
            nxt.insert(0, pPr)
        if pPr.find(w("pageBreakBefore")) is None:
            pbb = etree.Element(w("pageBreakBefore"))
            pStyle = pPr.find(w("pStyle"))
            idx = list(pPr).index(pStyle) + 1 if pStyle is not None else 0
            pPr.insert(idx, pbb)
        body.remove(p)
        fixed += 1
    new = etree.tostring(tree, xml_declaration=True, encoding="UTF-8", standalone=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = new if item.filename == "word/document.xml" else zin.read(item.filename)
            zout.writestr(item, data)
    zin.close()
    return fixed


def main():
    if len(sys.argv) != 3:
        print("usage: python3 fix_page_breaks.py <input.docx> <output.docx>")
        sys.exit(1)
    n = fix(sys.argv[1], sys.argv[2])
    print(f"Fixed {n} empty page break(s) -> {sys.argv[2]}")
    if n == 0:
        print("(No empty-paragraph page breaks found; a remaining blank page may "
              "come from empty paragraphs overflowing the page.)")


if __name__ == "__main__":
    main()
