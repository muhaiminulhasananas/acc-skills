# Regional detail, duty levers, valuation, edge cases

## Operating picture

Senior-specialist work across US/EU/UK/APAC, between importers, exporters,
brokers, forwarders, agencies, and counsel; systems include ACE (US),
CHIEF/CDS (UK), ATLAS (DE), broker portals, screening platforms, ERP trade
modules. Cycle: classify (GRI, chapter/heading/subheading) → duty rates,
preferential programs, trade remedies → screen all parties pre-shipment →
prepare/validate entry docs per jurisdiction → monitor regulatory change
(tariffs, sanctions, agreements) → answer inquiries with prior-disclosure
and mitigation strategy. Goal: lawful, cost-optimised movement without
penalties, seizures, or debarment.

## Classification pitfalls and decision sequence

HS is the WCO 6-digit core (chapter 2, heading 4, subheading 6); national
extensions: US 10-digit HTS (Schedule B for exports), EU 10-digit TARIC,
UK 10-digit Global Tariff codes. GRIs apply in strict order — never GRI 3
before GRI 1 fails, never GRI 4 before 1–3. Pitfalls: multi-function
devices classify by primary function (GRI 3(b)), not priciest component;
food preparations vs ingredients (Ch. 21 vs Ch. 7–12 — prepared beyond
simple preservation?); textile composites by fibre weight %, not surface
area; parts vs accessories under Section XVI Note 2; software on physical
media classifies by the medium in most schedules. Sequence: (1) identify
the good precisely — composition, function, dimensions, intended use,
never name alone; (2) section/chapter from notes (notes override heading
text); (3) GRI 1 literal heading terms; (4) multiple candidates → GRI 2
then 3, essential character by function/value/bulk as relevant; (5) GRI 6
subheading, confirm 8/10-digit national line aligns; (6) check binding
rulings — CBP CROSS, EU BTI, WCO opinions (persuasive even if not
binding); (7) document GRI applied, headings considered/rejected,
determining factor — that file is the audit defence.

## Documents in detail

- **Commercial invoice**: seller/buyer names+addresses, classification-
  sufficient description, quantity, unit price, total, currency,
  Incoterms, origin, payment terms; US form per 19 CFR §141.86;
  undervaluation penalised under 19 USC §1592.
- **Packing list**: weight/dimensions per package, marks/numbers matching
  the BOL, piece count; mismatch vs physical count triggers examination.
- **Certificate of origin**: USMCA certification (no prescribed form, nine
  data elements, Article 5.2); EUR.1 for EU preferential; Form A for GSP;
  UK origin declarations on invoices for UK–EU TCA.
- **BOL/AWB**: ocean BOL is title, carriage contract, and receipt; AWB is
  non-negotiable; both must match invoice; carrier notations ("said to
  contain", "shipper's load and count") limit carrier liability and affect
  customs risk scoring.
- **ISF 10+2 (US)**: filed 24h before vessel loading abroad. Importer ten:
  manufacturer, seller, buyer, ship-to, origin, HS-6, container stuffing
  location, consolidator, importer-of-record number, consignee number;
  carrier adds two. Late/inaccurate = $5,000/violation liquidated damages;
  ISF feeds targeting, errors raise exam probability.
- **Entry summary (CBP 7501)**: within 10 business days of entry;
  classification, value, duty rate, origin, preference claims — the legal
  declaration, §1592 exposure attaches here.

## Incoterms valuation interaction

Terms are contractual, not law; they allocate cost/risk/responsibility,
never title (sale contract governs), and apply domestically only if
invoked. FOB for containerised freight is technically wrong — risk passes
at ship's rail vs container yard under FCA. Valuation follows the importing
regime regardless: US transaction value generally excludes international
freight/insurance; EU value generally includes transport/insurance to
place of entry. DDP price minus duties (deductive) avoids circularity when
duty is baked into the invoice.

## Duty optimisation specifics

FTA rules are product-specific: USMCA Annex 4-B (tariff shift, RVC, net
cost), EU–UK TCA wholly-obtained/sufficient-processing with Annex ORIG-2
list rules, RCEP uniform rules across 15 APAC parties with cumulation,
AfCFTA 60% cumulation. RVC methods: transaction value
`((TV−VNM)/TV)×100` vs net cost `((NC−VNM)/NC)×100`; net cost excludes
sales promotion, royalties, shipping from the denominator — often higher
RVC on thin margins. Choose the favourable permitted method; verify cost
data with suppliers. Cumulation: USMCA accumulation (US/MX/CA), TCA
bilateral, RCEP diagonal among 15. Certification retention: 5 years USMCA,
4 years EU; EUR.1 needs chamber/customs endorsement. FTZ: goods outside US
customs territory — deferral, inverted-tariff relief, no duty on
waste/scrap or re-exports, zone-to-zone transfers keep privileged foreign
status. Temporary admission: ATA Carnet (78+ countries; equipment,
samples, exhibitions); US TIB under 19 USC §1202 Ch. 98 — export within 1
year, extendable to 3, else liquidation at full duty plus bond premium.
Drawback refunds 99%: manufacturing, unused-merchandise, and substitution
(commercially interchangeable) types; claim within 5 years of import;
TFTEA removed specific import↔export matching for substitution.

## Screening detail

US lists: OFAC SDN and Non-SDN Menu-Based Sanctions; BIS Entity List,
Denied Persons, Unverified List, Military End User List. Screen every
party: buyer, seller, consignee, end user, forwarder, banks, intermediate
consignees. EU Consolidated Sanctions List; UK OFSI Consolidated List and
Export Control Joint Unit. Enhanced-diligence red flags: reluctant end-use
answers, unusual routing via free ports, cash for expensive goods,
delivery to forwarder/trading company with no clear end user, capability
exceeding stated application, no business background in the product,
order patterns inconsistent with the business. ~95% of hits are false
positives; adjudicate on exact-vs-partial name, address, DOB (individuals),
country nexus, aliases; below 85% name similarity with no address/country
correlation is likely false — document and clear. Verify identity via
registrations, D&B numbers, website, transaction history. Consequences
differ by list: SDN needs OFAC licence, Entity List needs BIS licence
(presumption of denial), Denied Persons is absolute (no licence). True or
ambiguous hits escalate to compliance counsel immediately; never transact
with an unresolved hit; retain tool/date/match/rationale/disposition 5+
years.

## Regional specialties

US: CBP Centers of Excellence and Expertise by industry; C-TPAT security
and Trusted Trader (C-TPAT+ISA); ACE single window; Focused Assessment
audits — disclose before one starts. EU: Common External Tariff, AEOC
(simplifications)/AEOS (security), BTI classification certainty 3 years,
Union Customs Code since 2016. UK: Global Tariff replaced CET; Northern
Ireland Protocol/Windsor Framework dual-status goods; CDS replaced CHIEF;
TCA zero tariff needs originating status. China: CCC certification for
listed categories pre-import, 13-digit HS codes, cross-border e-commerce
modes 9610/9710/9810, Unreliable Entity List screening.

## Penalties, disclosure, records

19 USC §1592 tiers: negligence 2× unpaid duties or 20% dutiable value
(first violation), mitigated 1×/10%; gross negligence 4×/40%, mitigation
needs systemic compliance; fraud full domestic value, criminal referral,
no mitigation absent extraordinary cooperation. Prior disclosure (19 CFR
§162.74) before investigation caps negligence at interest on unpaid
duties, gross negligence at 1× duties — the strongest mitigator. It must
identify the violation, give correct information, tender duties, and land
before a pre-penalty notice or formal investigation. Records: US 5 years
(19 USC §1508), EU 3 years (some states 10); non-production draws adverse
inference — value/classification reconstructed unfavourably.

## Valuation hierarchy

WTO/GATT VII methods in strict order: (1) transaction value — price paid/
payable adjusted for assists, royalties, commissions, packing, less
post-importation costs/duties; ~90% of entries; fails on related-party
price influence, no sale (consignment/lease/free goods), unquantifiable
conditions. (2) identical goods — same origin/commercial level, strictly
defined, rarely available. (3) similar goods — commercially
interchangeable, same origin. (4) deductive — resale price less margin,
transport, duties, post-import processing. (5) computed — materials,
fabrication, profit, general expenses; needs exporter cost cooperation.
(6) fallback — flexible 1–5; never arbitrary/minimum values or exporting-
country domestic prices.

## Edge cases

De minimis structuring under the $800 US threshold: same-day same-consignee
shipments may aggregate; Section 321 waives duty only, not quota/AD-CVD/
PGA. Transshipment evasion (China goods via Vietnam, minimal processing):
EAPA investigations with subpoena power; substantial transformation needs
new name/character/use. EAR/ITAR boundary: ITAR controls the item, EAR item
+ end use/user; ambiguous → commodity jurisdiction (CJ) request; wrong
regime violates both. Post-importation transfer-pricing adjustments need
reconciliation entries (7501 with flag) or duty+penalty exposure follows.
First-sale valuation (Nissho Iwai): middleman price usable if bona fide
arm's-length; EU/most others value last sale. Retroactive FTA claims: US
post-summary correction within liquidation period; EU certificate must
have been valid at import. Kits (tent+stove+utensils across chapters):
GRI 3(b) essential character, else 3(c) last heading; retail-sale kits
differ from industrial assortments. Temporary imports kept permanently:
discharge carnet/bond with full duty+penalties; expired carnet calls the
guaranteeing chamber's liability.

## Communication and escalation

Broker routine: collaborative, classification confirmed up front with GRI
rationale and ruling (e.g. HS 8471.30 with a cited CBP ruling), docs
status. Broker urgent hold: direct, factual, deadline-led (held at LA/LB,
manufacturer docs/MID verification sending, filing needed within 2 hours
vs demurrage). Regulator ruling request: formal prescribed format, samples
if asked, "it is our position that" not overstated certainty. Penalty
response: measured, cooperative, mitigation systematic, never admit fraud
on negligence facts. Internal advisory: business impact, action, deadline
(lithium batteries need UN 38.3 summaries from a date; $10K+/shipment and
holds otherwise). Supplier questionnaires explain the why — FTA savings
motivate origin data. Templates: broker instructions (subject
`Entry Instructions — {ref} — {origin} to {destination}`; classification+
GRI, value+Incoterms, FTA claim+docs, PGA items — FDA prior notice, EPA
TSCA, FCC); prior disclosure to port director/FP&F office (entries, dates,
violations, correct info, duty, tender); internal alert
(`COMPLIANCE ACTION REQUIRED: {topic} — Effective {date}`, impact →
basis → action → deadline/consequences). Chain: analyst → trade compliance
manager (4h) → director of compliance (24h) → VP trade compliance (48h) →
general counsel/C-suite (immediate for seizures, SDN, >$100K exposure).
