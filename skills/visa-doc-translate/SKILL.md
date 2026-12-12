---
name: visa-doc-translate
description: "Translate visa supporting documents (bank, employment, income, retirement certificates; HEIC/PNG/JPG scans) into English via OCR and produce a bilingual PDF pairing each original page with its translation. Use when immigration paperwork needs an English translation — with privacy safeguards and certified-translation caveats."
---

# Visa Document Translation

Visa applications live or die on paperwork, and supporting documents — bank deposit certificates, employment letters, income and retirement certificates — often aren't in English. This skill produces a clean bilingual PDF: original page image alongside a faithful English translation, formatted so an officer can cross-check line by line.

## Before anything: privacy and validity

These documents contain account numbers, salaries, national IDs, and addresses. Treat them accordingly:

- **Process locally where possible.** OCR and PDF assembly on the user's machine. If a cloud OCR/translation service would see the document, name the service and get explicit consent first. Never upload to a service the user hasn't approved.
- **Don't retain or redistribute.** Work in a scratch location, deliver the PDF, and don't copy documents into shared folders, repos, or chat beyond what the user provided. Don't quote sensitive numbers back unnecessarily.
- **Certified translation caveat — state it up front.** Many embassies/consulates require translations by a certified/sworn translator, sometimes with a signed statement of accuracy, translator credentials, and contact details. An AI-produced translation is a draft aid, not a certified translation. Tell the user to check the specific consulate's requirements; if certification is required, this output can speed up a certified translator but doesn't replace one. Never label the output "certified" or fabricate a translator statement, signature, or stamp.

## Workflow

1. **Intake.** Confirm the files (HEIC/PNG/JPG/PDF), source language, and target format requirements if the consulate specifies any (page pairing, translator statement page, font size). Convert HEIC to PNG/JPG locally first.
2. **OCR.** Extract text with layout awareness (e.g. Tesseract with the right language pack, or a local vision model). Keep a per-page transcript to translate from; low-confidence regions (stamps, handwriting, seals) get flagged, not guessed.
3. **Translate faithfully.** Complete translation of all text — headings, table cells, footnotes, stamp text where legible. Preserve numbers, dates, names, and account identifiers exactly as printed; convert date *formats* only if unambiguous, and keep the original format visible in the pairing. Names: use the spelling from the passport/official ID if the user provides it, and note transliteration choices. Illegible passages are marked `[illegible]`; seals/stamps described as `[official seal]` with any readable text translated.
4. **Assemble the bilingual PDF.** For each document: original page image, then its translation page (or side-by-side if the consulate prefers), with matching document title and page numbering ("Document 2 of 4 — Employment Certificate, translation"). Keep the original image unaltered — no cropping out margins, stamps, or signatures; officers compare against it.
5. **Review pass.** Cross-check every number, date, and name in the translation against the original. These are the fields applications get refused over; a fluent paragraph with a transposed digit is worse than an awkward one that's exact.

## Formatting the translation

Mirror the original's structure: same headings, same table layout, same order of fields. A translation that rearranges content forces the officer to hunt; one that mirrors lets them verify at a glance. Include translator notes only for genuine ambiguities, bracketed and minimal.

## Example

Input: `bank-certificate.heic` (deposit certificate, non-English). Output PDF: page 1 original image; page 2 "Translation — Certificate of Bank Deposit" with account holder, account number (exact), balance figures (exact, currency named), issue date, bank name and branch, `[bank seal]` noted. Summary to user: fields verified, one stamp partially illegible and marked, reminder to confirm whether the consulate requires certified translation.

## Verification gate

- Every original page present, unaltered, paired with its translation.
- All numbers/dates/names cross-checked character-by-character against the original.
- Illegible or ambiguous items explicitly marked, none silently guessed.
- User told plainly: this is not a certified/sworn translation; consulate requirements govern.
- No document content sent to unapproved services; scratch copies cleaned up or their location reported.

## Pitfalls

- "Improving" the document: rounding balances, updating dates, fixing the bank's typos. Translation is faithful or it's misrepresentation.
- Translating only the "important" parts — partial translations get rejected.
- Guessing at stamps, signatures, or handwritten notes.
- Sending sensitive documents to a cloud service because it was the default OCR path.

## Deep reference

### Document types and their critical fields

| Document | Fields that must be exact |
|---|---|
| Bank deposit/balance certificate | account holder name, account number, balance + currency, certificate date, bank/branch, seal |
| Employment certificate | employee name, title, employer, start date, employment type, salary if stated, issuer signature/seal |
| Income certificate / tax proof | name, tax ID, income amount + period, issuing authority, date |
| Retirement/pension certificate | name, pension amount + frequency, start date, issuing body |
| Property/asset certificate | owner, asset identifier/address, value, registration details |
| Family/relationship certificate | names, relationships, dates of birth, registration number |
| Police clearance | name, ID number, result wording, validity dates, issuing authority |

Any field mismatch with the application form/passport is a refusal risk; flag discrepancies to the user (e.g. name spelling differs from passport) instead of silently harmonizing.

### OCR methods, in preference order

1. **Local OCR with language pack** (Tesseract `tessdata` for source language): private, free, adequate for clean printed certificates. Preprocess: deskew, upscale small text, binarize carefully (stamps/seals may vanish — keep the original image in the PDF regardless).
2. **Local vision model** (if available): better layout/table understanding, still private.
3. **Cloud OCR/translation APIs**: only with explicit user consent naming the service; document data leaves the machine — retention policies vary.
4. **Manual transcription** from the image by the agent reading it: for short documents, often most accurate; cross-check numbers twice.

HEIC conversion locally (`heif-convert`, ImageMagick with heic delegate, or OS tools) before OCR; preserve original resolution. Multi-page PDFs: render pages to images for pairing, keep page order and count identical.

### Translation conventions

- Names: passport spelling wins; if unavailable, consistent transliteration + note. Never translate name meanings.
- Dates: reproduce unambiguously (e.g. 05 March 2026); if original is ambiguous (05/03), translate as printed and flag ambiguity rather than guessing day/month order.
- Numbers/currency: digits exact, currency named in words/code (BDT, INR, CNY…), thousand separators preserved or normalized consistently — amounts in words and figures both translated where both appear; mismatch between them in the original gets flagged, not fixed.
- Seals/stamps/signatures: `[official seal]`, `[signature]`, with legible text within translated. Watermarks noted if they carry text.
- Addresses: transliterate, keep structure (village, PO, district) recognizable.
- Illegible: `[illegible]`; partially legible: `[partially legible: …]`. Guessing is misrepresentation.
- Translator notes: bracketed, minimal, only for genuine ambiguity (e.g. `[Translator note: term denotes …]`).

### PDF assembly detail

Page pairing: original page image full-page (margins preserved, not cropped), followed by translation page; or side-by-side landscape if consulate specifies. Header on translation pages: document title + "English translation" + page x of y + applicant name if required. Typography: clean serif/sans, 11–12pt, tables mirroring original layout. Embed fonts; PDF/A-ish compatibility; file size reasonable for upload portals (compress images to ~200–300 DPI equivalent, keep text selectable on translation pages). Filename: `ApplicantName_DocumentType_EN-translation.pdf` or consulate naming convention.

### Certified translation landscape (explain, don't impersonate)

Requirements vary by country/consulate: some accept applicant-provided translations with a signed accuracy statement; others require certified/sworn translators, notarization, or apostille chains. The deliverable here is an accurate draft + bilingual formatting. If a translator statement page is needed, provide a blank template structure for the actual translator to complete/sign — never fill in a fictitious translator name, credential, signature, or stamp. Advise checking the specific consulate/embassy checklist and, where certification is required, engaging a qualified translator early (turnaround times matter for appointment deadlines).

### Privacy handling detail

Scratch directory outside synced/shared folders where possible; no uploading to unapproved services; no quoting account numbers/IDs in chat summaries beyond confirming verification; deliver PDF to user-chosen location; report scratch file locations and offer cleanup; don't retain copies in memory/notes. If documents arrive via chat, treat the chat copy as already exposed to that platform and avoid spreading further.

### QA checklist

Every page paired · numbers/dates/names character-checked · seals/signatures noted · illegible marked · name spelling vs passport compared · amounts in words vs figures compared · PDF opens, text selectable, images legible at 100% · certified-translation caveat communicated · privacy steps followed and reported.
