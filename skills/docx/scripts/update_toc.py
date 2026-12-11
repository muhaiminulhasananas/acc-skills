#!/usr/bin/env python3
"""Refresh fields (PAGE numbers, TOC entries) of a .docx — honestly.

VERIFIED LIMIT (2026-11-16, twice, in this VM): a headless LibreOffice
round-trip does NOT fill a TOC field. With a correct TOC field in the XML,
the rendered PDF showed an empty TOC while PAGE fields updated fine.
Microsoft Word fills a TOC field on open; headless LibreOffice does not.
Do NOT claim this script fills a TOC field — it cannot, in this environment.

What this script actually does, in order:
  1. LibreOffice (soffice) headless conversion to .docx in a temp dir —
     the load/save cycle refreshes PAGE fields. No macro is written into
     any user profile (unlike the GitHub original's approach).
  2. Checks whether a TOC field in the result actually contains text and
     reports the result plainly: filled, or EMPTY (a defect — replace the
     field with a static TOC, see scripts/static_toc.py).
  3. Fallback when LibreOffice is absent: mark word/settings.xml with
     w:updateFields so Word fills the TOC on open, and say so plainly.

The primary TOC path for this skill is the STATIC TOC
(scripts/static_toc.py): entries with page numbers verified against the
LibreOffice render. A TOC field is kept only when the file will be opened
in real Microsoft Word, and then it is labelled unfilled until that open.

Never overwrites the input unless the output path equals the input path.

Usage:
    python3 update_toc.py document.docx [output.docx]
"""

import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def mark_update_fields(inp, out):
    zin = zipfile.ZipFile(inp)
    names = zin.namelist()
    if "word/settings.xml" in names:
        s = zin.read("word/settings.xml").decode("utf-8")
        if "w:updateFields" not in s:
            i = s.find(">", s.find("<w:settings")) + 1
            s = s[:i] + '<w:updateFields w:val="true"/>' + s[i:]
    else:
        s = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            f'<w:settings xmlns:w="{W}"><w:updateFields w:val="true"/></w:settings>'
        )
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
        wrote = False
        for item in zin.infolist():
            if item.filename == "word/settings.xml":
                zout.writestr(item, s)
                wrote = True
            else:
                zout.writestr(item, zin.read(item.filename))
        if not wrote:
            zout.writestr("word/settings.xml", s)
    zin.close()


def with_libreoffice(soffice, inp, out):
    """Convert to .docx via LibreOffice; the load/save cycle refreshes PAGE fields.

    It does NOT fill a TOC field (verified 2026-11-16). Callers must check
    toc_field_status() on the result and never assume the TOC is filled.
    """
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copyfile(inp, os.path.join(tmp, Path(inp).name))
        r = subprocess.run(
            [soffice, "--headless", "--convert-to", "docx", "--outdir", tmp,
             os.path.join(tmp, Path(inp).name)],
            capture_output=True, encoding="utf-8", errors="replace", timeout=120,
        )
        converted = os.path.join(tmp, Path(inp).stem + ".docx")
        if r.returncode == 0 and os.path.exists(converted):
            shutil.copyfile(converted, out)
            return True, ""
        return False, (r.stderr or r.stdout or "LibreOffice conversion failed")


def toc_field_status(docx_path):
    """Return 'none' | 'filled' | 'empty' for the TOC field in a .docx.

    Reads word/document.xml, finds a fldChar begin whose instrText contains
    TOC, then collects the w:t text between the separate marker and the end
    marker. Non-empty collected text means the field was filled.
    """
    try:
        from lxml import etree
    except ImportError:
        return "unverifiable"
    ns = {"w": W}
    with zipfile.ZipFile(docx_path) as z:
        root = etree.fromstring(z.read("word/document.xml"))
    for instr in root.iter("{%s}instrText" % W):
        if instr.text and "TOC" in instr.text:
            # Walk forward from the instrText's run through following runs
            # until the fldChar end; collect w:t text after the separate marker.
            run = instr.getparent()
            parent = run.getparent()
            started = False
            parts = []
            for node in parent:
                if node is run:
                    started = True
                    continue
                if not started:
                    continue
                for el in node.iter():
                    tag = etree.QName(el).localname
                    if tag == "fldChar":
                        t = el.get("{%s}fldCharType" % W)
                        if t == "separate":
                            pass  # text after this marker is the field result
                        elif t == "end":
                            return "filled" if "".join(parts).strip() else "empty"
                    elif tag == "t":
                        parts.append(el.text or "")
            return "filled" if "".join(parts).strip() else "empty"
    return "none"


def main():
    if len(sys.argv) not in (2, 3):
        print("usage: python3 update_toc.py <document.docx> [output.docx]")
        sys.exit(1)
    inp = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) == 3 else inp
    tmp = str(Path(inp).with_suffix(".tmp.docx")) if out == inp else out
    soffice = shutil.which("soffice") or os.environ.get("SOFFICE_BIN")
    if soffice:
        ok, msg = with_libreoffice(soffice, inp, tmp)
        if ok:
            if out == inp:
                os.replace(tmp, inp)
            status = toc_field_status(out)
            print(f"PAGE fields refreshed with LibreOffice -> {out}")
            if status == "filled":
                print("TOC field: FILLED (LibreOffice filled it this time).")
            elif status == "empty":
                print("TOC field: STILL EMPTY. Headless LibreOffice does not "
                      "fill TOC fields (verified 2026-11-16). Replace the "
                      "field with a static TOC (scripts/static_toc.py) and "
                      "verify its page numbers against the render.",
                      file=sys.stderr)
            elif status == "none":
                print("TOC field: none present in this document.")
            else:
                print("TOC field: could not be checked (lxml unavailable).")
            return
        print(f"LibreOffice refresh failed ({msg}); falling back to updateFields mark.",
              file=sys.stderr)
    mark_update_fields(inp, tmp if tmp != inp else out)
    if out == inp and Path(tmp).exists():
        os.replace(tmp, inp)
    print("No working field engine found. The document was marked so Word updates "
          "the TOC ON OPEN (updateFields=true). Open it once in Word to fill it.")


if __name__ == "__main__":
    main()
