---
name: hsc-chemistry-cq
description: "Solve HSC Chemistry creative questions (সৃজনশীল, ক/খ/গ/ঘ) with exam-ready presentation: definition, reason, worked calculation, analysis, and conclusion. Use for any CQ or a photo of a CQ."
---

# HSC Chemistry — CQ Solving

## Marks and structure (each question 10 marks)

- **(ক) জ্ঞানমূলক — 1 mark:** the definition, formula or name in one line. No explanation needed.
- **(খ) অনুধাবনমূলক — 2 marks:** "why / explain" in 2–4 lines: the reason plus one supporting fact or equation.
- **(গ) প্রয়োগমূলক — 3 marks:** apply a formula or method: write the formula, substitute values, compute, give the answer with its unit.
- **(ঘ) উচ্চতর দক্ষতা — 4 marks:** analysis/decision: apply the principle (often Le Chatelier or a calculation), compare cases, and end with a clear conclusion ("সুতরাং …").

## Presentation rules (what earns full marks)

1. Start with **"দেওয়া আছে:"** listing every given value with units (α, T in K, P, concentrations).
2. Write the **formula first**, then substitution, then the result — one step per line. Never jump from question to answer.
3. **Units on every final answer** (Kp in atm, Kc in mol/L, Ksp in (mol/L)ⁿ, heat in kJ/mol).
4. For (ঘ), show the reasoning, not just the conclusion: e.g. "Kp = [α²/(1−α²)]·P is constant at constant T, so if P increases, α must decrease."
5. If the question as printed is missing a datum (pressure, initial concentration), say so in one line, state the assumption used, and solve with it — never hide the gap.
6. End numerical answers boxed or underlined.

## High-yield CQ topics by chapter

- **1st paper Ch 3:** electron configuration + quantum numbers; ionization-energy graphs; hybridization and molecular shape/bond angle (CH₄ 109.5°, NH₃ 107°, H₂O 104.5°, CO₂ 180°); H-bonding (why H₂O is liquid, CH₄ is gas).
- **1st paper Ch 4:** Ksp calculations; pH/buffer calculations; neutralization heat; Kp/Kc and Le Chatelier (temperature, pressure, concentration effects); Ostwald's dilution law.
- **1st paper Ch 2:** ion identification tests with equations (Ca²⁺ → (NH₄)₂C₂O₄ white ppt; NH₄⁺ → Nessler's reagent; CO₃²⁻ → Ba(NO₃)₂); chromatography and Rf value.
- **1st paper Ch 5:** green chemistry principles; preservatives (formalin/HCHO, vinegar); coagulants (Fe₂(SO₄)₃); water purification.
- **1st paper Ch 1:** lab safety, first aid (acid spill → 5% NaHCO₃), H₂SO₄ dilution safety, rider constant.
- **2nd paper Ch 2:** synthesis chains (acetylene/ethene → …); ozonolysis; aldol condensation; Cannizzaro reaction; iodoform test; Lucas test; Hückel's rule and aromaticity; optical activity (chiral carbon).
- **2nd paper Ch 1:** gas-law calculations (Boyle, Charles, Graham's diffusion, RMS velocity); kinetic energy; ideal-gas equation; water hardness (temporary: Ca(HCO₃)₂).
- **2nd paper Ch 3:** redox titrations (Fe²⁺/Cr₂O₇²⁻, KMnO₄); ppm/molarity/dilution calculations; indicator choice (NH₄OH + HCl → methyl orange; strong acid + strong base → phenolphthalein).
- **2nd paper Ch 4:** electrolysis (NiCl₂, CuSO₄) with Faraday's law; cell EMF; dry cell 1.51 V; lead-acid battery (H₂SO₄ density 1.29 g/cm³); lithium-ion vs lead-acid.
- **2nd paper Ch 5:** industry flowcharts — glass (silica, limestone, soda ash, cullet), cement (Ca), leather (curing/tanning), paper (Na₂S + NaOH cooking liquor), explosives (nitroglycerin, TNT, picric acid).

## Delivery: handwritten-style PDF (the user's rule)

Every CQ answer is delivered as a PDF that looks like handwritten exam notes — stacked fractions, clear steps, দেওয়া আছে / সূত্র / হিসাব / উত্তর (boxed, with unit) — exactly as the user should write it in the exam.

- Build: write HTML with inline CSS (clean readable font, generous line height, red box around the final answer), then convert with WeasyPrint:
  `PYTHONPATH=$HOME/.local/lib/python3.12/site-packages /usr/bin/python3.12 -m weasyprint in.html out.pdf`
  (plain `python3 -m weasyprint` fails on sys.path; the Chromium binary cannot be run directly.)
- Verify visually before sending: render with `pdftoppm -png -r 100 out.pdf /tmp/check` and read the image. Fix anything unclear, then attach the PDF in chat.
- Keep the HTML source next to the PDF in the same folder.
- For a photo of a question, read the photo first (rotate/crop with PIL if needed), solve, then build the PDF.

## Exam strategy to tell the user

- 8 questions, answer any 5 — pick the ones from chapters they know; skip the hardest.
- In গ/ঘ, even if the final number is wrong, the formula + setup + substitution still earn partial marks — never leave them blank.
