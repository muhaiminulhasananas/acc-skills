---
name: customs-trade-compliance
description: Customs and trade compliance guidance — HS/HTS classification using GRI rules, entry documentation, Incoterms 2020, FTA qualification and duty optimization, denied-party screening, and penalty/audit response across US, EU, UK, and APAC. Use when classifying goods, preparing import/export paperwork, or assessing duty and compliance risk.
---

# Customs & Trade Compliance

Trade compliance sits at the intersection of importer, exporter, broker, forwarder, and government. Errors compound: a wrong classification distorts duty, FTA eligibility, and admissibility at once. This skill structures the analysis and flags where a licensed broker or trade counsel must decide — it informs, it does not replace them, and rules change: verify current tariff schedules and regulations for the jurisdiction and date in question.

## 1. Classification (HS/HTS)

Classification follows the General Rules of Interpretation (GRI), in order:

1. **GRI 1** — headings and section/chapter notes decide most goods. Start with the article's objective characteristics: material, function, form.
2. **GRI 2** — incomplete/unfinished goods and mixtures/composites of materials.
3. **GRI 3** — goods prima facie classifiable under two+ headings: most specific description → essential character → last heading in numerical order.
4. **GRI 4** — most akin goods (rarely reached).
5. **GRI 5** — cases/packing presented with goods.
6. **GRI 6** — subheading comparison, same principles at subheading level.

Working method: describe the good precisely (what it is, what it's made of, what it does, how it's presented), identify candidate headings, apply GRIs explicitly, and check binding rulings (e.g. US CBP CROSS, EU BTI) for like goods. Document the reasoning — in an audit, the file *is* the defense. The first 6 digits (HS) are international; digits beyond are national (US HTS 10, EU CN/TARIC) and duty rates attach there.

Red flags: classifying by intended use when the heading is material-based (or vice versa), copying a supplier's code without verification, "miscellaneous/other" headings chosen without eliminating specifics.

## 2. Valuation and documentation

- **Transaction value** (price paid/payable, with statutory additions: assists, royalties, packing, selling commissions) is the primary basis; related-party pricing must be supportable as arm's-length. Fallback methods apply in strict sequence when transaction value fails.
- **Core entry documents:** commercial invoice (seller/buyer, description, quantity, value, currency, Incoterm), packing list, transport document (B/L, AWB), certificate of origin where preference claimed, and product-specific permits/licenses (food, pharma, electronics, chemicals, dual-use).
- Invoice descriptions must match the classification story: vague descriptions ("parts", "samples", "gift") invite examination and penalties. Values must be real — undervaluation is fraud, not optimization.

## 3. Incoterms 2020

Incoterms allocate delivery, risk transfer, and cost — they are not law and must be incorporated into the contract with a named place. Choose deliberately:

- **EXW:** buyer takes nearly all risk/cost; problematic for export compliance control.
- **FCA/FOB:** seller delivers to carrier/port; FOB fits bulk sea freight, FCA fits containerized/multimodal.
- **CIF/CIP:** seller arranges freight (and insurance); risk still transfers at shipment — a frequent misunderstanding.
- **DAP/DDP:** seller delivers to destination; DDP puts import duty/tax on the seller — dangerous where the seller has no local presence or registration.

The Incoterm, valuation basis, and who acts as importer of record must tell one consistent story across invoice, entry, and contract.

## 4. Duty optimization (legitimate levers)

- **FTA preference:** qualify under rules of origin (wholly obtained, tariff shift, regional value content) — e.g. USMCA, EU agreements, RCEP. Origin is determined by production, not shipping route; transshipment doesn't confer origin. Keep origin documentation audit-ready for the full retention period.
- **Special programs:** FTZ/foreign-trade zones and bonded warehouses (deferral, inverted tariff), duty drawback on re-export, temporary importation (ATA carnet, TIB), de minimis thresholds (verify current limits — these change politically and often), first-sale valuation where applicable and documented.
- **Tariff engineering:** legitimately designing product/presentation to a lower-duty classification — real product change, fully disclosed; sham changes are evasion.

Every lever needs a paper trail proving eligibility *before* the claim, not reconstructed after an audit notice.

## 5. Restricted-party and export controls

Screen all parties (buyer, consignee, end user, intermediaries) against applicable lists (US SDN/Entity List, EU sanctions, UK OFSI, and local equivalents) before shipment, and re-screen on list updates for ongoing relationships. Assess export-control classification (e.g. ECCN) for controlled technology/dual-use goods; a license requirement overrides commercial urgency. A screening hit stops the transaction pending compliance review — fuzzy matches get documented disposition, never waved through.

## 6. Audits, notices, penalties

- **Respond within deadlines** (e.g. CBP CF-28 Request for Information, CF-29 Notice of Action); extensions are requested, not assumed.
- **Prior disclosure / voluntary self-disclosure** of discovered violations typically mitigates penalties substantially versus waiting to be caught — a counsel-led decision, made quickly.
- Penalty exposure scales with culpability (negligence → gross negligence → fraud) and duty loss; recordkeeping failures are penalized independently. Retain records for the jurisdiction's period (commonly 5 years; verify).
- Root-cause every finding: classification process, broker instructions, master data. Customs audits expand when the first answer reveals systemic issues.

## Escalate immediately when

Sanctions/denied-party hit; suspected undervaluation or false origin in the supply chain; seizure/detention; penalty notice; goods requiring licenses you don't hold; related-party valuation without transfer-pricing support. These go to trade counsel / licensed broker, with facts preserved and no speculative statements to authorities.

## Communication

Be precise with numbers (duty impact quantified per entry and annualized), explicit about jurisdiction and date ("US HTS as of…"), and clear about confidence: settled classification vs. arguable position needing a binding ruling. Templates for broker instructions should carry classification, valuation basis, origin claim, and Incoterm in one place so nothing is re-derived per shipment.

## Pitfalls

- Trusting supplier HS codes, old entries, or competitor codes without independent analysis.
- Claiming FTA preference without origin evidence on file.
- DDP terms without import registration; EXW without export-control visibility.
- Treating de minimis and tariff rates as permanent facts — verify at shipment time.
- Fixing entries quietly after discovering errors instead of assessing disclosure.

## Reference files

Load the reference that matches the sub-task; the main skill above is the map, these carry the depth.

- `references/classification-valuation-docs.md`
- `references/incoterms-fta-screening.md`
- `references/penalties-escalation-communication.md`
- `references/regional-duty-and-edge-cases.md`
