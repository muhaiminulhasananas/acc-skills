---
name: legal-review-privacy
description: Phase 9 of legal-review — generate or review a privacy policy for a website or app from detected or user-stated data practices only, with a detection summary, intensity classification, rights sections, retention and sharing tables, and a cookie-consent banner recommendation.
---

# Privacy Policy (Legal Review, Phase 9)

Generate a new privacy policy, or review an existing one, from evidence only: what the site or app collects, what the user states, and what a live scan detects. Write the policy in plain English, not dense legalese.

Play Store rule that decides priority: Google Play requires a privacy policy for EVERY app, including apps that collect no personal data. For an Android app, a missing policy blocks launch.

## Inputs

- Mode: draft a new policy, or review an existing policy (supply the policy text or file).
- Website or app name and URL; for an app, the Play Store listing link if published.
- What personal data is collected: account data, name, email, phone, address, location, payment info, device identifiers, usage data.
- How it is collected: forms, analytics tools, SDKs, payment processors, social login, maps, chat widgets.
- Who it is shared with: named third parties, with the purpose for each.
- Retention periods per data type.
- Security measures in place.
- Contact email and postal address; DPO name and email if one exists.
- Whether children use the website or app, and the age range if they do.
- Governing law / jurisdiction — ALWAYS ask; never assume it.

## Steps

1. **Gather facts — ask if any are missing, never guess.** Collect every item under Inputs. If the user cannot state a fact, leave an explicit blank in the draft and list it in `open_items`. Never invent a data practice, a third party, a retention period, or a contact detail.
2. **Scan a live URL if one is given.** Use `browser.open` on the URL and record found vs not found for each signal below. Record the scan date and the exact URL scanned. A signal not found means "not detected on the scanned page", not "not collected".
   - Cookies and tracking: first-party cookies, third-party cookies, Google Analytics (`gtag`, `G-`, `UA-`), Google Tag Manager (`GTM-`), Meta Pixel (`fbq`), Mixpanel, Segment, Hotjar, Amplitude, Heap, Plausible, Fathom, tracking pixels, fingerprinting scripts, local storage use.
   - Forms: email, name, phone, address, file upload, free-text input, account registration.
   - Payments: Stripe, PayPal, Square, Braintree, Adyen, credit-card fields, billing address, subscription indicators.
   - Third-party scripts and services: social embeds (Facebook, X, Instagram, YouTube, TikTok), social login (Google, Facebook, Apple, GitHub), chat widgets (Intercom, Drift, Zendesk, Crisp), CRM (HubSpot, Salesforce), email services (Mailchimp, SendGrid, ConvertKit, Klaviyo), advertising scripts, reCAPTCHA / hCaptcha, map embeds (Google Maps, Mapbox), video embeds (YouTube, Vimeo), font loading (Google Fonts, Adobe Fonts).
3. **Run the app detection checklist for every app.** Ask the user to confirm each item; mark each one confirmed, denied, or unknown. Do not infer an SDK from the app category.
   - Location permission (precise, approximate, background, none).
   - Contacts, camera, microphone, photos / media, files access.
   - Push-notification tokens (Firebase Cloud Messaging or other).
   - Firebase / Google Analytics for Firebase, Crashlytics.
   - AdMob or other advertising SDKs.
   - In-app purchases and the store that processes them (Google Play).
   - Payment flows: bKash, Nagad, bank card, bank transfer — record the named provider and the data it receives; mark every payment-specific claim [VERIFY].
   - Account system: email / password, Google Sign-In, phone OTP, guest mode.
   - Backend and hosting: named host, database, and analytics backend if the user states them.
4. **Classify collection intensity from the evidence in steps 2–3.**

   | Level | Evidence |
   |---|---|
   | Minimal | Basic analytics only; no forms, no accounts, no payments |
   | Moderate | Analytics + forms + email collection |
   | Extensive | Analytics + forms + payments + social login or ads |
   | Heavy | All of the above + user accounts + heavy tracking or location / contacts access |

5. **Draft the policy — include a section only when step 2, step 3, or the user states evidence for it, with one exception: include all rights sections in every draft.** Write in plain English. Structure the draft in this order:
   - Introduction: operator name, website or app name and URL, scope, last-updated date.
   - Information collected: direct (forms, account, payment), automatic (analytics, device, usage, cookies), third-party (social login, advertising networks, named sources). Name each tool detected.
   - Cookies table: cookie type, purpose, example found, duration. Leave duration blank with [FILL IN] when the scan cannot show it.
   - How information is used: one purpose per data type. For GDPR, add a legal-basis table: purpose → legal basis (Consent / Legitimate Interest / Contractual Necessity / Legal Obligation). State the basis the user claims; mark any basis the user did not state [VERIFY].
   - How information is shared: every named third party, grouped by purpose (service providers, payment processors, analytics, advertising partners, social platforms). Add legal-requirement disclosure and business-transfer disclosure. State whether personal information is sold or shared for advertising, based on evidence only; if advertising signals exist, state that the sharing may count as a sale under CCPA/CPRA and point to the rights section.
   - Retention table: data type, retention period, reason. Leave a period blank with [FILL IN] when the user did not state it.
   - Security: named measures only (HTTPS/TLS, encryption at rest if stated, access controls, PCI-DSS via the named payment processor). State that payment card numbers are processed by the named processor and are not stored on the operator's servers only when the user confirms that fact.
   - GDPR rights (include if the website or app serves EU/UK users — ask the user): access, rectification, erasure, restrict processing, data portability, object, withdraw consent, lodge a complaint with the local Data Protection Authority. Give the contact route and the response time the user states; leave the time blank with [FILL IN] when unstated.
   - CCPA/CPRA rights (include if the website or app serves California users — ask the user): know, delete, opt out of sale/sharing, non-discrimination, correct, limit use of sensitive personal information. Add the "Do Not Sell or Share My Personal Information" link instruction and a table of CCPA categories collected in the past 12 months, from evidence only.
   - Children's privacy: state the age threshold the user states and whether children are a target audience. If children use the product, add the parental-consent and deletion route; mark the exact age threshold and consent mechanism [VERIFY].
   - International transfers: name each country or region data moves to, from evidence only, and name the safeguard the user states (Standard Contractual Clauses, adequacy decision, Data Processing Agreement). Leave the safeguard blank with [FILL IN] when unstated.
   - Changes to the policy: how users are notified of material changes.
   - Contact: email, postal address, DPO if one exists, toll-free number for CCPA requests if one exists. Leave each missing contact field blank with [FILL IN].
6. **REVIEW mode — if the user supplies an existing policy, review it against the step 5 structure instead of drafting from zero.** Read the full policy text first. Then produce: (a) a section-by-section check — present, missing, or incomplete; (b) each claim that contradicts the evidence from steps 2–3 or the user's stated practice, quoted with the contradicting evidence beside it; (c) each section that describes data with no evidence of collection; (d) each missing rights section, missing contact route, missing retention period, and missing named third party. Do not rewrite the whole policy unless the user asks for a rewrite; return the findings plus a corrected draft only on request.
7. **Add a cookie-consent banner recommendation after the policy or the review.** Give both wordings below, adapted to the detected cookie types only.
   - Minimal wording: "We use cookies to improve your experience and analyze site traffic. See our [Privacy Policy] for details. [Accept All] [Reject Non-Essential] [Manage Preferences]"
   - Full-GDPR wording: "We use cookies and similar technologies to provide our services, personalize content, and analyze traffic. Some cookies are essential for the site to function; others help us improve your experience and serve relevant content. You can manage your preferences below. Essential cookies are always active. By clicking 'Accept All,' you consent to our use of analytics and marketing cookies. You can change your preferences at any time. [Accept All] [Reject All] [Manage Preferences]"
   - State these rules in the recommendation: consent comes BEFORE non-essential cookies are set; pre-checked boxes are not valid consent; "Accept All" must not be the only prominent option; a cookie wall that blocks access until consent may fail compliance in some EU jurisdictions [VERIFY]; add a "Do Not Sell or Share My Personal Information" link in the footer when the CCPA/CPRA section applies; provide a preference centre where users toggle categories on and off.
8. **Deliver as a document via the documents skill.** Put the disclaimer at the top of the document (see Rules). In chat, give the detection summary, the intensity classification, the risk flags, and the open items — do not put a fixed filename in the working directory and do not name a fixed output filename in the skill text. Explain the findings in the user's language: Bengali explanations for a Bengali user, English explanations for an English user. Keep the policy text itself in English.

## Return contract

Return to the coordinator:

- `draft_path:` where the policy document was saved (documents skill output).
- `detection:` found vs not found for each scan signal and each app-checklist item, with the scan date and URL, plus the intensity classification with the evidence that supports it.
- `risk_flags:` each risk with severity — High: tracking active with no cookie consent; payment processing with no named processor or PCI-DSS route; location or contacts access with no stated purpose; Medium: international transfers with no named safeguard; California users likely with no "Do Not Sell or Share" link; Low: standard analytics with basic cookie use.
- `open_items:` every blank left in the draft (contact email, address, DPO, retention periods, jurisdiction, legal basis, safeguards), listed explicitly — never silently blank.
- `notes:` anything the user should raise with a lawyer (jurisdiction-dependent items marked [VERIFY], payment specifics marked [VERIFY], children's age threshold, cross-border transfers).

## Rules

- Read, flag, summarize, and draft only. Never present as a lawyer. Never present the draft as ready to publish. Never tell the user to publish or sign. Every output carries the disclaimer and ends with: a lawyer reviews it before publication.
- Disclaimer text at the top of every draft and every review output: "Disclaimer: This privacy policy was drafted from detected signals and user-stated practices. It is not legal advice and does not constitute legal advice. A lawyer reviews it before publication."
- Never assert a specific country's data law as fact unless the user states it. Keep GDPR and CCPA/CPRA sections labelled by applicability and ask the user whether the website or app serves EU/UK or California users. Mark every jurisdiction-dependent item [VERIFY].
- Never include a collection section for data with no evidence of collection. Include all required rights sections in every draft, labelled by applicability.
- Never invent data practices, third parties, retention periods, contact details, security measures, or legal bases. If a fact is unstated, ask — or leave an explicit blank and list it in `open_items`.
- Mark payment specifics [VERIFY]: bKash, Nagad, bank, and card flows, what data each provider receives, and whether card numbers are stored.
- Explain findings in the user's language; keep the policy text in English.
- End every delivery with this reminder: this policy covers what was detected or described; internal data handling and backend processing need a lawyer's review.
