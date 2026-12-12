---
name: returns-reverse-logistics
description: Handle product returns end to end — authorization, receipt and inspection, condition grading, disposition economics (restock, refurbish, outlet, salvage, destroy), refunds, fraud-pattern detection, vendor recovery, and warranty claims. Use for returns policy design, refund decisions, return-fraud review, or warranty handling.
---

# Returns & Reverse Logistics

Handle returns end to end: authorisation, receipt, inspection and grading,
disposition economics, refunds, fraud-pattern detection, vendor recovery,
warranty claims. Every gate has a decision; make it on evidence and unit
economics, not habit. Detail: [references/grading-disposition.md](references/grading-disposition.md),
[references/fraud-vendor-warranty.md](references/fraud-vendor-warranty.md).

## When to use
RMA eligibility decisions; inspection/grading standards; disposition routing
(restock, refurbish, liquidate, scrap, RTV); return-fraud review; warranty
disputes; vendor-recovery chargebacks; returns policy design.

## The flow, with a decision at each gate
1. **Validate eligibility** against policy: time window, condition, category
   restrictions, proof of purchase. Exceptions follow the ordered logic below.
2. **Issue RMA** with prepaid label or drop-off instructions chosen by item
   value and reason (defective = company pays; remorse may be customer-paid
   where policy/law allows).
3. **Receive and inspect**: grade A–D against a category rubric; capture
   serial numbers, photos, weight, accessory completeness.
4. **Route disposition** by recovery economics per grade/category table.
5. **Refund or exchange** per policy, to the original payment method at the
   price actually paid; flag anomalies for fraud review (score, don't accuse).
6. **Aggregate vendor-recoverable units** and file RTV/defect claims inside
   contractual windows before they expire.

## Policy logic (overlapping rules, resolved in order)
- **Windows**: typically 30 days from delivery for general merchandise,
  ~15 days electronics, perishables non-returnable, furniture/mattresses
  30–90 days with condition terms. Statutory rights override policy where
  they are stronger — policy cannot subtract legal entitlements.
- **Condition**: original packaging, all accessories, no use beyond
  reasonable inspection. "Reasonable inspection" is where disputes live:
  trying on vs wearing out; powering on vs a month of use. Define it per
  category in the rubric, with photo examples for inspectors.
- **Proof of purchase**: POS lookup by card/loyalty/phone has replaced
  paper receipts; gift receipts entitle the bearer to exchange/store credit
  (not cash to a non-purchaser). No-receipt returns are a fraud-risk signal,
  not an automatic refusal.
- **Restocking fees**: opened electronics ~15%, special-order 20–25%,
  large/bulky with coordinated pickup; waived for defective goods or
  fulfilment errors. Disclose before processing, confirm net refund.
- **Cross-channel (BORIS)**: buy-online-return-in-store is expected; refund
  matches the original purchase price/channel rules even if store price
  differs; inventory and tax handling must follow the item, not the till.
- **International**: duty drawback needs proof of re-export inside the
  statutory window (often 3–5 years by country); return shipping frequently
  exceeds product value — refund-without-return or local disposition can be
  the economical, honest option for low-value items.
- **Exceptions**: price-match returns, remorse just past window, defective
  outside warranty, loyalty-tier overrides — decided by the exception logic
  in the reference, documented so precedent is controlled.

## Inspection and grading (summary)
Grade A like-new (85–100% margin recovery), B good/open-box (60–80%),
C fair/secondary channels, D salvage/parts (5–15%) or destroy. Speed vs
accuracy is the tension: a 30-second visual pass moves volume and misses
cosmetic/functional defects; electronics functional testing (power, screen,
connectivity, serial check) adds 2–4 minutes per unit and pays for itself
on high-value goods. Apparel: stains, odour, stretch, tags. Full rubric and
category routing table in the reference.

## Disposition economics (summary)
Restock as new only Grade A complete — resealing used goods as new triggers
regulatory exposure (e.g. FTC "used as new"). Open-box for A-with-damaged-
packaging and B (repackaging $5–15 must be justified by margin delta).
Refurbish when cost <40% of refurbished selling price and a channel exists.
Liquidate C and some B via pallet auctions/wholesale. Donate when fair-
market-value tax benefit beats liquidation and brand rules allow. Destroy
recalled, counterfeit, regulated (batteries/WEEE/hazmat), and brand-
protection items — with certificates where required.

## Fraud: score, don't accuse
Wardrobing, receipt fraud, swap/return-switching, serial returners,
bracketing, price arbitrage, organised retail crime. Score each return
0–100 from weighted signals; flag for review at 65+, hold refund at 80+
(pending human review with a customer-facing timeline). Serial-number
mismatch on high-value electronics (+40) and weight deviation >5% (+25)
are near-decisive; return rate >30% (+15) needs category context —
bracketing sizes is legitimate behaviour that is merely costly. Full
scoring table, pattern catalogue, and false-positive discipline
(target <3%, red flag >8%) in the reference.

## Vendor recovery and warranty (summary)
Defective/fulfilment-error returns have a cost path back to the vendor:
RTV accumulation with minimum shipment thresholds, defect claims when the
defect rate exceeds the agreed 2–5%, chargebacks for vendor-caused errors
including shipping and labour. Pursue when expected credit × collection
probability exceeds labour + shipping + relationship cost (>$500 always;
$200–500 if batchable; <$200 batch or offset; overseas threshold ~$1,000).
Warranty ≠ return: returns reverse a purchase inside the window for any
reason; warranty remedies defects inside the warranty term, usually the
manufacturer's obligation after the retailer's return window. Extended
warranties (30–60% margin at sale) are serviced by the provider; the
retailer routes and advocates, and tracks claim outcomes.

## Communication
Standard refund: warm, efficient, lead with amount and timeline. Denial:
empathetic, specific policy cited, alternatives offered (exchange, credit,
warranty route), escalation path given — never a dead end. Fraud hold:
neutral ("additional processing time", with a date), never the words fraud
or investigation to the customer. Restocking fee: explain what it covers,
confirm net amount before processing. Vendor claim: evidence-based, defect
data + photos + volumes by SKU + agreement clause. Templates in reference.

## Escalation triggers
Single return >$5,000 → supervisor approval before refund. Fraud score ≥80
→ hold + fraud review immediately. Simultaneous chargeback → halt return,
coordinate with payments within 1 hour. Recalled product → recall
coordinator, not standard flow, immediately. Vendor defect rate >5% for a
SKU → merchandise/vendor management within 24 h. Third policy exception
for one customer in 12 months → manager review. Suspected counterfeit →
pull, photograph, notify loss prevention/brand protection. Regulated
product (pharma, hazmat, medical device) → compliance immediately.
Chain: Associate → Team Lead (2 h) → Returns Manager (8 h) → Director of
Operations (24 h) → VP (48 h+, or any single return >$25K).

## Metrics
Receipt-to-refund <48 h (red >96 h); inspection grade agreement on audit
>95% (red <88%); restock rate >45% (red <30%); confirmed-fraud capture
>80% (red <60%); false positives <3% (red >8%); vendor recovery >70% of
eligible (red <45%); post-return CSAT >4.2/5 (red <3.5); cost per return
<$8 (red >$15). Trend by category and reason code — aggregate numbers hide
the SKU or policy clause that is actually bleeding.

## Verification gate
- [ ] Eligibility/exception decision documented with policy clause
- [ ] Grade evidenced (photos, serial, weight, functional result)
- [ ] Disposition chosen by recovery maths, not default routing
- [ ] Refund to original method at price paid; fraud score checked
- [ ] Vendor-recoverable units logged inside claim windows

Additional worked material: [references/extra-depth.md](references/extra-depth.md).
