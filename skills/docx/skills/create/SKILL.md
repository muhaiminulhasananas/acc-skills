---
name: docx-create
description: >-
  Phase 2 of docx — build a new .docx from scratch, from Markdown, or from a template copy with python-docx: styles set first, headings, real bullet and numbered lists, tables with widths on table and cells, images, headers/footers with a PAGE field, and a TOC field. Use when the deliverable is a new Word document.
---

# Create (DOCX, Phase 2)

Build the document with a script, then run it. Never assemble a deliverable
by hand-typing paragraphs in chat and pasting them into a file.

## Inputs

- The content (Markdown, plain text, or a task description) and the output
  path, e.g. `~/workspace/your_files/<name>.docx`.
- A template `.docx` when one exists (letterhead, SME grant form layout, ShopExample
  brand doc). Template copy beats building from `Document()` every time the
  user has a file that already looks right.

## Steps

1. **Choose the start point.** Template exists → copy it with `shutil.copy`
   and open the copy. No template → `Document()` from scratch.
2. **Set styles first.** Before adding any content, set every heading level
   used (font, size, bold, spacing `before`/`after`, `keep_with_next`) and
   `Normal` (font, size, line spacing). The built-in styles set none of these
   for Bengali text — see the Bengali phase. A style set after content exists
   leaves early paragraphs on defaults.
3. **Set the page.** A4 is the default here (`Inches(8.27) x Inches(11.69)`).
   Set US Letter explicitly only when the user asked for it. Set margins on
   every section.
4. **Write content as a build script.** Save a `build_<name>.py` next to the
   output (UTF-8, `encoding="utf-8"` on every file read). The script builds
   the whole document, then saves it. Keep the script: it is the reproducible
   source when the user asks for a revision.
5. **Headings, lists, tables.**
   - Headings: `doc.add_heading(text, level=1/2/3)`. Title is level 0.
   - Lists: real list styles (`List Bullet`, `List Number`). Never insert a
     literal `•` character, and never use `\n` for a line break — use separate
     paragraphs or a run break (`run.add_break()`).
   - Tables: set column widths on the table AND on every cell, in the same
     units. **Under a fixed table layout LibreOffice honours
     `tblGrid/gridCol`, not cell widths** — cell widths alone leave columns
     wrapping. Set the grid explicitly, in this order:
     `table.autofit = False`, `tblLayout` to `fixed`, `tblGrid/gridCol`
     widths, then the same width on every cell in the column:

     ```python
     from docx.oxml.ns import qn
     from docx.oxml import OxmlElement
     from docx.shared import Cm

     def set_table_grid(table, widths_cm):
         """widths_cm: one width per column, e.g. [6.0, 4.0, 3.0, 3.0]."""
         table.autofit = False
         tbl = table._tbl
         tblPr = tbl.tblPr
         layout = OxmlElement("w:tblLayout")
         layout.set(qn("w:type"), "fixed")
         tblPr.append(layout)
         grid = tbl.find(qn("w:tblGrid"))
         for gridCol, w in zip(grid.findall(qn("w:gridCol")), widths_cm):
             gridCol.set(qn("w:w"), str(int(w * 567)))  # 1 cm = 567 twips
         for row in table.rows:
             for cell, w in zip(row.cells, widths_cm):
                 cell.width = Cm(w)
     ```

     Verify the widths in the render (Verify phase): a column that wraps
     means the grid was not set. Set a header row and a table style
     (`Table Grid` for visible borders). Never use a table as a horizontal
     rule — use a paragraph bottom border.
6. **Images.** `doc.add_picture(path, width=Inches(5))`, then centre the
   paragraph. Check the image file exists before running the script; a
   missing file aborts the whole build.
7. **Header, footer, page number.** The page number is a Word field — insert
   it at the XML level (python-docx has no shortcut):

   ```python
   from docx.oxml.ns import qn
   from docx.oxml import OxmlElement

   def page_number(paragraph):
       run = paragraph.add_run()
       a = OxmlElement("w:fldChar"); a.set(qn("w:fldCharType"), "begin")
       instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve")
       instr.text = "PAGE"
       b = OxmlElement("w:fldChar"); b.set(qn("w:fldCharType"), "end")
       run._r.append(a); run._r.append(instr); run._r.append(b)
   ```

8. **Table of contents — static TOC is the primary path.** python-docx
   cannot compute page numbers, and a TOC *field* stays empty under
   headless LibreOffice (verified 2026-11-16, twice: correct field in the
   XML, empty TOC in the rendered PDF, while PAGE fields updated fine).
   Never insert a TOC field and claim LibreOffice fills it, and never
   deliver a document whose TOC field is empty. Build a static TOC instead:
   (a) build the document without a TOC, (b) render it with LibreOffice
   and read the pages to find the page each heading falls on, (c) call
   `scripts/static_toc.py` `add_static_toc(doc, [(level, text, page), ...])`
   — dot leaders, page numbers at the right margin, title paragraph that
   is NOT a heading — then (d) render again and check every page number
   against the render. `add_static_toc` sets the Bengali font (all four
   `rFonts` attributes, `w:cs` included) on every TOC run, so the Verify
   gate's Bengali-font check passes on the TOC too. A static TOC does not auto-update: any edit that
   moves a heading means re-rendering and correcting the page numbers.
   Insert a TOC field ONLY when the file will be opened in real Microsoft
   Word, and then label it unfilled until that open (`update_toc.py`
   reports its status honestly and never claims a fill it did not do).
   Use `page_break_before` on the first paragraph of a new section — never
   `doc.add_page_break()`, which creates an empty paragraph that can overflow
   into a phantom blank page.
9. **Markdown input.** When the source is Markdown: map `#`/`##`/`###` to
   heading levels, `-`/`*` to `List Bullet`, `1.` to `List Number`, `|...|`
   rows to a table, `**bold**` and `*italic*` to run formatting. Convert
   with the build script, not by pasting Markdown text into a paragraph.
   `pandoc` is not installed in this VM — do not call it.

## Return contract

Return to the coordinator:

- `done:` output `.docx` path and the build script path.
- `start_point:` template copy (path) or from scratch.
- `styles_set:` heading levels and `Normal` font/size actually set.
- `features:` static TOC yes/no (with page numbers verified against the
  render) or TOC field yes/no (unfilled until opened in Word),
  page-number field yes/no, tables with row × column counts and gridCol
  widths set, images with paths.
- `next:` Verify phase (validate, proofread, render).
