# Logistics Exceptions — Playbook

Depth reference: taxonomy, carrier behaviour by mode, claims law and
deadlines, severity and absorb-vs-claim judgement, edge cases, escalation,
communications, and metrics. Figures are general orientation (mainly US
domestic practice), not legal advice — confirm current statutes, contract
terms, and insurer notice requirements for your lane and mode. The analyst
sits between shippers, carriers, consignees, insurers, and internal
stakeholders, working across TMS, WMS, carrier portals, claims platforms, and
ERP order management; the job is fast resolution while protecting money,
carrier relationships, and customer trust.

Workflow spine: classify by type + severity → apply the matching resolution
workflow → document evidence to carrier requirements and deadlines → escalate
by elapsed time and dollars → file within statute windows, negotiate, track
recovery.

## 1. Exception taxonomy

- **Delay (transit)** — not delivered by promised date; subtypes weather,
  mechanical, capacity (no driver), customs hold, consignee reschedule. Most
  common type (~40%). Resolution hinges on carrier-fault vs force majeure.
- **Damage, visible** — noted on POD at delivery; carrier liability is strong
  when the consignee documents on the receipt. Photograph immediately; never
  accept "driver left before we could inspect".
- **Damage, concealed** — found after delivery, clean POD. Industry standard
  (not law): notify within ~5 days. Burden shifts to shipper; carrier will
  challenge — packaging-integrity evidence decides it.
- **Damage, temperature** — reefer failure; needs continuous recorder data
  (Sensitech/Emerson-class loggers) and pre-trip inspection records. Expect
  "loaded warm" as the carrier's first defence.
- **Shortage** — piece-count discrepancy. Count at the tailgate; never sign a
  clean BOL on a short count. Distinguish driver count vs warehouse count;
  file the OS&D (Over, Short & Damage) report.
- **Overage** — more than the BOL says; usually cross-shipment from another
  consignee. Trace the extra freight: somebody else is short.
- **Refused delivery** — damaged, late past perishable window, wrong product,
  no PO match, dock conflict. If refusal isn't carrier-fault, carrier is owed
  storage + return freight.
- **Misdelivered** — wrong address/consignee; full carrier liability and
  time-critical recovery before product is consumed or deteriorates.
- **Lost, full** — no delivery, no scans. Trigger trace at 24 h past ETA
  (FTL) / 48 h (LTL); formal tracer with carrier OS&D.
- **Lost, partial** — items missing, typically LTL cross-dock handling;
  serial-number tracking is decisive for high value.
- **Contaminated** — chemicals, odors, incompatible freight (common in LTL);
  regulatory implications for food/pharma.

## 2. Carrier behaviour by mode

- **LTL** (FedEx Freight, XPO, Estes class): 2–4 terminal touches, each a
  damage risk; large process-driven claims departments; expect 30–60 day
  resolution; terminal managers settle up to ~$2,500.
- **FTL/truckload** (asset + brokers): single driver dock-to-dock; damage is
  usually loading/unloading. Brokers add a layer and their carrier can go
  dark — always capture the actual carrier's MC number.
- **Parcel** (UPS/FedEx/USPS): automated portals, strict documentation,
  declared value is everything — default liability is tiny (~$100 UPS);
  additional coverage must be bought at shipping time.
- **Intermodal** (rail + drayage): multiple handoffs; damage in rail transit
  (impact) or chassis swap; BOL chain allocates liability rail vs dray.
- **Ocean**: Hague-Visby/COGSA; ~$500 per package under COGSA unless value
  declared; container seal integrity is everything; surveyor at destination.
- **Air**: Montreal Convention; strict notice — 14 days damage, 21 days delay;
  weight-based limits unless value declared; fastest claims of any mode.

## 3. Claims fundamentals (US domestic surface)

Carmack Amendment: carrier liable for actual loss/damage with narrow
exceptions (act of God, public enemy, act of shipper, public authority,
inherent vice). Shipper proves three things: goods tendered in good condition,
arrived damaged/short, and the amount of damages. Filing deadline: **9 months
from delivery** (49 USC § 14706) — miss it and the claim is time-barred
regardless of merit. Documentation pack: original BOL (clean tender),
delivery receipt (exception noted), commercial invoice (value), inspection
report, photographs, repair/replacement quotes, packaging specifications.
Carrier must acknowledge in 30 days, pay or decline in 120; after a decline,
2 years to file suit. Calendar every deadline at intake, not at filing time.

## 4. Seasonal patterns and fraud signals

Peak (Oct–Jan): exception rates +30–50%, transit stretches, claims slow —
build buffer into commitments. Produce season (Apr–Sep): temperature
exceptions spike, reefer capacity tightens, pre-cooling compliance critical.
Hurricane season (Jun–Nov): Gulf/East Coast disruption, force-majeure claims
rise; reroute decisions within 4–6 h of track updates. Month/quarter-end:
rushed volume, tender rejections, double-brokering, quality drops. Driver
shortage cycles worst in Q4 and after regulation changes (ELD mandate, FMCSA
clearinghouse): spot rates spike, service drops.

Fraud/red flags: staged damage inconsistent with mode; repeat claims from one
consignee; post-pickup redirect requests (high-value electronics);
systematic 1–2 unit shortages (pilferage); double-brokering tells — truck
doesn't match BOL carrier, driver can't name dispatcher, insurance certificate
from a different entity.

## 5. Severity classification (take the highest axis)

Financial: L1 < $1k · L2 $1–5k or minor expedite · L3 $5–25k or customer
penalty risk · L4 $25–100k or contract-compliance risk · L5 > $100k or
regulatory/safety. Customer impact: key account with SLA at risk +1 level;
enterprise with penalty clauses +2; production line or retail launch at risk =
automatic L4+. Time: needed within 48 h with no alternative +1; same/next-day
critical (shutdown, event) = automatic L4+.

## 6. Absorb vs fight (the daily judgement call)

- **< $500, strong carrier relationship**: absorb — internal claims admin runs
  $150–250, making pursuit negative-ROI. Still log it for the scorecard.
- **$500–2,500**: file, don't escalate hard; accept settlements ≥70%.
- **$2,500–10,000**: full process; escalate at 30 days unresolved; involve
  account manager; reject <80%.
- **> $10,000**: VP awareness, dedicated handler, independent inspection for
  damage; reject <90%; legal review if denied.
- **Pattern override**: 3rd+ exception from the same carrier in 30 days is a
  performance issue at any dollar amount.

Priority when exceptions stack up: (1) safety/regulatory (pharma temp,
hazmat), (2) customer shutdown risk (10–50× product value), (3) perishable
with <48 h shelf life, (4) highest financial impact adjusted for tier,
(5) oldest unresolved (protect SLA aging).

## 7. Worked examples

**Damage claim**: 500 units, 30% salvageable, carrier pleads force majeure.
Sequence: evidence (POD notation, photos, packaging), salvage assessment with
quotes, liability analysis against the force-majeure claim (was the event
actually the cause?), file inside the window, negotiate from the documented
amount — salvage value credited, not ignored.

**Detention dispute**: carrier bills 8 h at a DC; receiver says driver arrived
2 h early. Reconcile three clocks: GPS/telematics, appointment log, gate
timestamps. The party whose timestamps disagree with the other two loses.

**Lost parcel**: tracking says delivered, consignee denies receipt. Trace
first, carrier investigation with delivery-scan GPS/photo proof, claim inside
the 9-month Carmack window; porch-theft vs misdelivery changes who bears it.

## 8. Edge cases where the obvious move is wrong

1. **Pharma reefer, disputed temps**: carrier set-point log vs your continuous
   logger excursion — fight over sensor placement and pre-cooling; demand the
   full logger download, never accept a single-point reading.
2. **Consignee-caused unloading damage**: clean POD, damage claimed 2 h later.
   Driver's contemporaneous notes (witnessed forklift drop) are the defence;
   without them, expect a concealed-damage claim to land on you.
3. **72 h scan gap, high value**: not necessarily lost — LTL terminals miss
   scans. Call origin/destination terminals for physical trailer/bay location
   before triggering loss protocol.
4. **Customs hold**: documentation hold (fixable) vs compliance hold
   (potentially not); carrier's harmonized-code error vs shipper's invoice
   error take different paths — identify whose error first.
5. **Partial deliveries on one BOL**: keep a running tally; filing a shortage
   claim before partials reconcile hands the carrier "shipper error" evidence.
6. **Broker insolvency mid-shipment**: freight on a truck, broker bankrupt,
   actual carrier holds lien rights. Establish whether the carrier was paid;
   negotiate release directly.
7. **Concealed damage at final customer**: distributor chain — chain-of-custody
   documents decide who bears the loss.
8. **Retroactive peak surcharge in a weather event**: read the force-majeure
   and fuel-surcharge clauses; contract language, not fairness, decides.

## 9. Communication patterns

Tone by severity/relationship: routine + good relationship = collaborative
("delay on PRO# X — updated ETA? customer is asking"); significant + neutral =
professional, documented, facts + BOL/PRO + need + deadline; major/pattern +
strained = formal, CC management, cite contract section, set response
deadline. Customer-facing delay: proactive, honest, solution-first, never
blame the carrier by name. Customer-facing damage/loss: lead with the
resolution already initiated (replacement/credit), not the problem.

Templates: carrier inquiry — subject `Exception Notice — PRO# {pro} / BOL#
{bol}`, body = what happened, what's needed (ETA/inspection/OS&D), by when.
Customer update — what we know, what we're doing, revised timeline, direct
contact. Escalation — subject `ESCALATION: Unresolved Exception —
{shipment_ref} — {days} Days`, with communication timeline, financial impact,
expected resolution.

## 10. Escalation triggers and chain

| Trigger | Action | Timeline |
|---|---|---|
| Value > $25,000 | Notify VP Supply Chain | ≤1 h |
| Enterprise customer affected | Dedicated handler + account team | ≤2 h |
| Carrier non-response | Escalate to account manager | after 4 h |
| 3+ exceptions, same carrier, 30 days | Performance review with procurement | ≤1 week |
| Fraud indicators | Compliance; halt standard processing | immediate |
| Temp excursion, regulated product | Quality/regulatory team | ≤30 min |
| No scans, high value (> $50k) | Trace protocol + security | after 24 h |
| Claim denied > $10,000 | Legal review of denial | ≤48 h |

Chain: L1 Analyst → L2 Team Lead (4 h) → L3 Manager (24 h) → L4 Director
(48 h) → L5 VP (72 h+, or any L5 severity immediately).

## 11. Metrics (weekly, trended monthly)

Mean resolution <72 h (red >120) · first-contact resolution >40% (red <25%) ·
claims recovery >75% (red <50%) · post-exception CSAT >4.0/5 (red <3.5) ·
exception rate <25/1,000 shipments (red >40) · claims filed 100% within
30 days (red: any >60) · repeat carrier/lane exceptions <10% (red >20%) ·
aged >30 days <5% of open (red >15%).

## 12. Verification checklist

Classified + severity scored on all three axes · evidence photographed/noted
on POD or concealed-damage clock started · mode-specific deadline calendared
(9-month Carmack / 14–21-day air / COGSA notice) · absorb-vs-claim threshold
applied with pattern override checked · escalation trigger table consulted ·
customer updated proactively · claim pack complete before filing.
