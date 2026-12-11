# Tax / Stripe Tax

Distilled from Stripe's `stripe-best-practices` skill in stripe/ai (read 2026-11-16). Rules, not copy — read Stripe's docs for the full text.

## The most common mistake

Enabling `automatic_tax` without an active registration in the customer's jurisdiction: Stripe Tax collects **no tax and returns no error**. An *active registration* is a jurisdiction added to Stripe that shows as *Collecting* — per jurisdiction, not the same as having a Stripe account. Never enable `automatic_tax` and assume setup is done.

## Three-step setup

1. Set a head office address in Tax Settings (Dashboard > Tax > Settings). Settings `status` is `pending` until it is set, `active` after. `automatic_tax` calculates nothing while `pending`.
2. Add a registration for each jurisdiction where the user is obligated to collect tax (Tax Registrations API or Dashboard). Adding a registration in Stripe records where the user is *already* registered — it does not register them with the tax authority.
3. Pass `automatic_tax: { enabled: true }` on the Subscription, Invoice, or Checkout Session. Stripe does not recalculate tax on already-finalized invoices, and a Subscription created without automatic tax does not collect tax until updated.

Warn before enabling on an existing subscription: tax-exclusive prices can increase customer totals (including renewals) where the business has an active registration. If you have execution access, verify in the same turn — do not leave "verify tax" as a checklist item for later.

## Verify before you trust automatic tax

- In a sandbox, run a test Tax Calculation with a customer address in the target jurisdiction and the product's tax code, and read `tax_breakdown[].taxability_reason`.
- In live mode, do **not** create tax calculations (Stripe charges for live calculations where registered). Preview an invoice with `automatic_tax[enabled]=true`, the actual Price, and a customer address in the target jurisdiction, and read `taxability_reason` in each line item's `taxes`.
- `not_collecting` means the setup is broken — a registration or tax code gap. Any other reason means the check worked, including when tax is zero (zero is correct for an exempt code or exempt customer). Never swap in a different tax code to produce tax.

## Diagnose zero tax

1. Confirm `automatic_tax` is actually enabled on the object.
2. Read `taxability_reason` on the line item's `taxes` (on a Checkout Session, retrieve it with `expand[]=line_items.data.taxes`).
3. `not_collecting` is ambiguous: either no active registration in the customer's jurisdiction (usual cause) **or** a Nontaxable product tax code (`txcd_00000000`). Check the product's tax code first — do not create a registration before confirming product taxability.
4. Other reasons (`reverse_charge`, `customer_exempt`, `not_subject_to_tax`, `product_exempt`, `zero_rated`, `standard_rated`): see Stripe's zero-tax guide. Do not promise a configuration change will correct completed transactions.

## Choosing a product tax code

- Never invent, guess, or hardcode a `txcd_` from memory. The exact value comes from Stripe's Tax Codes API or tax code guide (or the `search_tax_codes` tool with a product description, where available). Show candidate codes and let the user confirm — do not decide which code is legally correct for them.
- Do not default to the generic **General - Electronically Supplied Services** (`txcd_10000000`) for US sales — it is too broad for US state-level taxability; pick a specific digital or SaaS code.
- Tax code goes on the Product, `tax_behavior` on the Price.

## Choosing tax behavior

- Match existing prices' `tax_behavior` (`inclusive` / `exclusive`); `unspecified` falls back to the default in Tax Settings; if neither is set, ask the user whether the customer should see the price before tax or the total including tax. The user decides — the choice changes what customers are charged.

## Traps

- `automatic_tax` cannot coexist with manual `tax_rates` on the same object — clear all `default_tax_rates` and item-level `tax_rates` first. It is all-or-nothing, not per line item.
- For EU VAT registrations, do not pick a scheme — direct the user to Stripe's EU tax guidance and their tax advisor.
- Customer location for tax (Customer v1): shipping address, then billing address on the Customer, then billing details from the most-specific payment method, then IP address. If a higher-priority address is present but invalid, Stripe raises `customer_tax_location_invalid` — fix that address rather than relying on a lower-priority one. A country code alone is not enough in the US, Canada, or India.
- B2B / reverse charge: collect the tax ID (`tax_id_collection: { enabled: true }` on Checkout, or store it on the Customer). Without a valid tax ID, a cross-border B2B sale is treated as B2C and taxed.

## Connect platforms and marketplaces

- First determine which entity collects and remits tax — platform or connected account. This is a legal determination: route the final call to the user's tax advisor, never infer it from a business label or charge type.
- Set the liable entity with `automatic_tax.liability`: `{ type: 'self' }` (platform's settings) or `{ type: 'account', account: '<id>' }` (connected account's). Registrations and tax settings belong to the liable entity.
- For a liable connected account, confirm its Tax Settings `status` is `active` before enabling `automatic_tax`, and manage its registrations with the Tax Registrations API using the `Stripe-Account` header.

## Threshold and nexus monitoring

- Threshold monitoring highlights *potential* registration obligations (Dashboard > Tax > Locations > Needs attention, plus email alerts). It covers live-mode transactions only, is not real time (1–2 days after a threshold is crossed), and does not cover physical-presence obligations. Present it as information and tell the user to discuss it with their tax advisor — never tell them they must register, and never recommend a universal percentage of a threshold as the point to register.

## Registration safety

- Guide, do not advise. Never tell a user where they must register or whether they are legally obligated — recommend their tax advisor.
- The Tax Registrations API can list, create, update, and expire registrations (set `expires_at`; there is no delete). A scheduled expiration can be changed; one that has taken effect is permanent. A head office address is required first.
- Creating or expiring a registration changes whether Stripe collects tax — it does not register or deregister the user with the tax authority. **Never create or expire a registration automatically** — prepare the change and have the user confirm it.
- "Register for me" (Stripe registers on the user's behalf) is available only for eligible US remote sellers, eligible non-resident businesses under Canada's simplified GST/HST regime, and eligible non-EU businesses under EU Non-Union OSS through Ireland. Check eligibility before recommending it.

## Testing considerations

- Sandbox tax registrations and Tax Settings are scoped to that sandbox — they do not appear in live mode and must be re-created. Add live-mode registrations before the first real transaction. Sandbox transactions do not affect threshold monitoring.
- If a jurisdiction is not in Stripe's supported-countries list: Stripe Tax does not support it; collect tax manually with `tax_rates` instead (never alongside `automatic_tax`), and do not approximate with a supported region as a proxy.
