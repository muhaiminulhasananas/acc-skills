---
name: docx-bengali
description: >-
  Phase 4 of docx — Bengali text in Word documents: font pairing that survives Word and LibreOffice, complex-script shaping, Bengali digits and punctuation, chemical formulas and Latin terms inside Bengali sentences, and HSC Chemistry notes in Bengali. Use whenever the document text is Bengali or mixes Bengali with English.
---

# Bengali (DOCX, Phase 4)

Bengali is a complex script: conjuncts, vowel signs, and reordering are shaped
by the font and the renderer, not by the characters in the file. A `.docx`
that stores the right Unicode but names the wrong font renders broken Bengali
in Word. This phase fixes the font layer.

## Inputs

- The document (new build or existing edit) and the Bengali text it carries.
- Whether the deliverable is study material (HSC Chemistry notes — Bengali
  delivery is the user's standing rule) or a formal document (ShopExample, SME grant).

## Steps

1. **Check the fonts the document names.** In `python-docx`, read
   `Normal` and each heading style's `font.name`. Bengali text needs a font
   with Bengali shaping on the machine that opens the file. Set the font
   explicitly on every style used — never leave Bengali paragraphs on a
   Latin-only default such as Calibri.
2. **Font pairing (verified choices).**
   - Body and headings: **Noto Sans Bengali** — ships with LibreOffice on
     this VM, renders conjuncts correctly, and is free to share with the
     user. Fallback chain: `Noto Sans Bengali, SolaimanLipi, Vrinda`.
   - When the user opens the file in Microsoft Word on Windows without Noto
     installed, **Vrinda** (ships with Windows) is the safe fallback — name
     it second in the font list.
   - Latin text inside Bengali sentences (chemical formulas, units, names):
     keep the Latin runs in a Latin font (Arial) and the Bengali runs in the
     Bengali font. One run must never mix scripts: set the font per run, not
     per paragraph.
3. **Set the complex-script font, not only the Latin font.** python-docx sets
   `w:rFonts/@w:ascii` and `w:hAnsi`. Bengali shaping uses `w:cs` (complex
   script) and `w:eastAsia`. Set all four attributes on each run's `rPr`:

   ```python
   from docx.oxml.ns import qn

   def set_bengali_font(run, name="Noto Sans Bengali"):
       rPr = run._r.get_or_add_rPr()
       rFonts = rPr.find(qn("w:rFonts"))
       if rFonts is None:
           from docx.oxml import OxmlElement
           rFonts = OxmlElement("w:rFonts")
           rPr.append(rFonts)
       for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
           rFonts.set(qn(attr), name)
   ```

   A run with only `w:ascii` set renders Bengali in the fallback font, which
   is the most common cause of broken conjuncts.
4. **Digits and punctuation.** Bengali digits (০১২৩৪৫৬৭৮৯) stay Bengali in
   Bengali sentences; Latin digits stay Latin in formulas, dates, and
   amounts. Never auto-convert one to the other. The danda (।) ends a Bengali
   sentence; a Latin full stop after Bengali text is a proofread flag, not a
   style choice. Keep a space before an opening parenthesis and none after
   it, the same as in Latin text.
5. **Chemical formulas and units.** Formulas (`H₂SO₄`, `NaCl`), units (`mol·L⁻¹`),
   and element symbols stay Latin, in the Latin font, inside their own runs.
   Subscripts use real subscript formatting (`run.font.subscript = True`),
   never a smaller baseline character typed by hand. Reaction arrows (→) and
   equilibrium arrows (⇌) are Unicode characters — verify they survive the
   render in the Verify phase.
6. **Mixed-script proofread.** Run `scripts/proofread.py` with its Bengali
   checks: Latin full stop after Bengali text, Latin digit inside a Bengali
   number phrase, missing `w:cs` font on a Bengali run, and mojibake. Fix
   every flagged line, then read the full Bengali text aloud in the
   proofread step — shaping errors are visible only in the rendered page.
7. **Line breaking and justification.** Bengali text justifies cleanly in
   Word and LibreOffice. Do not insert manual line breaks to force a shape;
   set paragraph spacing and let the renderer wrap. A manual break inside a
   conjunct sequence can split the conjunct across lines.

## Return contract

Return to the coordinator:

- `done:` which styles and runs got Bengali fonts, with the font names.
- `latin_runs:` formulas, units, and names kept in Latin runs with the Latin
  font named.
- `proofread_flags:` Bengali-specific flags found and fixed (digits,
  punctuation, missing `w:cs`, shaping).
- `next:` Verify phase — render with LibreOffice and read the Bengali pages
  as images, never from extracted text alone.
