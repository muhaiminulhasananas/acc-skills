---
name: docx-edit
description: >-
  Phase 3 of docx — edit an existing .docx without destroying its formatting: run-level replace, cross-run replace, full-paragraph rewrite that keeps the first run, deepcopy paragraph insertion, tracked changes (redlining), comments, and page-break repair. Use when the user asks to change a Word file they already have.
---

# Edit (DOCX, Phase 3)

Edit a copy, never the original. The golden path, from the AI-Word-Skill SOP:
copy the file, edit text inside runs on the copy, save. Layout survives only
when the runs survive.

## Inputs

- The input `.docx` path and the Inspect phase inventory (where the text to
  change lives: body, table, header/footer, text box).
- The exact old → new text pairs, and whether changes must be tracked
  (redlined) or applied cleanly. When the user did not say, ask once: tracked
  changes are the default for a document someone else will review (SME grant form,
  ShopExample plan); clean edits are the default for the user's own notes.

## Steps

1. **Copy first.** `shutil.copy(input.docx, output.docx)` and open the copy.
   The input path is never written to.
2. **Single-run replace (preferred).** When the old text sits whole inside one
   run, replace inside that run — its formatting stays intact:

   ```python
   def replace_in_paragraph(paragraph, old, new):
       for run in paragraph.runs:
           if old in run.text:
               run.text = run.text.replace(old, new)
               return True
       return False
   ```

3. **Cross-run replace (essential).** Word splits visible text across runs
   (revision ids, spell-check markers, pasted text). When the text is visibly
   there but no single run contains it, join the paragraph
   (`"".join(r.text for r in paragraph.runs)`), find the span, map it back to
   run indices, write the merged text into the first affected run, and clear
   the other affected runs. Never conclude "the text is not in the document"
   until the cross-run check has run.
4. **Full-paragraph rewrite.** When the whole paragraph must change but its
   look must stay, keep the first run and clear the rest — the first run's
   formatting anchors the paragraph:

   ```python
   def rewrite_paragraph(paragraph, new_text):
       if not paragraph.runs:
           return
       paragraph.runs[0].text = new_text
       for run in paragraph.runs[1:]:
           run.text = ""
   ```

   Trade-off, stated plainly: intra-paragraph bold/italic structure is lost
   by a rewrite. When the paragraph mixes bold inside the sentence, use the
   cross-run replace instead.
5. **Insert paragraphs by deepcopy.** `doc.add_paragraph()` can reference a
   style that does not exist (`KeyError`) and lands on default styles even
   when it works. Instead, deepcopy a well-typeset paragraph's `w:p` element,
   clear its runs, deepcopy a template run, set the new text, and insert
   before the body's `w:sectPr`. In a loop, use `addnext` and move the anchor
   after each insert — `addprevious` in a loop reverses the order.
6. **Walk tables in parallel.** Every replace runs over body paragraphs AND
   every table cell's paragraphs AND headers/footers. A body-only replace
   leaves stale text inside tables — the most common half-finished edit.
   python-docx reaches nested tables only through the cell's own tables, so
   recurse into `cell.tables`.
7. **Tracked changes (redlining).** Wrap edited runs in `<w:ins>` / `<w:del>`
   with `w:id`, `w:author`, `w:date`. Inside `<w:del>` the text element is
   `<w:delText>`, not `<w:t>`. Deleting a paragraph means a `<w:del>` around
   every run plus a deleted paragraph mark (`<w:pPr><w:rPr><w:del …/>…` with
   the `<w:del/>` first — order is schema-enforced). After editing, check
   every change is actually tracked: an untracked edit is invisible in the
   accepted view. To produce a clean copy with all changes accepted, run the
   accept pass and check paragraph deletions in the XML — accept tools can
   leave an emptied paragraph behind as a stray empty bullet.
8. **Comments.** Comments need six cross-linked parts (`comments.xml`,
   `commentsExtended.xml`, `commentsIds.xml`, `commentsExtensible.xml`,
   relationships, content-type overrides). Build them with `zipfile` + `lxml`
   following the OOXML structure, auto-assigning comment IDs, then place the
   `<w:commentRangeStart>` / `<w:commentRangeEnd>` / `<w:commentReference>`
   markers in `word/document.xml` anchoring the comment to its text — until
   those markers exist, the comment exists but is not visible.
9. **Page-break repair.** When the file has a phantom blank page from empty
   page-break paragraphs, run
   `python3 scripts/fix_page_breaks.py input.docx output.docx` — it removes
   the empty paragraph and sets `pageBreakBefore` on the next paragraph with
   text.
10. **Legacy files.** Convert `.doc` to `.docx` with LibreOffice first
    (`soffice --headless --convert-to docx file.doc`) and edit the converted
    copy.

## Anti-patterns — never do these

- `paragraph.text = "new full text"` as a bulk edit: python-docx rebuilds the
  runs and drops run-level formatting (fonts, East Asian / Bengali font tags,
  mixed bold).
- Building the edited deliverable from `Document()` from scratch: the result
  lands on default styles and the template's look is gone.
- Walking `doc.paragraphs` only: tables, headers, footers, and text boxes
  keep the old text.

## Return contract

Return to the coordinator:

- `done:` output `.docx` path; input path untouched.
- `replacements:` each old → new pair, count of hits, and which method ran
  (single-run / cross-run / rewrite / deepcopy insert).
- `unmatched:` pairs with zero hits after the cross-run check — with the
  paragraph text that was searched, so the coordinator can see why.
- `tracked:` tracked changes on/off; insertions, deletions, comments added.
- `next:` Verify phase (validate, proofread, render, read the changed pages).
