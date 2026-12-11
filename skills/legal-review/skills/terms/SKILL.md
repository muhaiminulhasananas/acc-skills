---
name: legal-review-terms
description: Phase 8 of legal-review — draft or review Terms of Service for a website or app, with a plain-English summary after every section, GDPR and CCPA provisions, delivery-marketplace terms where they apply, and every assumption marked [VERIFY].
---

# Terms of Service (Legal Review, Phase 8)

Draft Terms of Service from scratch, or review existing Terms of Service clause by clause. The draft is a starting point for a lawyer to review — never a finished document ready to publish.

## Inputs

- Mode: DRAFT (no existing terms) or REVIEW (the user supplies existing Terms of Service as a file, pasted text, or URL).
- For DRAFT: the facts from step 1.
- For REVIEW: the full existing terms text, plus the user's position (operator of the service, or user of the service) — ask if unclear. Risk is read from the user's side.

## Steps

1. **Gather the facts — ask if any are missing, never guess:**
   - Company or app name, and what the service does.
   - User accounts: registration required, age limit, account sharing rules.
   - Payments: methods accepted, subscription or one-time, billing cycle, auto-renewal, free trial, refund policy.
   - User-generated content: can users post, upload, or create content.
   - API: does the service offer one, with keys and rate limits.
   - Third-party integrations: payment processors, analytics, maps, messaging, other services the product connects to.
   - Target audience and age limits: B2B, B2C, or both; minimum age.
   - Governing law and jurisdiction — **always ask**; never assume it. It decides enforceability.
   - Contact details: legal email, support email, mailing address for formal notices.
   - Marketplace or delivery app (first-class case): orders, riders or couriers, cash on delivery, delivery fees and time windows, refunds for undelivered or damaged goods, who bears loss for a failed delivery, shop and rider obligations.
2. **Draft mode — write every section that applies, in this order:** acceptance of terms; description of service; user accounts; payment terms; intellectual property rights; user-generated content; prohibited uses; API terms; delivery and marketplace terms (marketplace or delivery apps only — see step 3); privacy and data protection, with GDPR and CCPA subsections where they apply; disclaimers and liability limits; indemnification; termination; dispute resolution, with an arbitration opt-out where it applies; changes to terms; general provisions; contact information.
3. **Delivery and marketplace terms (optional section, first-class when it applies):** order placement and confirmation; pricing, delivery fees, and cash-on-delivery handling; delivery time windows and what happens when a delivery is late; rider and courier obligations; shop or seller obligations; refunds and replacements for undelivered, wrong, or damaged goods; who pays when an order is cancelled, by the customer, the shop, or the rider; dispute handling between customer, shop, and rider. Write this section only when the product is a marketplace or delivery app. A delivery startup is the clearest case for it.
4. **Plain-English summary after every section:** 2–4 sentences, honest and direct, Basecamp-style — what the section means in practice for a person reading it, not a restatement of the legal text. Every section carries one. The legal text stays in English; explain it in the user's language when the user asks, or when the user writes in Bengali — Bengali explanations, English terms text.
5. **Skip sections that do not apply, and say so:** no API section for a product with no API; no user-generated-content section when users cannot post; no payment section for a free product with no charges; no delivery section for a product that ships nothing. Record each skipped section with its reason in `skipped_sections`.
6. **Payment terms must be specific:** name the refund policy in full (days, pro-rated or full, conditions), the billing cycle, the auto-renewal notice, and the price-change notice period. Never write that refunds "may be available". If the user gives no refund policy, leave an explicit blank and list it in `open_items`.
7. **Privacy and data protection:** reference the Privacy Policy; summarise data practices in brief; GDPR subsection where EU users are served (legal basis for processing, data-subject rights: access, rectification, erasure, portability, restriction, objection; Data Protection Officer contact where one exists; right to complain to a supervisory authority; cross-border transfer disclosure); CCPA subsection where California residents are served (right to know, right to delete, right to opt out of sale of personal information, right to non-discrimination, "Do Not Sell My Personal Information" link requirement). Include a subsection only where it applies; state the basis for including or skipping it.
8. **Dispute resolution:** informal resolution first (30-day notice and negotiation period); arbitration clause with a 30-day opt-out from account creation where it applies; arbitration provider named only when the user names one; individual arbitration only with a class-action waiver stated clearly and conspicuously where it applies; small-claims-court exception. Governing law and venue come from the user, never from assumption.
9. **Mark every assumption with [VERIFY] and list all open items explicitly:** company name, address, jurisdiction, prices, refund policy, arbitration provider, age limit, contact emails — each unverified item carries `[VERIFY]` in the draft and appears in `open_items`. Never invent a company name, address, jurisdiction, price, or refund policy.
10. **Review mode — review existing Terms of Service clause by clause, reusing the risk-flagging style:**
    - Score every clause 1–10 (1–3 low, 4–6 medium, 7–10 high), judged from the user's side, against financial exposure, liability transfer, one-sided terms, unclear or ambiguous terms, missing protections, auto-renewal traps, and IP overreach.
    - For every clause scored 5+, quote the exact text, give the category, the score, a plain-English explanation, and a financial exposure estimate marked as an estimate.
    - Name what is missing: compare the terms against the section list in step 2 and list each absent section with urgency (CRITICAL / IMPORTANT / RECOMMENDED), why it matters in plain language, and a concrete scenario of what could go wrong.
    - Name what is one-sided: unilateral amendment, asymmetric termination, uncapped indemnification, liability cap below the amount the user paid, no refund path, no opt-out from arbitration.
    - Name what is unclear: undefined key terms, subjective standards, cross-references to sections that do not exist, external policies incorporated by reference that can change without notice.
    - Give a safety score (90–100 A+ Safe, 80–89 A Good, 70–79 B Fair, 60–69 C Caution, 40–59 D Risky, 0–39 F Dangerous), based on the scored clauses, with one line stating how it was reached. Scores are a reading aid; a lawyer gives verdicts.
    - End with the five fixes that matter most, in order.
11. **Deliver as a document** (documents skill): disclaimer at the top of the document, then the draft or the review. Put the key terms and the open items inline in chat with the delivery message. Do not write the document to a fixed filename in the working directory — the documents skill decides the save location and returns the path.

## Return contract

Return to the coordinator:

- `draft_path:` where the document was saved (documents skill return value).
- `key_terms:` governing law and jurisdiction, age limit, payment and refund policy, liability cap, termination rights, dispute resolution and arbitration opt-out, data-protection regimes that apply (GDPR / CCPA / none stated).
- `open_items:` every blank and every `[VERIFY]` item, listed explicitly — never silently blank.
- `skipped_sections:` each section left out, with the reason it does not apply.
- `notes:` anything the user should raise with a lawyer (one-sided clause found in review, jurisdiction with weak enforcement, missing liability cap, missing refund path, arbitration with no opt-out). For review mode, also include the safety score and the top five fixes.

## Rules

- Read, flag, summarise, and draft only. Never present as a lawyer. Never present a draft as ready to publish or sign. Never tell the user to sign or publish.
- Every output carries the disclaimer at the top, and ends with: a lawyer reviews it before publication or signing.
- Jurisdiction honesty: never assert a specific country's law as fact unless the user states it. Mark jurisdiction-dependent items `[VERIFY]` and tell the user a lawyer in that jurisdiction reviews the terms before publication.
- Never invent a company name, address, jurisdiction, price, or refund policy — ask, or leave an explicit blank and list it in `open_items`.
- Never inflate risk in review mode. If a clause is fine, say so. Do not manufacture danger to look thorough.
- Never present an estimate or a score as a legal verdict. Scores are a reading aid; a lawyer gives verdicts.
- The ToS text stays in English. Explanations follow the user's language: a Bengali user gets Bengali explanations.
