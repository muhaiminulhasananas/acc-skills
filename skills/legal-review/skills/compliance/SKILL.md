---
name: legal-review-compliance
description: Phase 11 of legal-review — audit a website or app for compliance gaps across GDPR, CCPA/CPRA, ADA/WCAG, PCI-DSS, CAN-SPAM, COPPA, SOC 2, app-store rules, and local payment flows, then score each framework, rank every failed check by priority, and hand back a dated remediation roadmap.
---

# Compliance Gap Analysis (Legal Review, Phase 11)

Scan the public signals of a website or app, framework by framework, and report the gaps with scores, priorities, and a dated fix list. This is a surface-level reading aid, not a legal audit.

## Inputs

- The website URL, or the app name + store listing URL (Google Play / App Store) + APK or app link where available.
- The pages to scan: homepage, privacy policy, terms, cookie policy where separate, trust/security page, footer, checkout/payment screens, signup forms.
- The audience and the data flows: serves EU/EEA users? Serves California users? Children under 13 use it? Collects personal data, cookies, emails, payments? B2B SaaS? If an answer is unknown, record it as unknown — never guess it.

## Steps

1. **Detect what the site or app does first.** Scan the homepage, footer, signup forms, and checkout flow, then record one row per detection. Audit a framework when its trigger is present, and record the reason when it is absent.

| Detection | Framework triggered |
|---|---|
| Collects personal data (name, email, phone, location, device ID) | GDPR, CCPA/CPRA |
| Uses cookies or tracking (analytics, ads, pixels) | GDPR (ePrivacy), CCPA/CPRA |
| Processes card payments | PCI-DSS |
| Collects email addresses or sends marketing email | CAN-SPAM |
| Directed at children under 13, or knowingly collects their data | COPPA |
| B2B SaaS product processing customer data | SOC 2 |
| Has a website or app (any) | ADA/WCAG |
| Serves EU/EEA users | GDPR |
| Serves California users | CCPA/CPRA |
| Health-related data | HIPAA — flag for a lawyer, do not audit here |
| Financial data | GLBA — flag for a lawyer, do not audit here |
| Listed on Google Play or the App Store | App-store checklist (step 2, block H) |
| Takes bKash, Nagad, bank transfer, or cash on delivery | Local payments block (step 2, block I) |

2. **Audit each applicable framework check by check.** Use one status per check: Pass (evidence shows the requirement is met), Fail (evidence shows it is not met), Warning (partly met, or could not be verified), N/A (framework or check does not apply). For every check, quote the exact evidence — page URL + policy line, or the words "not found" with the pages searched. A check with no evidence is Warning, never Pass.

### A. GDPR (General Data Protection Regulation)

| # | Check | Look for | Evidence |
|---|---|---|---|
| G1 | Cookie consent banner | Banner shown before non-essential cookies load, with accept and reject options; no pre-checked boxes | |
| G2 | Granular cookie control | User can pick cookie categories (essential, analytics, marketing) one by one | |
| G3 | Privacy policy exists | Policy linked from footer or banner, page loads | |
| G4 | Legal basis stated | Policy states the legal basis per processing activity (consent, legitimate interest, contractual necessity, legal obligation) | |
| G5 | Data subject rights | Policy describes access, rectification, erasure, portability, restriction, objection | |
| G6 | Right to erasure process | Clear instructions or a mechanism to request deletion | |
| G7 | Data portability | Process described for receiving data in a portable format | |
| G8 | DPO contact | Data Protection Officer contact given (where large-scale processing applies) | |
| G9 | International transfer disclosure | Where data leaves the EEA, the safeguards used (SCCs, adequacy decisions) are disclosed | |
| G10 | Breach notification procedure | Policy or security page mentions breach notification to the supervisory authority | |
| G11 | Data processing records | Evidence of processing records (rarely visible on a website — mark Warning with this note where absent) | |
| G12 | Consent withdrawal | Mechanism to withdraw consent, as easy as giving it | |
| G13 | Children's data | Where applicable, age verification or parental consent mechanisms | |
| G14 | Third-party disclosures | Every third party receiving data is named or categorised in the policy | |

### B. CCPA/CPRA (California Consumer Privacy Act / California Privacy Rights Act)

| # | Check | Look for | Evidence |
|---|---|---|---|
| C1 | "Do Not Sell or Share" link | Visible footer link with that exact wording | |
| C2 | CCPA section in privacy policy | California-specific section with CCPA rights | |
| C3 | Categories of personal information collected | Policy lists the categories collected in the past 12 months | |
| C4 | Purpose per category | Business purpose stated for each category | |
| C5 | Consumer rights described | Right to know, delete, opt out, non-discrimination, correct, limit sensitive personal information use | |
| C6 | Request submission methods | At least two methods (web form, email, phone) | |
| C7 | Response timeline | Policy states the 45-day response timeline | |
| C8 | Financial incentive disclosures | Where loyalty or data-for-discount schemes exist, disclosures are present | |
| C9 | Third-party sharing disclosures | Categories of third parties with whom personal information is shared or sold | |
| C10 | Retention periods | Retention period or criteria disclosed per category | |

### C. ADA / WCAG accessibility

| # | Check | Look for | Evidence |
|---|---|---|---|
| A1 | Alt text on images | Images carry descriptive alt text, not empty text or a filename | |
| A2 | Heading structure | Heading order runs H1, H2, H3 with no skipped levels | |
| A3 | Colour contrast | Normal text meets 4.5:1, large text meets 3:1 against its background | |
| A4 | Keyboard navigation | Interactive elements are reachable and operable by keyboard, with visible focus | |
| A5 | Form labels | Every form input has an associated label or aria-label | |
| A6 | Link text | Links use descriptive text, not "click here" or "read more" without context | |
| A7 | Language attribute | HTML element carries a `lang` attribute | |
| A8 | Responsive design | Site stays usable at 200% zoom and on a mobile screen | |
| A9 | Video captions | Video content carries captions or a transcript | |
| A10 | Accessibility statement | Site carries an accessibility statement or policy page | |

### D. PCI-DSS (Payment Card Industry Data Security Standard)

| # | Check | Look for | Evidence |
|---|---|---|---|
| P1 | HTTPS everywhere | HTTPS on every page, above all payment pages; no mixed content | |
| P2 | Hosted payment fields | Payment form uses iframes from a PCI-compliant processor (Stripe Elements, PayPal hosted fields, Braintree Drop-in), not raw card inputs | |
| P3 | No card data in URLs | Card numbers never appear in URL parameters or GET requests | |
| P4 | Security page | Trust/security page mentions PCI compliance or security certifications | |
| P5 | Secure payment badges | PCI or security badges shown near checkout | |
| P6 | Third-party processor identified | Payment processor named (Stripe, PayPal, Square, and so on) — this points to SAQ-A offloading | |

### E. CAN-SPAM

| # | Check | Look for | Evidence |
|---|---|---|---|
| S1 | Unsubscribe mechanism | Signup mentions the ability to unsubscribe | |
| S2 | Physical address | Footer or policy gives a physical mailing address | |
| S3 | Clear sender identity | Business name is shown on the site | |
| S4 | No pre-checked consent | Email signup boxes are not pre-checked | |
| S5 | Privacy policy email section | Policy describes email practices and the opt-out process | |

### F. COPPA (Children's Online Privacy Protection Act)

| # | Check | Look for | Evidence |
|---|---|---|---|
| K1 | Age gate | Age verification runs before data collection | |
| K2 | Parental consent | Verifiable parental consent mechanism where children's data is collected | |
| K3 | Children's privacy policy | Separate children's privacy section or policy | |
| K4 | Limited data collection | Data collected from children is limited to what the service requires | |
| K5 | No behavioural advertising | No targeted advertising directed at children | |

### G. SOC 2 (Service Organization Control Type 2)

| # | Check | Look for | Evidence |
|---|---|---|---|
| T1 | Trust/security page | Dedicated trust centre or security page exists | |
| T2 | SOC 2 mention | Explicit mention of SOC 2 Type I or Type II certification | |
| T3 | Security practices described | Encryption, access control, monitoring, incident response described | |
| T4 | Uptime/SLA information | Status page or uptime guarantees published | |
| T5 | Subprocessor list | List of subprocessors or third-party services disclosed | |
| T6 | DPA available | Data Processing Agreement or Addendum available for customers | |
| T7 | Certifications displayed | SOC 2, ISO 27001, or GDPR badges or certification mentions | |

### H. App-store checklist (Google Play / App Store)

| # | Check | Look for | Evidence |
|---|---|---|---|
| AP1 | Privacy policy link present | Store listing links a privacy policy, and the link opens | |
| AP2 | Data-safety section matches collection | Data-safety / privacy-label section lists the same data the app collects in practice (data types, purposes, sharing) | |
| AP3 | Permissions declared match permissions used | Permissions declared in the listing match the permissions the app requests at runtime | |
| AP4 | Target-age rating matches audience | Content rating / target-age range matches the app content and its real audience, including children where they use it | |
| AP5 | Policy link inside the app | Privacy policy is reachable from inside the app, not from the store listing alone | |

Store rejection is a launch-blocker: a Fail on AP1, AP2, or AP4 is Critical (step 4).

### I. Local payments — bKash, Nagad, bank transfer, cash on delivery [VERIFY]

Every item in this block carries [VERIFY]: check it against the payment provider's own published rules in this run and cite the source page. Never assert a provider rule from memory.

| # | Check | Look for | Evidence |
|---|---|---|---|
| LP1 | Payment method named | Each payment method offered is named before the user pays [VERIFY] | |
| LP2 | Fees and charges disclosed | Fees, delivery charges, and the total amount are shown before payment [VERIFY] | |
| LP3 | Refund and cancellation terms stated | Refund, cancellation, and failed-payment handling are stated before payment [VERIFY] | |
| LP4 | No card or PIN collected in-app | The app never asks for card numbers, PINs, or OTPs inside its own screens; payment runs in the provider's flow [VERIFY] | |
| LP5 | Cash-on-delivery terms stated | Where COD is offered, the COD fee, payment-on-delivery steps, and return handling are stated [VERIFY] | |

3. **Score each framework, then the whole site or app.** Pass earns full points, Warning earns half, Fail earns zero, N/A is excluded from the count. Framework score = (points earned / points possible) × 100. Grade scale: A 90–100, B 75–89, C 60–74, D 40–59, F 0–39.

Weight the overall score across the frameworks that apply, with this weighting:

| Framework | Weight | Why this weight |
|---|---|---|
| GDPR | 25% | Covers the broadest set of users and carries the heaviest enforcement exposure where EU users are served |
| CCPA/CPRA | 20% | Covers a large user base with statutory rights and class-action exposure where California users are served |
| PCI-DSS | 20% | A payment breach carries direct liability and loss of card processing |
| ADA/WCAG | 15% | Applies to every site and app, with lawsuit and regulator enforcement exposure |
| CAN-SPAM | 10% | Narrower scope (email alone) with per-violation exposure |
| COPPA | 10% | Narrower scope (children alone) with regulator enforcement exposure |
| App-store checklist | 10% of the total; the other applicable weights rescale to the remaining 90% | Store rejection blocks launch outright for an app, so it shares weight with the frameworks it overlaps |
| SOC 2 | Bonus, reported separately | Absence carries no penalty, but certification is a competitive signal for B2B buyers |
| Local payments | Reported separately, unscored | Provider rules were marked [VERIFY] and cannot be scored from visible signals alone |

Renormalise the weights over the frameworks that apply: divide each applicable framework weight by the sum of applicable weights, so the total stays 100%. Where the app-store checklist does not apply, GDPR and CCPA/CPRA combined weight stays 45% of the total. SOC 2 and local payments never enter the overall score. State the weights used in the scorecard, and state which frameworks were excluded and why.

4. **Classify every failed check by priority.** Give each failed check: current state (what was found or not found, with evidence), what the rule requires, risk, fix (concrete steps), and estimated effort (Low / Medium / High, with a day count where it can be estimated).

| Priority | Criteria | Fix window |
|---|---|---|
| Critical | Active legal exposure — enforcement, lawsuit, payment suspension, or store rejection can follow now | Fix now, before launch or before the next release |
| High | Significant gap with clear exposure | Fix within 30 days |
| Medium | Important gap, no immediate enforcement trigger visible | Fix within 90 days |
| Low | Best practice, no direct exposure visible | Fix when the next release allows it |

5. **Build the remediation roadmap** as a checklist, grouped by window:

- **Week 1 (Critical):** one checkbox per Critical fix, each naming the check ID and the owner where known.
- **Month 1 (High priority):** one checkbox per High fix.
- **Quarter 1 (Medium priority):** one checkbox per Medium fix.
- **Ongoing (Best practices):** one checkbox per Low fix, plus a repeat-scan date (re-run this phase after the Week 1 fixes land, then every quarter).

6. **Deliver.** Build the full report as a document with the documents skill, with the disclaimer at the top of the document. In chat, show the scorecard and the top 3 critical issues inline, then link the document. Never use a fixed filename in the working directory. Where a Critical gap is a missing privacy policy or missing terms, point the user at Phase 9 (privacy) and Phase 8 (terms) to generate the missing documents — name the phases, do not re-draft documents here.

## Return contract

Return to the coordinator:

- `scorecard:` one row per applicable framework (score, grade, Pass/Fail/Warning/N/A counts) + overall weighted score and grade + weights used + frameworks excluded with reasons.
- `critical:` the top 3 critical issues inline (check ID, framework, one-line explanation each), then the full Critical / High / Medium / Low lists, each failed check with current state, what the rule requires, risk, fix, and estimated effort.
- `roadmap:` the Week 1 / Month 1 / Quarter 1 / Ongoing checklist.
- `limitations:` the limits from the Rules below, restated in the report.
- `next_steps:` Phase 9 (privacy) and Phase 8 (terms) where a missing document caused a Critical gap; re-scan date; lawyer confirmation.

## Rules

- Read, flag, summarize — never advise as a lawyer. Never present a score as a legal verdict, and never present this scan as evidence of compliance or non-compliance. Never tell the user to publish, launch, or sign.
- Every output carries the disclaimer at the top and ends with: confirm everything with a lawyer before acting on it.
- Never invent a check result. A check that could not be verified is Warning, never Pass. Quote the evidence for every Pass and Fail; write "not found" with the pages searched for every Fail.
- Never state a fine amount or penalty as fact unless it was verified in this run and the source is cited beside it; otherwise mark it [VERIFY].
- State the limits in every report:
  - Surface-level scan of public signals alone; backend handling, internal policies, and employee training were not assessed.
  - Accessibility checks are surface-level; a full WCAG 2.1 AA audit requires automated tooling plus manual testing.
  - PCI-DSS cannot be fully verified from visible signals; full verification requires a Qualified Security Assessor or a Self-Assessment Questionnaire.
  - SOC 2 cannot be verified without the audit report.
  - This is not a legal audit and is not evidence of compliance or non-compliance.
- Local payment items are always marked [VERIFY] against the provider's own rules, with the source cited.
- Explain in the user's language. A Bengali user gets Bengali explanations; English framework names, check names, and quotes stay English.
- Keep the scorecard and the top 3 critical issues in chat, with the full report in the document — never the full report in chat alone.
