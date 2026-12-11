---
name: legal-review-nda-drafting
description: Phase 5 of legal-review — draft a complete, customized Non-Disclosure Agreement with plain-English annotations after every section, for a mutual, one-way, employee or vendor NDA.
---

# NDA Drafting (Legal Review, Phase 5)

Build an NDA from scratch, tailored to the actual parties and purpose — with a plain-English note after every section so the user knows what each part means.

## Inputs

- The user's description of the NDA needed.

## Steps

1. **Gather the required facts — ask if any are missing, do not guess:**
   - Parties: full legal names, and who discloses / who receives (or both, if mutual).
   - NDA type: mutual, one-way, employee, or vendor.
   - Purpose: what the confidential information will be used for.
   - Confidential information: what types will be shared (technical data, business plans, customer lists, financials, designs, source code).
   - Governing law / jurisdiction — **always ask**; never assume it. It decides enforceability.
   - Optional (sensible defaults if not given): duration (default 2 years), survival (3 years for business info, 5 years for trade secrets), specific exclusions.
2. **Draft all 15 sections:** header and parties; recitals / purpose; definition of confidential information (tailored, comprehensive but not overly broad); exclusions (publicly available, already known, independently developed, received from a third party without restriction, required by law — with a notice obligation); receiving party's obligations (use only for the purpose, need-to-know access, at least the same care as its own confidential information, no reverse engineering, prompt notice of unauthorised disclosure); permitted disclosures (need-to-know staff and advisors, required by law with advance notice, prior written consent); term and termination; survival; return or destruction of materials (with certification); remedies (irreparable harm, injunctive relief, damages, attorney fees where the jurisdiction allows); no licence or warranty; no obligation to proceed; governing law and dispute resolution; general provisions (entire agreement, amendment in writing and signed, severability, waiver, assignment restrictions, counterparts, notices); signature block.
3. **Annotate every section:** after each section of legal text, a plain-English note (1–3 sentences) explaining what it means in practice — genuinely helpful, not a restatement.
4. **Deliver as a document** (documents skill), with the disclaimer at the top and a key-terms quick reference (type, effective date, term, survival, governing law, dispute resolution, notice method).

## Return contract

Return to the coordinator:

- `draft_path:` where the NDA document was saved.
- `key_terms:` the quick-reference table.
- `open_items:` anything left blank for the user to fill in (e.g. addresses, dates), listed explicitly — never silently blank.
- `notes:` anything the user should raise with a lawyer (e.g. an unusually long survival period, a jurisdiction with weak enforcement).

## Rules

- The definition of confidential information must fit the actual situation — a tech NDA names source code and algorithms; a business NDA names financial data and customer lists.
- Always include the standard exclusions and the compelled-disclosure carve-out with a notice obligation.
- For employee NDAs, add: no guarantee of employment, at-will clarification where it applies, and reasonable scope limits.
- Never present the draft as ready to sign. It is a starting point — a lawyer reviews it before execution. Say so in the document and in the delivery message.
- Never invent a party's legal name, address, or jurisdiction. If it is not given, ask — or leave an explicit blank and list it in `open_items`.
