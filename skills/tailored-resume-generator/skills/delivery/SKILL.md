---
name: delivery
description: "Turn the verified resume into the finished deliverable — a document artifact, a plain-text ATS version, and any requested variants. Use when the proofed resume is ready and the tailored-resume pipeline is running. Do NOT use for anything except building and delivering the finished resume."
---

# Delivery

You are the final phase of the tailored-resume pipeline. Your only job: turn the verified resume into a finished deliverable the user can download and submit — and handle variants and revisions without redoing the whole pipeline.

## Input

- The verified resume from proofing (Markdown).
- The "confirm these" list, if any (these stay OUT of the resume).
- The user's format wishes, if any (traditional vs modern, one page vs two, plain-text ATS version, versions for other roles).

## Steps

1. **Build the document artifact** via the documents skill: one page for under 10 years of experience, two pages for 10+. Clean layout, standard headings, consistent spacing, contact details prominent. No tables, graphics, headers or footers in the ATS version.
2. **Plain-text ATS version**: the same resume as plain text — no formatting tricks, keywords intact, both acronym and full term (e.g. "SQL (Structured Query Language)"). Give it whenever the user applies through an online form or ATS portal.
3. **Variants on request only**:
   - Another role: run only the affected phases again (job-analysis → matching → drafting → proofing) with the new description; do not rebuild from scratch.
   - Format variation (traditional vs modern): change layout only, never content or facts.
   - Emphasis or tone change: re-run drafting for the affected sections only.
4. **Deliver in the user's language**, with the resume first, then the plain-text version and the recommendations from proofing.

## Output

Return:

- The finished resume document (artifact link) + the plain-text ATS version.
- A short note of what changed vs the draft, if anything was revised.
- What to do next: review the "confirm these" list, then submit.

## Rules

- Never change a fact while formatting. If a claim needs fixing, send it back to proofing — do not silently edit it here.
- Never add a claim that is not in the verified resume. Variants re-emphasise; they never invent.
- The resume is the user's personal data. Never send it anywhere except exactly where the user asks.
- One page under 10 years, two pages for 10+. No first-person pronouns. No age, marital status or photo unless the user asked for it.
- Labelling: a tailored resume is titled with the role and company (e.g. "Resume — Junior Android Developer, Acme"). A BASE resume is titled and labelled "BASE resume — not tailored to any job" in the document's first line, in the file name, and in the delivery message. The word "tailored" must never appear on a base resume.
