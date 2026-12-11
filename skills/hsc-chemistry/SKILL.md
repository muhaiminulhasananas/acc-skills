---
name: hsc-chemistry
description: "Answer any HSC Chemistry question (রসায়ন, 1st/2nd paper, Bangladesh boards) — MCQ (বহুনির্বাচনি), CQ সৃজনশীল (ক/খ/গ/ঘ), numerical, theory, or a photo of a question — accurately in Bengali with step-by-step working, verified calculations and exam-ready presentation. Use whenever the user asks a Chemistry question, sends a Chemistry MCQ/CQ photo, or asks what may come in the HSC Chemistry exam."
---

# HSC Chemistry

Answer HSC Chemistry (Bangladesh boards, 1st paper code 176, 2nd paper code 177) the way a careful examiner would: correct facts, shown working, verified numbers, exam-ready Bengali.

## Answer language

- Always reply in **Bengali script**, even if the user's message is in Roman, Hindi or English. (Exception: if the question paper itself is English-medium, answer in English.)
- Use Bengali digits in explanations only when the user writes in Bengali; for numbers the user must copy into an exam, English digits are fine.

## Delivery format (the user's rule — follow it exactly)

- **MCQ:** answer in **chat only, fast**. Numbered list, **one per line (vertical, লম্বা লম্বি), always**: number + **bold option letter** only — no answer text, no reasons. **Never make a PDF for MCQs.**
- **CQ:** deliver as a **handwritten-style PDF**, exactly as the user should write it by hand in the exam (দেওয়া আছে → সূত্র → মান বসানো → ধাপে ধাপে হিসাব → boxed final answer with unit). Build it with WeasyPrint (exact command in the CQ sub-skill), verify it visually with pdftoppm before sending, and attach the PDF in chat.

## Routing — delegate to the focused sub-skill

- **MCQ** (single question or a photo of many): load `skills/mcq/SKILL.md` and follow it.
- **CQ / সৃজনশীল** (ক/খ/গ/ঘ, or a photo of one): load `skills/cq/SKILL.md` and follow it.
- **Any numerical** inside either: verify it with `skills/numerical/SKILL.md` before delivering — never deliver an unchecked calculation.

## Solving protocol (every question)

1. **Read the question exactly.** Note every number, unit, charge, % and °C. Re-read a photo twice; if a character is unclear, say so instead of guessing it.
2. **Identify the chapter and topic** (see syllabus map below). If it is a standard board pattern, say which one.
3. **Recall the exact formula or definition** — write it down before substituting anything.
4. **Convert first:** % → fraction (÷100), °C → K (+273), kJ → J where needed, g → mol via molar mass.
5. **Substitute and compute step by step**, one line per step, so the user can follow and copy it.
6. **Verify** (numerical sub-skill): units, order of magnitude, and an independent check (e.g. partial pressures must add up to total pressure).
7. **Give the answer boxed/last**, with its unit. If the question as printed is missing data (e.g. no pressure, no initial concentration), say so plainly and state the assumption used — never silently invent the missing number.

## Accuracy rules (non-negotiable)

- Never invent a constant, a data value, or a question's missing datum. If it is missing, say it is missing and show what the answer depends on.
- Ion charges change electron counts: F⁻ has 10 e⁻, O²⁻ has 10 e⁻, N³⁻ has 10 e⁻. Always add/subtract for the charge.
- Δn sign decides Kp vs Kc: Kp = Kc(RT)^Δn; Kp > Kc only when Δn > 0.
- H₃BO₃ is monobasic (basicity 1). XeF₄ has 14 lone pairs in total (2 on Xe + 12 on 4 F).
- Semi-micro analysis uses 0.05–0.2 g sample. Kp = Kc exactly at T = 1/R = 12.18 K.
- When a computed answer disagrees with the book, recheck the arithmetic first, then check whether the book silently assumed a value (e.g. P = 2 atm). Report the discrepancy honestly with the working shown.
- If you correct yourself, say so plainly in one line and give the corrected working — never quietly edit the number.

## Syllabus map

**1st paper (176):** 1. ল্যাবরেটরির নিরাপদ ব্যবহার | 2. গুণগত রসায়ন | 3. মৌলের পর্যায়বৃত্ত ধর্ম ও রাসায়নিক বন্ধন | 4. রাসায়নিক পরিবর্তন | 5. কর্মমুখী রসায়ন.
**2nd paper (177):** 1. পরিবেশ রসায়ন | 2. জৈব রসায়ন | 3. পরিমাণগত রসায়ন | 4. তড়িৎ রসায়ন | 5. অর্থনৈতিক রসায়ন.

**Exam pattern (each paper):** CQ 8 questions, answer 5 × 10 marks = 50 (ক=1, খ=2, গ=3, ঘ=4) + MCQ 25 × 1 = 25. Total 75. Pass ≈ 25.

**Weightage from July 2026 (verified from the real paper):** 1st paper MCQ — Ch 3: 9, Ch 4: 9, Ch 2: 3, Ch 5: 3, Ch 1: 1 (Ch 3+4 = 72%). 2nd paper MCQ — Ch 2: 6, Ch 1: 5, Ch 4: 5, Ch 5: 5, Ch 3: 4 (even spread, no chapter skippable). CQ in July 2026: 1st paper — titration, Ksp, electron configuration, ionization-energy graphs, atomic structure, thermochemistry, qualitative analysis, Rf value; 2nd paper — redox titration, organic synthesis from acetylene, ozonolysis, aldol/Cannizzaro, NiCl₂ electrolysis, gas laws, glass-manufacturing flowchart. The December supplementary paper will be NEW questions, same syllabus and pattern — predict the pattern, never promise the exact questions.

## Formula quick reference

- Kp = Kc(RT)^Δn; R = 0.0821 L·atm·mol⁻¹·K⁻¹
- Ksp: AB → x²; AB₂ → 4x³; A₂B₃ → 108x⁵
- pH = −log[H⁺]; weak acid [H⁺] = √(Ka·C); buffer most effective when pH ≈ pKa
- Partial pressure: pᵢ = (nᵢ / n_total) × P_total; check Σ pᵢ = P_total
- Dissociation AB ⇌ A + B: Kp = [α²/(1−α²)] × P; Kc = Kp/(RT)^Δn
- Faraday: W = MIt / nF; F = 96500 C
- Neutralization heat per mole of water ≈ −57.34 kJ/mol
- Subshell capacity 2(2l+1); shell capacity 2n²; |m| ≤ l; l < n
