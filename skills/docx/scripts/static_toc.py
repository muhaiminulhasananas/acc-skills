#!/usr/bin/env python3
"""Build a STATIC table of contents in a .docx — the primary TOC path.

Why static: a TOC field stays empty under headless LibreOffice (verified
2026-11-16, twice). Word fills a TOC field on open; headless LibreOffice
does not. A static TOC — plain paragraphs with dot leaders and page numbers
— renders correctly everywhere, in every renderer, on first open.

Workflow:
  1. Build the document WITHOUT a TOC, render it with LibreOffice to PDF,
     and read the rendered pages to find the page each heading falls on.
  2. Call add_static_toc(doc, entries) with entries = [(level, text, page)]
     in document order, then render again and check every page number
     against the render. If an edit moves a heading, re-render and update
     the page numbers — a static TOC does not auto-update.
  3. The TOC title paragraph is NOT a heading, or it lists itself.

Usage as a module (import from a build script):
    from static_toc import add_static_toc, collect_headings
    add_static_toc(doc, [(1, "ভূমিকা", 1), (2, "আবেদনকারীর তথ্য", 2)])
    entries = collect_headings(doc)  # [(level, text), ...] before paging

Usage as a script (prints the headings of a .docx, one per line):
    python3 static_toc.py document.docx
"""

import sys

from docx import Document
from docx.enum.text import WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Pt, Twips


def collect_headings(doc):
    """Return [(level, text), ...] for every Heading 1-3 paragraph, in order."""
    out = []
    for p in doc.paragraphs:
        if p.style.name.startswith("Heading "):
            try:
                level = int(p.style.name.split(" ")[1])
            except (IndexError, ValueError):
                continue
            if 1 <= level <= 3 and p.text.strip():
                out.append((level, p.text.strip()))
    return out


def _right_tab_position(doc):
    """Right-margin x position in twips, from the first section."""
    section = doc.sections[0]
    page_w = section.page_width.twips
    margin_r = section.right_margin.twips
    margin_l = section.left_margin.twips
    return page_w - margin_r - margin_l


def _set_run_font(run, name):
    """Set all four rFonts attributes on one run (see the Bengali phase:
    a run with only w:ascii set renders Bengali in the fallback font)."""
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), name)


def add_static_toc(doc, entries, title="সূচিপত্র",
                   font="Noto Sans Bengali", latin_font="Arial"):
    """Insert a static TOC at the current cursor position of `doc`.

    entries: list of (level, text, page) tuples, in document order.
    level 1 entries sit at the left margin; level 2 indent 0.5 cm,
    level 3 indent 1.0 cm. Each entry is one paragraph: the heading text,
    a dot-leader tab, and the page number at the right margin.
    The title paragraph uses the 'TOC Heading' style when present, else
    Normal bold — it is never a Heading style, so it cannot list itself.
    Every Bengali run gets the Bengali font on all four rFonts attributes
    (w:cs included — a TOC run without it is a proofread flag).
    Returns the number of entries added.
    """
    right = _right_tab_position(doc)
    title_p = doc.add_paragraph()
    title_run = title_p.add_run(title)
    _set_run_font(title_run, font)
    title_run.bold = True
    title_run.font.size = Pt(14)
    title_p.paragraph_format.space_after = Pt(6)

    for level, text, page in entries:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Pt(0) if level == 1 else Pt(14 * (level - 1))
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        # Dot-leader tab stop at the right margin.
        tabs = p.paragraph_format.tab_stops
        tabs.add_tab_stop(Twips(right), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        run = p.add_run(text)
        _set_run_font(run, font)
        run.bold = (level == 1)
        p.add_run("\t")
        page_run = p.add_run(str(page))
        _set_run_font(page_run, latin_font)
        page_run.bold = (level == 1)
    return len(entries)


def set_bengali_font_on_toc(doc, name="Noto Sans Bengali"):
    """Set the complex-script font on every TOC entry run (see Bengali phase).

    Kept for documents whose TOC was built before add_static_toc set fonts
    itself; new builds get the fonts from add_static_toc directly.
    """
    for p in doc.paragraphs:
        for run in p.runs:
            _set_run_font(run, name)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: python3 static_toc.py <document.docx>")
        sys.exit(1)
    d = Document(sys.argv[1])
    for level, text in collect_headings(d):
        print(f"H{level}\t{text}")
