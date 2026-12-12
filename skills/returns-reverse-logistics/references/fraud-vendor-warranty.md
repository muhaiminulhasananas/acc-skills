# Fraud patterns, vendor recovery, warranty, templates

## Fraud pattern catalogue
- **Wardrobing**: apparel/accessories worn for an event, returned after.
  Signals: holiday/event clustering, deodorant/makeup residue, stretched
  fabric, removed-but-reattached tags.
- **Receipt fraud**: found/stolen/fabricated receipts used to return stolen
  goods for cash. Counter: digital receipt lookup, refund to original
  payment method, ID capture for no-receipt returns where lawful.
- **Swap fraud**: counterfeit/cheaper/broken item in the purchased item's
  packaging (used phone in new box). Counter: serial verification,
  weight checks, functional test at receipt for high-value goods.
- **Serial returners**: return rate >30% of purchases or >$5,000/year.
  Distinguish fraud from bracketing/indecision before acting.
- **Bracketing**: multiple sizes/colours ordered intending most to return.
  Legitimate; address with fit tools, size guidance, exchange incentives.
- **Price arbitrage**: buy on promotion, return elsewhere/later for
  full-price credit. Refund always ties to price actually paid.
- **Organised retail crime**: coordinated theft-and-return across stores/
  identities; high-value returns, multiple IDs, one address, high-shrink
  categories. Escalate to loss prevention; do not confront at the desk.
Context: return fraud costs US retailers tens of billions annually — but
false positives cost customers. Both errors are measured.

## Fraud scoring model (0–100; review ≥65, hold ≥80)
| Signal | Points | Note |
|---|---|---|
| Return rate >30%, rolling 12 months | +15 | adjust for category norms |
| Returned within 48 h of delivery | +5 | may be legitimate bracketing |
| High-value electronics, serial mismatch | +40 | near-certain swap |
| Reason changed between initiation and receipt | +10 | inconsistency |
| Multiple returns same week | +10 | cumulative with rate |
| Return address ≠ shipping address | +10 | exclude gifts |
| Weight differs >5% from expected | +25 | swap/missing components |
| Account <30 days old | +10 | new-account risk |
| No-receipt return | +15 | receipt-fraud risk |
| High-shrink category | +5 | electronics, cosmetics, designer |
Calibrate points on your confirmed-fraud and false-positive data quarterly;
a borrowed model with local thresholds is a starting point, not truth.
Every hold gets a human review, a customer timeline, and an appeal path.

## Vendor recovery detail
- **RTV**: accumulate defective units to vendor minimum shipment thresholds;
  ship with defect documentation; track credit receipt, not just shipment.
- **Defect claims**: defect rate above the agreed threshold (typically
  2–5%) → formal claim for the excess, evidenced by photos, inspection
  notes, customer reports, rate calculation by SKU/lot.
- **Chargebacks**: vendor-caused errors (wrong item, mislabelling,
  packaging failure) charged at full cost incl. return shipping and labour,
  per agreement clause.
- **Credit vs replacement vs write-off**: solvent responsive vendor →
  credit; overseas/difficult collections → replacement product; small stale
  claims → negotiated write-off beats endless chasing.
- **ROI rule**: pursue when (expected credit × collection probability) >
  (labour + shipping + relationship cost). >$500 always pursue; $200–500
  if an RTV programme exists and shipments batch; <$200 batch to threshold
  or offset against the next PO — never ship single units; overseas minimum
  ~$1,000 and +30% expected processing time.
- **Warranty-claim dispute example**: claim at month 11 of 12, misuse signs
  present. Build the evidence package (photos, diagnostics, usage data),
  apply the manufacturer's exclusion criteria as written, communicate the
  specific criterion met/not met, offer paid-repair alternative. Vague
  denials become chargebacks and regulator complaints.

## Warranty management
Return window = retailer's obligation, any-reason reversal. Warranty term
= manufacturer's obligation, defect remedy (repair/replace/refund per
terms and law). Grey zone: the "lemon" repeatedly failing inside both —
escalate to replacement/refund rather than serial repairs. Extended
warranties/protection plans: sold at 30–60% margin, serviced by the
provider (often third-party); retailer routes the claim, supplies proof of
purchase, and monitors provider denial rates — a provider who denies
everything destroys the retailer's reputation, not their own.

## Templates (adapt)
- **RMA approval** — Subject: `Return Approved — Order #{id}`. RMA number,
  shipping/drop-off instructions, condition requirements, refund timeline.
- **Refund confirmation** — Lead with the number: amount, method, business
  days to appear. Itemise any restocking fee already agreed.
- **Review hold** — "Your return is being reviewed by our processing team;
  update within {X} business days." No fraud language, ever.
- **Denial with alternatives** — policy clause, what was found, options
  (exchange/credit/warranty/item returned), escalation contact.
- **Vendor RTV claim** — SKU volumes, defect rate vs threshold, evidence
  pack, agreement clause, credit requested, response date.

Keep grading rubric, fraud thresholds, refund-authority matrix, hazmat
handling, and liquidation rules beside the team executing them; review
quarterly against metrics and confirmed-fraud outcomes.
