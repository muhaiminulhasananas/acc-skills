---
name: master-agreement-generator
description: Generate reproducible DRAFT master agreements (NDA, referral/sourcing fee, non-circumvention, master services) from one counsel-approved template plus a small JSON spec per counterparty, with role-selected clauses and a rolling schedule. Use when the same framework terms go to many counterparties and hand-edited copies have become the bottleneck. Drafting automation only — not legal advice.
---

# Master Agreement Generator

One template, one small spec per counterparty, one build step — so every draft is reproducible from tracked source and diffable, instead of a folder of hand-edited Word files drifting apart.

> **Not legal advice, and not an execution pipeline.** This skill automates drafting mechanics. Clause content must come from, and be reviewed by, a qualified lawyer for the relevant jurisdiction. Every generated document is labelled DRAFT. A successful build proves the file was generated — not that terms are complete, enforceable, authorised, or ready to send or sign. Preparing an execution copy is a separate, separately reviewed step.

## When this fits

- The same framework agreement goes to many counterparties with a few party-specific fields.
- Deals/entries are added over time under a schedule instead of re-papering each one.
- Signature placement needs a stable layout, so the document structure must not wander between copies.

If every deal is bespoke, a generator adds ceremony without value — negotiate the document directly with counsel.

## Components

### Template
A single Markdown file with `{{PLACEHOLDER}}` fields; everything party-specific is a placeholder, everything else is fixed counsel-approved text. Unresolved drafting choices stay as visible `[bracketed directives]` — filling placeholders never silently completes them. A minimal skeleton is in [references/template.example.md](references/template.example.md); replace its bracketed prompts with approved clauses before any real use.

### Spec
One JSON file per counterparty:

```json
{
  "file": "AcmeSupplier",
  "short": "Acme",
  "role": "supplier",
  "date": "2 September 2026",
  "legal": "Acme Compute Ltd",
  "jurisdiction": "a company registered in England and Wales",
  "address": "1 Example Street, London",
  "signer": "A. Person",
  "title": "Director",
  "email": "signer@example.com",
  "schedule": [["1", "2026-08-20", "Lot A", "introducer", "12 months", "standard"]]
}
```

Only `file`, `short`, and `role` are required for a draft; omitted party/signer fields render as blank lines to complete at review. `file` must be a plain filename (no path separators or traversal). Schedule rows are six text cells: number, date, protected party/lot, role, terms, fee. Omit `schedule` for a "no entries yet" row.

### Role clauses
`role` selects the standing-arrangement and fee wording from a small table in the build script (e.g. `buyer`: counterparty pays on introduced transactions; `supplier`: counterparty offers capacity and pays on introduced transactions; `mutual`: whoever closes with the other's introduction pays). Unknown roles fail the build rather than defaulting. The wording in the example script is illustrative placeholder text — counsel supplies the real clauses.

### Build
```bash
node scripts/build-agreement.js references/template.example.md specs/AcmeSupplier.json out/
```
Writes `out/<file> MASTER.md` headed with a DRAFT notice. The script ([scripts/build-agreement.js](scripts/build-agreement.js), dependency-free Node) validates the spec, rejects unsafe filenames, escapes schedule cells so pipes/markup in data can't break the table, and fails loudly on unknown placeholders left unfilled. Convert to DOCX/PDF with your usual tool (e.g. pandoc) in an environment you control, and inspect actual pagination before placing signature fields — layout shifts with fonts and renderers. Keep generated files out of version control; template + specs are the source.

## Adding schedule entries later

Only if the *executed* agreement expressly allows entries to be added by notice:

1. Confirm the proposed entry (party/lot, role, terms, fee, effective date) falls inside that notice authority. Anything outside it needs the agreement's amendment procedure — a notice cannot expand its own authority.
2. Get internal approval through your normal channel before sending anything contractual; keep margins, strategy, and other parties' economics out of the notice.
3. Send the dated notice through the channel the agreement authorises; record delivery evidence, effective date, and any objection under the agreement's actual terms (example periods in templates are not defaults).
4. Update the spec, rebuild, and file the rebuilt **draft** as a consolidated internal view referencing the executed version and the notice. The rebuild never replaces the signed agreement.

## Lawyer-review gate (mandatory)

- [ ] Template clauses approved by qualified counsel for the governing jurisdiction.
- [ ] Bracketed directives resolved by counsel, not by the generator or the model.
- [ ] Party legal names, jurisdiction/form, addresses, and signer authority verified against source documents.
- [ ] Commercial terms (fee basis, protection period, objection window) confirmed by the business owner.
- [ ] Execution copy prepared and reviewed separately from the draft; exact version to be signed is the version reviewed.
- [ ] No draft sent externally as if it were final; DRAFT labelling intact until the execution step.

## Pitfalls

- Treating a clean build as legal readiness.
- Hand-editing generated output (fix the template or spec and rebuild, or the next build reintroduces the error).
- Letting schedule-cell data inject Markdown/HTML into the document — escape it, as the script does.
- Copying example clause wording into a real agreement without counsel.
- Assuming a notice workflow exists because the template mentions one — authority comes from the executed agreement only.
- Storing specs with personal emails/addresses in a public repo; specs are business records, keep them access-controlled.

## Deep-dive references

- `references/spec-validation-and-schedule-a.md`
- `references/spec.example.json`
